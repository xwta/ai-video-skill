from __future__ import annotations

from dataclasses import dataclass

BAD_PHRASES = ["重来", "说错了", "不要这段", "卡住了", "等一下", "重新来"]
LOW_VALUE_PHRASES = ["喂", "你好", "嗯", "啊", "那个", "然后", "就是", "先这样"]
HOOK_KEYWORDS = ["重点", "核心", "结果", "结论", "对比", "前后", "注意", "技巧", "教程", "方法", "踩坑", "问题", "解决"]
VALUE_KEYWORDS = ["推荐", "提升", "实测", "开箱", "测评", "演示", "步骤", "优化", "方案", "关键", "效果"]

MIN_CLIP_DURATION = 0.8
MAX_CLIP_DURATION = 5.5


@dataclass
class CandidateClip:
    start: float
    end: float
    score: float
    reason: str
    text: str = ""

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)


def _overlaps(a_start: float, a_end: float, b_start: float, b_end: float) -> bool:
    return max(a_start, b_start) < min(a_end, b_end)


def _contains_any(text: str, phrases: list[str]) -> bool:
    return any(p in text for p in phrases)


def _chunk_range(start: float, end: float, max_clip_duration: float = MAX_CLIP_DURATION) -> list[tuple[float, float]]:
    if end - start <= max_clip_duration:
        return [(start, end)]
    chunks: list[tuple[float, float]] = []
    cursor = start
    while cursor < end:
        chunk_end = min(end, cursor + max_clip_duration)
        if chunk_end - cursor >= MIN_CLIP_DURATION:
            chunks.append((cursor, chunk_end))
        cursor = chunk_end
    return chunks


def _text_score(text: str) -> float:
    if not text:
        return 0.0
    score = 0.0
    score += min(len(text) / 18.0, 1.8)
    score += 0.25 * sum(1 for kw in VALUE_KEYWORDS if kw in text)
    score += 0.45 * sum(1 for kw in HOOK_KEYWORDS if kw in text)
    if any(p in text for p in ("？", "?", "！", "!")):
        score += 0.35
    if _contains_any(text, LOW_VALUE_PHRASES):
        score -= 0.5
    return score


def _silence_penalty(start: float, end: float, silence_segments: list[dict]) -> float:
    penalty = 0.0
    for s in silence_segments:
        s_start = float(s.get("start", 0))
        s_end = float(s.get("end", 0))
        s_duration = float(s.get("duration", s_end - s_start))
        if s_duration < 1.0:
            continue
        if _overlaps(start, end, s_start, s_end):
            penalty -= 0.5
    return penalty


def _visual_adjustment(start: float, end: float, visual_report: dict | None) -> float:
    if not visual_report:
        return 0.0
    score = 0.0
    for seg in visual_report.get("low_quality_ranges", []) or []:
        if _overlaps(start, end, float(seg.get("start", 0)), float(seg.get("end", 0))):
            score -= 0.45
    for seg in visual_report.get("high_motion_ranges", []) or []:
        if _overlaps(start, end, float(seg.get("start", 0)), float(seg.get("end", 0))):
            score += 0.35
    return score


def _near_scene_boundary(ts: float, scenes: list[dict] | None, tolerance: float = 0.45) -> bool:
    if not scenes:
        return False
    for sc in scenes:
        s = float(sc.get("start", 0))
        e = float(sc.get("end", 0))
        if abs(ts - s) <= tolerance or abs(ts - e) <= tolerance:
            return True
    return False


def _trim_to_target(clips: list[CandidateClip], target_duration: float | None) -> list[CandidateClip]:
    if not target_duration or target_duration <= 0:
        return sorted(clips, key=lambda x: (x.start, x.end))
    kept: list[CandidateClip] = []
    acc = 0.0
    for c in sorted(clips, key=lambda x: (x.start, x.end)):
        if acc >= target_duration:
            break
        remaining = target_duration - acc
        if c.duration <= remaining + 1e-6:
            kept.append(c)
            acc += c.duration
        else:
            clipped_end = c.start + remaining
            if clipped_end - c.start >= MIN_CLIP_DURATION:
                kept.append(CandidateClip(c.start, clipped_end, c.score, c.reason + "+trimmed_to_target", c.text))
                acc = target_duration
    return kept


def _merge_adjacent(clips: list[CandidateClip], max_gap: float = 0.18, max_duration: float = 6.2) -> list[CandidateClip]:
    if not clips:
        return []
    ordered = sorted(clips, key=lambda x: (x.start, x.end))
    merged = [ordered[0]]
    for c in ordered[1:]:
        prev = merged[-1]
        if c.start - prev.end <= max_gap and (c.end - prev.start) <= max_duration:
            merged[-1] = CandidateClip(
                prev.start,
                max(prev.end, c.end),
                max(prev.score, c.score),
                prev.reason + "+merge",
                (prev.text or c.text),
            )
        else:
            merged.append(c)
    return merged


def _select_diverse(candidates: list[CandidateClip], target_duration: float | None) -> list[CandidateClip]:
    if not candidates:
        return []
    remaining = sorted(candidates, key=lambda c: c.score, reverse=True)
    selected: list[CandidateClip] = []
    acc = 0.0
    limit = target_duration if (target_duration and target_duration > 0) else 1e9

    while remaining and acc < limit:
        best_idx = -1
        best_score = -1e9
        for idx, cand in enumerate(remaining):
            proximity_penalty = 0.0
            for s in selected:
                distance = min(abs(cand.start - s.start), abs(cand.end - s.end))
                if distance < 8.0:
                    proximity_penalty += (8.0 - distance) * 0.08
            adjusted = cand.score - proximity_penalty
            if adjusted > best_score:
                best_score = adjusted
                best_idx = idx
        if best_idx < 0:
            break
        best = remaining.pop(best_idx)
        if best.duration < MIN_CLIP_DURATION:
            continue
        selected.append(best)
        acc += best.duration
        remaining = [c for c in remaining if not _overlaps(c.start, c.end, best.start, best.end)]

    return selected


def generate_edit_decision(
    duration: float,
    transcript_segments: list[dict],
    silence_segments: list[dict],
    platform: str = "douyin",
    style: str = "dynamic",
    target_duration: float | None = None,
    scenes: list[dict] | None = None,
    visual_report: dict | None = None,
) -> dict:
    candidates: list[CandidateClip] = []
    rejected: list[dict] = []

    if transcript_segments:
        for seg in transcript_segments:
            start = float(seg.get("start", 0))
            end = float(seg.get("end", 0))
            text = str(seg.get("text", "")).strip()
            if end - start < MIN_CLIP_DURATION:
                continue

            if _contains_any(text, BAD_PHRASES):
                rejected.append(
                    {
                        "source_start": start,
                        "source_end": end,
                        "keep": False,
                        "reason": "failed_take_or_filler",
                        "text": text,
                    }
                )
                continue

            chunks = _chunk_range(start, end, max_clip_duration=MAX_CLIP_DURATION)
            for chunk_start, chunk_end in chunks:
                clip_duration = chunk_end - chunk_start
                score = _text_score(text)
                score += max(0.0, 1.1 - abs(clip_duration - 2.8) * 0.28)
                if chunk_start < 3.0:
                    score += 0.75
                elif chunk_start < 12.0:
                    score += 0.35
                if _near_scene_boundary(chunk_start, scenes):
                    score += 0.25
                score += _silence_penalty(chunk_start, chunk_end, silence_segments)
                score += _visual_adjustment(chunk_start, chunk_end, visual_report)
                if style in {"dynamic", "dance", "product"} and clip_duration > 4.2:
                    score -= 0.2
                candidates.append(
                    CandidateClip(
                        start=chunk_start,
                        end=chunk_end,
                        score=score,
                        reason="speech_semantic_ranked",
                        text=text,
                    )
                )
    else:
        cursor = 0.0
        for sil in silence_segments:
            s = float(sil.get("start", 0))
            e = float(sil.get("end", 0))
            if cursor < s:
                for chunk_start, chunk_end in _chunk_range(cursor, s, max_clip_duration=4.5):
                    clip_duration = chunk_end - chunk_start
                    score = 0.6 + max(0.0, 1.0 - abs(clip_duration - 2.5) * 0.35)
                    candidates.append(CandidateClip(chunk_start, chunk_end, score, "non_silent_interval"))
            rejected.append({"source_start": s, "source_end": e, "keep": False, "reason": "silence"})
            cursor = e
        if cursor < duration:
            for chunk_start, chunk_end in _chunk_range(cursor, duration, max_clip_duration=4.5):
                clip_duration = chunk_end - chunk_start
                score = 0.6 + max(0.0, 1.0 - abs(clip_duration - 2.5) * 0.35)
                candidates.append(CandidateClip(chunk_start, chunk_end, score, "non_silent_interval"))

    selected = _select_diverse(candidates, target_duration)
    selected = _merge_adjacent(selected)
    selected = _trim_to_target(selected, target_duration)

    cuts: list[dict] = [
        {
            "source_start": round(c.start, 3),
            "source_end": round(c.end, 3),
            "keep": True,
            "reason": c.reason,
            "text": c.text,
            "score": round(c.score, 3),
        }
        for c in selected
    ]
    cuts.extend(rejected)
    cuts.sort(key=lambda x: (float(x.get("source_start", 0)), float(x.get("source_end", 0))))

    if not any(c.get("keep") for c in cuts):
        fallback_end = min(duration, target_duration) if target_duration else duration
        cuts.append({"source_start": 0.0, "source_end": round(fallback_end, 3), "keep": True, "reason": "fallback_keep"})

    return {
        "project": {"platform": platform, "style": style, "target_duration": target_duration, "aspect_ratio": "9:16"},
        "cuts": cuts,
        "subtitles": {"style": "bold_center_bottom", "highlight_keywords": True},
        "music": {"mood": "auto", "volume": 0.18, "ducking": True},
        "effects": [],
        "pip": [],
    }

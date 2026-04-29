from __future__ import annotations

from dataclasses import dataclass


HIGH_VALUE_KEYWORDS = [
    "重点",
    "核心",
    "结论",
    "方法",
    "步骤",
    "问题",
    "解决",
    "实测",
    "教程",
    "对比",
    "推荐",
    "提升",
]


@dataclass(frozen=True)
class OptimizePlan:
    style: str
    target_duration: float
    tag: str


def build_optimize_plans(style: str, target_duration: float, max_candidates: int = 8) -> list[OptimizePlan]:
    duration_base = max(8.0, float(target_duration or 30.0))
    styles = [style, "dynamic", "clean", "product", "tutorial_step"]
    seen_styles: list[str] = []
    for s in styles:
        s = (s or "").strip().lower() or "dynamic"
        if s not in seen_styles:
            seen_styles.append(s)

    targets = [
        duration_base,
        max(8.0, duration_base - 2.0),
        duration_base + 2.0,
        max(8.0, duration_base * 0.9),
        duration_base * 1.08,
    ]
    target_list: list[float] = []
    for t in targets:
        t = round(float(t), 2)
        if t not in target_list:
            target_list.append(t)

    plans: list[OptimizePlan] = []
    for s in seen_styles:
        for t in target_list:
            plans.append(OptimizePlan(style=s, target_duration=t, tag=f"{s}-{t:g}s"))
            if len(plans) >= max(1, max_candidates):
                return plans
    return plans


def _overlap(a_start: float, a_end: float, b_start: float, b_end: float) -> float:
    left = max(a_start, b_start)
    right = min(a_end, b_end)
    return max(0.0, right - left)


def _safe_float(value: object, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def score_decision(
    decision: dict,
    *,
    source_duration: float,
    target_duration: float | None,
    visual_report: dict | None = None,
) -> dict:
    cuts = decision.get("cuts", []) if isinstance(decision, dict) else []
    kept = [c for c in cuts if c.get("keep")]
    kept.sort(key=lambda x: (_safe_float(x.get("source_start")), _safe_float(x.get("source_end"))))

    if not kept:
        return {
            "score": 0.0,
            "metrics": {
                "duration": 0.0,
                "clip_count": 0.0,
                "coverage": 0.0,
                "semantic": 0.0,
                "hook": 0.0,
                "visual_penalty": 30.0,
            },
        }

    keep_duration = sum(max(0.0, _safe_float(c.get("source_end")) - _safe_float(c.get("source_start"))) for c in kept)
    desired_duration = float(target_duration or keep_duration or 1.0)
    duration_err = abs(keep_duration - desired_duration) / max(1.0, desired_duration)
    duration_score = max(0.0, 32.0 * (1.0 - 1.25 * duration_err))

    clip_count = len(kept)
    style = str(decision.get("project", {}).get("style", "dynamic")).lower()
    desired_clips = 10.0 if style in {"dynamic", "product", "dance"} else 8.0
    clip_count_score = max(0.0, 18.0 - abs(clip_count - desired_clips) * 2.2)

    starts = [_safe_float(c.get("source_start")) for c in kept]
    ends = [_safe_float(c.get("source_end")) for c in kept]
    timeline_span = max(0.0, max(ends) - min(starts))
    coverage_ratio = timeline_span / max(1.0, source_duration)
    coverage_score = min(15.0, max(0.0, coverage_ratio * 20.0))

    texts = [str(c.get("text", "")).strip() for c in kept if str(c.get("text", "")).strip()]
    avg_text_len = (sum(len(t) for t in texts) / len(texts)) if texts else 0.0
    keyword_hits = sum(1 for t in texts for kw in HIGH_VALUE_KEYWORDS if kw in t)
    semantic_score = min(16.0, avg_text_len / 10.0 + keyword_hits * 0.55)

    first_start = min(starts)
    hook_score = max(0.0, 8.0 - first_start * 0.35) if first_start > 0 else 8.0

    visual_penalty = 0.0
    low_quality = (visual_report or {}).get("low_quality_ranges", []) or []
    if low_quality and keep_duration > 0:
        low_overlap = 0.0
        for c in kept:
            cs = _safe_float(c.get("source_start"))
            ce = _safe_float(c.get("source_end"))
            for seg in low_quality:
                low_overlap += _overlap(cs, ce, _safe_float(seg.get("start")), _safe_float(seg.get("end")))
        low_ratio = min(1.0, low_overlap / keep_duration)
        visual_penalty = low_ratio * 12.0

    score = duration_score + clip_count_score + coverage_score + semantic_score + hook_score - visual_penalty
    score = max(0.0, min(100.0, score))

    return {
        "score": round(score, 3),
        "metrics": {
            "duration": round(duration_score, 3),
            "clip_count": round(clip_count_score, 3),
            "coverage": round(coverage_score, 3),
            "semantic": round(semantic_score, 3),
            "hook": round(hook_score, 3),
            "visual_penalty": round(visual_penalty, 3),
            "keep_duration": round(keep_duration, 3),
            "keep_count": clip_count,
            "coverage_ratio": round(coverage_ratio, 3),
        },
    }

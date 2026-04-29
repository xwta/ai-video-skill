from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .timeline import EditTimeline, SegmentKind, TimeRange, TimelineAction, TimelineSegment, invert_ranges, merge_ranges


@dataclass
class CutStrategyConfig:
    margin_before: float = 0.18
    margin_after: float = 0.24
    min_clip_duration: float = 0.45
    min_cut_duration: float = 0.35
    filler_words: tuple[str, ...] = ("嗯", "啊", "额", "然后", "就是", "那个", "怎么说呢")
    failed_take_words: tuple[str, ...] = ("重来", "说错了", "不要这段", "等一下", "卡住了")
    keep_first_hook_seconds: float = 2.0
    allow_speedup_silence: bool = True
    silence_speed: float = 3.0


def _range_from_obj(obj: dict[str, Any]) -> TimeRange:
    return TimeRange(float(obj["start"]), float(obj["end"]))


def _contains_any(text: str, words: tuple[str, ...]) -> bool:
    return any(w in text for w in words)


def build_timeline(
    *,
    source: str,
    duration: float,
    transcript_segments: list[dict[str, Any]] | None = None,
    silence_segments: list[dict[str, Any]] | None = None,
    black_segments: list[dict[str, Any]] | None = None,
    blurry_segments: list[dict[str, Any]] | None = None,
    manual_cut_ranges: list[dict[str, Any]] | None = None,
    manual_keep_ranges: list[dict[str, Any]] | None = None,
    config: CutStrategyConfig | None = None,
) -> EditTimeline:
    """Build an editor-friendly timeline.

    This follows a conservative rule:
    - Never cut manual keep ranges.
    - Cut failed takes.
    - Cut long silence/black/blurry regions.
    - Keep a short hook at the beginning unless explicitly cut manually.
    """
    cfg = config or CutStrategyConfig()
    timeline = EditTimeline(source=source, duration=duration)

    manual_keep = [_range_from_obj(x) for x in (manual_keep_ranges or [])]
    manual_cut = [_range_from_obj(x) for x in (manual_cut_ranges or [])]
    cut_ranges: list[TimeRange] = []

    for item in transcript_segments or []:
        text = str(item.get("text", "")).strip()
        r = _range_from_obj(item)
        if _contains_any(text, cfg.failed_take_words):
            cut_ranges.append(r.expand(cfg.margin_before, cfg.margin_after, max_end=duration))
            timeline.add(TimelineSegment(r, SegmentKind.SPEECH, -1.0, TimelineAction.CUT, reason=f"failed take phrase: {text}"))
        elif _contains_any(text, cfg.filler_words) and r.duration < 1.2:
            cut_ranges.append(r.expand(0.05, 0.05, max_end=duration))
            timeline.add(TimelineSegment(r, SegmentKind.SPEECH, -0.4, TimelineAction.CUT, reason=f"short filler phrase: {text}"))
        else:
            timeline.add(TimelineSegment(r, SegmentKind.SPEECH, 0.8, TimelineAction.KEEP, reason="speech content"))

    for item in silence_segments or []:
        r = _range_from_obj(item)
        if r.duration >= cfg.min_cut_duration:
            action = TimelineAction.SPEED_UP if cfg.allow_speedup_silence and r.duration < 1.8 else TimelineAction.CUT
            speed = cfg.silence_speed if action == TimelineAction.SPEED_UP else 1.0
            if action == TimelineAction.CUT:
                cut_ranges.append(r.expand(cfg.margin_before, cfg.margin_after, max_end=duration))
            timeline.add(TimelineSegment(r, SegmentKind.SILENCE, -0.7, action, speed=speed, reason="silent interval"))

    for item, kind, reason in [
        (black_segments or [], SegmentKind.BLACK, "black screen"),
        (blurry_segments or [], SegmentKind.BLURRY, "blurry frames"),
    ]:
        for raw in item:
            r = _range_from_obj(raw)
            if r.duration >= cfg.min_cut_duration:
                cut_ranges.append(r)
                timeline.add(TimelineSegment(r, kind, -0.8, TimelineAction.CUT, reason=reason))

    cut_ranges.extend(manual_cut)

    # Preserve opening hook when possible.
    hook = TimeRange(0.0, min(duration, cfg.keep_first_hook_seconds))
    cut_ranges = [r for r in cut_ranges if not r.overlaps(hook)]

    # Never cut manual keep ranges.
    filtered_cuts: list[TimeRange] = []
    for r in merge_ranges(cut_ranges):
        if any(r.overlaps(k) for k in manual_keep):
            timeline.warnings.append(f"Skipped cut {r.start:.2f}-{r.end:.2f} because it overlaps manual keep range.")
        else:
            filtered_cuts.append(r)

    keep_ranges = [r for r in invert_ranges(filtered_cuts, duration) if r.duration >= cfg.min_clip_duration]
    for r in keep_ranges:
        timeline.add(TimelineSegment(r, SegmentKind.MANUAL, 0.5, TimelineAction.KEEP, reason="final keep range"))

    return timeline

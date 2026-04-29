from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Iterable


class SegmentKind(str, Enum):
    SPEECH = "speech"
    SILENCE = "silence"
    SCENE = "scene"
    BLACK = "black"
    BLURRY = "blurry"
    MOTION = "motion"
    MANUAL = "manual"


class TimelineAction(str, Enum):
    KEEP = "keep"
    CUT = "cut"
    SPEED_UP = "speed_up"
    FREEZE = "freeze"
    EXPORT_ONLY = "export_only"


@dataclass(frozen=True)
class TimeRange:
    start: float
    end: float

    def __post_init__(self) -> None:
        if self.start < 0:
            raise ValueError("TimeRange.start must be >= 0")
        if self.end < self.start:
            raise ValueError("TimeRange.end must be >= start")

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)

    def overlaps(self, other: "TimeRange") -> bool:
        return self.start < other.end and other.start < self.end

    def expand(self, before: float = 0.0, after: float = 0.0, min_start: float = 0.0, max_end: float | None = None) -> "TimeRange":
        end = self.end + after
        if max_end is not None:
            end = min(end, max_end)
        return TimeRange(max(min_start, self.start - before), end)


@dataclass
class TimelineSegment:
    range: TimeRange
    kind: SegmentKind
    score: float = 0.0
    action: TimelineAction = TimelineAction.KEEP
    speed: float = 1.0
    reason: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["range"] = {"start": self.range.start, "end": self.range.end, "duration": self.range.duration}
        data["kind"] = self.kind.value
        data["action"] = self.action.value
        return data


@dataclass
class EditTimeline:
    source: str
    duration: float
    segments: list[TimelineSegment] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def add(self, segment: TimelineSegment) -> None:
        self.segments.append(segment)

    def kept_segments(self) -> list[TimelineSegment]:
        return [s for s in self.segments if s.action != TimelineAction.CUT and s.range.duration > 0]

    def cut_segments(self) -> list[TimelineSegment]:
        return [s for s in self.segments if s.action == TimelineAction.CUT and s.range.duration > 0]

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "duration": self.duration,
            "segments": [s.to_dict() for s in sorted(self.segments, key=lambda x: (x.range.start, x.range.end))],
            "warnings": self.warnings,
        }


def merge_ranges(ranges: Iterable[TimeRange], gap_tolerance: float = 0.05) -> list[TimeRange]:
    ordered = sorted((r for r in ranges if r.duration > 0), key=lambda r: (r.start, r.end))
    if not ordered:
        return []
    merged = [ordered[0]]
    for current in ordered[1:]:
        prev = merged[-1]
        if current.start <= prev.end + gap_tolerance:
            merged[-1] = TimeRange(prev.start, max(prev.end, current.end))
        else:
            merged.append(current)
    return merged


def invert_ranges(cut_ranges: Iterable[TimeRange], duration: float, min_duration: float = 0.05) -> list[TimeRange]:
    cuts = merge_ranges(cut_ranges)
    kept: list[TimeRange] = []
    cursor = 0.0
    for cut in cuts:
        if cut.start - cursor >= min_duration:
            kept.append(TimeRange(cursor, cut.start))
        cursor = max(cursor, cut.end)
    if duration - cursor >= min_duration:
        kept.append(TimeRange(cursor, duration))
    return kept

from __future__ import annotations

import csv
import json
from pathlib import Path

from .timeline import EditTimeline


def export_timeline_json(timeline: EditTimeline, output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(timeline.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    return output


def export_segments_csv(timeline: EditTimeline, output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["start", "end", "duration", "kind", "action", "speed", "score", "reason"])
        writer.writeheader()
        for seg in sorted(timeline.segments, key=lambda s: (s.range.start, s.range.end)):
            writer.writerow({
                "start": f"{seg.range.start:.3f}",
                "end": f"{seg.range.end:.3f}",
                "duration": f"{seg.range.duration:.3f}",
                "kind": seg.kind.value,
                "action": seg.action.value,
                "speed": seg.speed,
                "score": seg.score,
                "reason": seg.reason,
            })
    return output


def export_premiere_marker_csv(timeline: EditTimeline, output_path: str | Path) -> Path:
    """Export a simple marker CSV that can be imported or adapted for NLE workflows."""
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["Name", "Start", "Duration", "Comment"])
        writer.writeheader()
        for idx, seg in enumerate(timeline.segments, start=1):
            writer.writerow({
                "Name": f"{seg.action.value}_{idx}",
                "Start": f"{seg.range.start:.3f}",
                "Duration": f"{seg.range.duration:.3f}",
                "Comment": f"{seg.kind.value}: {seg.reason}",
            })
    return output

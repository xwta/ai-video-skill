from __future__ import annotations

import re
from pathlib import Path

from .utils import ensure_tool, run_cmd

SILENCE_RE = re.compile(r"silence_(start|end):\s*([0-9.]+)")


def extract_audio(input_video: str | Path, output_wav: str | Path) -> str:
    ensure_tool("ffmpeg")
    Path(output_wav).parent.mkdir(parents=True, exist_ok=True)
    run_cmd(["ffmpeg", "-y", "-i", str(input_video), "-vn", "-ac", "1", "-ar", "16000", str(output_wav)])
    return str(output_wav)


def detect_silence(input_media: str | Path, min_silence_duration: float = 0.8, silence_threshold: str = "-35dB") -> list[dict[str, float]]:
    ensure_tool("ffmpeg")
    cmd = [
        "ffmpeg", "-i", str(input_media), "-af",
        f"silencedetect=noise={silence_threshold}:d={min_silence_duration}",
        "-f", "null", "-",
    ]
    try:
        result = run_cmd(cmd)
        text = result.stderr
    except RuntimeError as exc:
        text = str(exc)
    events = [(m.group(1), float(m.group(2))) for m in SILENCE_RE.finditer(text)]
    segments: list[dict[str, float]] = []
    current_start: float | None = None
    for kind, ts in events:
        if kind == "start":
            current_start = ts
        elif kind == "end" and current_start is not None:
            segments.append({"start": current_start, "end": ts, "duration": max(0.0, ts - current_start)})
            current_start = None
    return segments

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .utils import ensure_tool, run_cmd


def _fps(value: str | None) -> float:
    if not value or value == "0/0":
        return 0.0
    if "/" in value:
        num, den = value.split("/", 1)
        return float(num) / float(den or 1)
    return float(value)


def probe_video(input_video: str | Path) -> dict[str, Any]:
    ensure_tool("ffprobe")
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(input_video)
    ]
    result = run_cmd(cmd)
    data = json.loads(result.stdout)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    audio = next((s for s in streams if s.get("codec_type") == "audio"), {})
    return {
        "path": str(input_video),
        "duration": float(data.get("format", {}).get("duration", 0) or 0),
        "width": int(video.get("width", 0) or 0),
        "height": int(video.get("height", 0) or 0),
        "fps": _fps(video.get("avg_frame_rate") or video.get("r_frame_rate")),
        "video_codec": video.get("codec_name"),
        "audio_codec": audio.get("codec_name"),
        "has_audio": bool(audio),
        "audio_stream": audio,
    }

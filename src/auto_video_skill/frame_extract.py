from __future__ import annotations

from pathlib import Path

from .utils import ensure_tool, run_cmd


def extract_frames(input_video: str | Path, output_dir: str | Path, every_seconds: float = 2.0) -> list[dict[str, object]]:
    ensure_tool("ffmpeg")
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    pattern = out / "frame_%05d.jpg"
    run_cmd(["ffmpeg", "-y", "-i", str(input_video), "-vf", f"fps=1/{every_seconds}", "-q:v", "3", str(pattern)])
    frames = sorted(out.glob("frame_*.jpg"))
    return [{"path": str(p), "timestamp": idx * every_seconds} for idx, p in enumerate(frames)]

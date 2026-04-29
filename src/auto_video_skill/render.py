from __future__ import annotations

from pathlib import Path

from .utils import ensure_tool, run_cmd


def _escape_filter_path(path: str | Path) -> str:
    p = Path(path).resolve().as_posix()
    # FFmpeg filter args on Windows need ':' escaped in absolute paths.
    p = p.replace(":", r"\:")
    p = p.replace("'", r"\'")
    return p


def _concat_file_line(path: Path) -> str:
    # Single-quote escaping for concat demuxer file lines.
    escaped = str(path).replace("'", "'\\''")
    return f"file '{escaped}'\n"


def render_video(
    input_video: str | Path,
    output_video: str | Path,
    edit_decision: dict,
    subtitles_ass: str | Path | None = None,
    music_file: str | Path | None = None,
    music_volume: float = 0.18,
    width: int = 1080,
    height: int = 1920,
) -> dict:
    ensure_tool("ffmpeg")
    out = Path(output_video)
    out.parent.mkdir(parents=True, exist_ok=True)
    warnings: list[str] = []

    kept = [c for c in edit_decision.get("cuts", []) if c.get("keep")]
    kept.sort(key=lambda x: (float(x.get("source_start", 0)), float(x.get("source_end", 0))))
    if not kept:
        kept = [{"source_start": 0, "source_end": None}]

    temp_dir = out.parent / "_clips"
    temp_dir.mkdir(exist_ok=True)
    clip_paths: list[Path] = []
    for i, cut in enumerate(kept):
        clip = temp_dir / f"clip_{i:04d}.mp4"
        cmd = ["ffmpeg", "-y", "-ss", str(cut["source_start"]), "-i", str(input_video)]
        if cut.get("source_end") is not None:
            cmd += ["-t", str(float(cut["source_end"]) - float(cut["source_start"]))]
        cmd += ["-c", "copy", str(clip)]
        run_cmd(cmd)
        clip_paths.append(clip)

    concat_file = out.parent / "concat.txt"
    concat_file.write_text("".join(_concat_file_line(p) for p in clip_paths), encoding="utf-8")
    merged = out.parent / "merged.mp4"
    run_cmd(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(merged)])

    vf_parts = [f"scale={width}:{height}:force_original_aspect_ratio=increase", f"crop={width}:{height}"]
    if subtitles_ass:
        vf_parts.append(f"ass='{_escape_filter_path(subtitles_ass)}'")
    vf = ",".join(vf_parts)

    if music_file:
        render_cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(merged),
            "-i",
            str(music_file),
            "-filter_complex",
            f"[1:a]volume={music_volume}[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[a]",
            "-map",
            "0:v",
            "-map",
            "[a]",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-shortest",
            str(out),
        ]
    else:
        render_cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(merged),
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "20",
            "-c:a",
            "aac",
            str(out),
        ]

    try:
        run_cmd(render_cmd)
    except RuntimeError as exc:
        # Fallback: if subtitle burn-in fails, retry once without subtitle filter.
        if subtitles_ass:
            warnings.append(f"Subtitle burn-in failed, retried without ASS: {exc}")
            fallback_vf = ",".join(vf_parts[:2])
            if music_file:
                fallback_cmd = [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(merged),
                    "-i",
                    str(music_file),
                    "-filter_complex",
                    f"[1:a]volume={music_volume}[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[a]",
                    "-map",
                    "0:v",
                    "-map",
                    "[a]",
                    "-vf",
                    fallback_vf,
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "20",
                    "-c:a",
                    "aac",
                    "-shortest",
                    str(out),
                ]
            else:
                fallback_cmd = [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(merged),
                    "-vf",
                    fallback_vf,
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "20",
                    "-c:a",
                    "aac",
                    str(out),
                ]
            run_cmd(fallback_cmd)
        else:
            raise

    return {"output": str(out), "clips": len(clip_paths), "warnings": warnings}

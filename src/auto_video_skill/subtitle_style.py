from __future__ import annotations

from pathlib import Path

from .utils import seconds_to_ass_time, seconds_to_srt_time


def write_srt(segments: list[dict], path: str | Path) -> str:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    for idx, seg in enumerate(segments, start=1):
        text = str(seg.get("text", "")).strip()
        if not text:
            continue
        lines += [
            str(idx),
            f"{seconds_to_srt_time(float(seg['start']))} --> {seconds_to_srt_time(float(seg['end']))}",
            text,
            "",
        ]
    p.write_text("\n".join(lines), encoding="utf-8")
    return str(p)


def write_ass(segments: list[dict], path: str | Path, width: int = 1080, height: int = 1920) -> str:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    font_size = 68 if height >= 1600 else 48
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Default,Arial,{font_size},&H00FFFFFF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,2,2,80,80,180,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    events = []
    for seg in segments:
        text = str(seg.get("text", "")).strip().replace("\n", "\\N")
        if text:
            events.append(f"Dialogue: 0,{seconds_to_ass_time(float(seg['start']))},{seconds_to_ass_time(float(seg['end']))},Default,,0,0,0,,{text}")
    p.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return str(p)

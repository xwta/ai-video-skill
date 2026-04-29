from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class SubtitleSegmentationConfig:
    max_chars_per_line: int = 16
    max_lines: int = 1
    min_duration: float = 0.8
    max_duration: float = 3.8
    punctuation: str = "，。！？；,.!?;"


def normalize_text(text: str) -> str:
    replacements = {
        " ,": ",",
        " .": ".",
        " !": "!",
        " ?": "?",
        " ，": "，",
        " 。": "。",
        " ！": "！",
        " ？": "？",
    }
    text = " ".join(text.strip().split())
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text


def split_text_for_mobile(text: str, max_chars: int = 16, punctuation: str = "，。！？；,.!?;") -> list[str]:
    text = normalize_text(text)
    if len(text) <= max_chars:
        return [text]
    chunks: list[str] = []
    buf = ""
    for ch in text:
        buf += ch
        if len(buf) >= max_chars or ch in punctuation:
            chunks.append(buf.strip())
            buf = ""
    if buf.strip():
        chunks.append(buf.strip())

    # Rebalance very short tail.
    if len(chunks) >= 2 and len(chunks[-1]) <= 4:
        chunks[-2] += chunks[-1]
        chunks.pop()
    return chunks


def segment_transcript_for_subtitles(
    transcript_segments: list[dict[str, Any]],
    config: SubtitleSegmentationConfig | None = None,
) -> list[dict[str, Any]]:
    """Convert raw ASR segments into readable mobile subtitles.

    The algorithm is deterministic and works without an LLM. A later LLM pass can
    call this function after correction/translation.
    """
    cfg = config or SubtitleSegmentationConfig()
    output: list[dict[str, Any]] = []

    for seg in transcript_segments:
        start = float(seg["start"])
        end = float(seg["end"])
        text = normalize_text(str(seg.get("text", "")))
        if not text:
            continue

        chunks = split_text_for_mobile(text, cfg.max_chars_per_line, cfg.punctuation)
        duration = max(cfg.min_duration, end - start)
        per = min(cfg.max_duration, max(cfg.min_duration, duration / max(1, len(chunks))))

        cursor = start
        for chunk in chunks:
            chunk_end = min(end, cursor + per)
            if chunk_end <= cursor:
                chunk_end = cursor + cfg.min_duration
            output.append({"start": round(cursor, 3), "end": round(chunk_end, 3), "text": chunk})
            cursor = chunk_end

    return output

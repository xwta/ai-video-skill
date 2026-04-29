from __future__ import annotations

from pathlib import Path
from typing import Any


def transcribe_audio(audio_path: str | Path, language: str = "auto", model_size: str = "small") -> dict[str, Any]:
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError("faster-whisper is not installed. Run: pip install faster-whisper") from exc

    model = WhisperModel(model_size, device="auto", compute_type="auto")
    kwargs = {} if language == "auto" else {"language": language}
    segments, info = model.transcribe(str(audio_path), vad_filter=True, **kwargs)
    items = []
    for seg in segments:
        confidence = None
        avg_logprob = getattr(seg, "avg_logprob", None)
        if avg_logprob is not None:
            # Convert typical whisper log-probability range to a rough 0-1 confidence.
            confidence = max(0.0, min(1.0, (float(avg_logprob) + 1.5) / 1.5))
        items.append({
            "start": float(seg.start),
            "end": float(seg.end),
            "text": seg.text.strip(),
            "confidence": confidence,
        })
    return {
        "language": getattr(info, "language", language),
        "duration": getattr(info, "duration", None),
        "segments": items,
    }

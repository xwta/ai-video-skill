#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from auto_video_skill.audio_analyze import extract_audio
from auto_video_skill.subtitle_style import write_srt
from auto_video_skill.transcribe import transcribe_audio


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--language", default="auto")
    args = parser.parse_args()
    output = Path(args.output)
    audio = output.with_suffix(".wav")
    extract_audio(args.input, audio)
    result = transcribe_audio(audio, language=args.language)
    write_srt(result["segments"], output)
    print(output)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

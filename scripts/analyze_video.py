#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from auto_video_skill.audio_analyze import detect_silence, extract_audio
from auto_video_skill.frame_extract import extract_frames
from auto_video_skill.probe import probe_video
from auto_video_skill.scene_detect import detect_scenes
from auto_video_skill.utils import write_json
from auto_video_skill.vision_analyze import analyze_keyframes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    input_video = Path(args.input)
    out = Path(args.output)
    work = out.parent
    work.mkdir(parents=True, exist_ok=True)
    metadata = probe_video(input_video)
    silence = []
    if metadata.get("has_audio"):
        audio = extract_audio(input_video, work / "audio.wav")
        silence = detect_silence(audio)
    frames = extract_frames(input_video, work / "frames")
    data = {
        "metadata": metadata,
        "silence_segments": silence,
        "scenes": detect_scenes(input_video, float(metadata.get("duration", 0))),
        "frames": frames,
        "visual_report": analyze_keyframes(frames),
    }
    write_json(out, data)
    print(out)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

from __future__ import annotations
from dataclasses import dataclass, asdict
from pathlib import Path
import json
@dataclass
class BeatInfo:
    tempo: float; beats: list[float]; downbeats: list[float]; onset_times: list[float]; confidence: float; warnings: list[str]|None=None
def detect_beats(audio_path: str)->BeatInfo:
    try:
        import librosa  # type: ignore
        y,sr=librosa.load(audio_path, mono=True); tempo,beat_frames=librosa.beat.beat_track(y=y,sr=sr); beats=librosa.frames_to_time(beat_frames,sr=sr).tolist(); onset_env=librosa.onset.onset_strength(y=y,sr=sr); onset_frames=librosa.onset.onset_detect(onset_envelope=onset_env,sr=sr); onsets=librosa.frames_to_time(onset_frames,sr=sr).tolist(); return BeatInfo(float(tempo),[float(x) for x in beats],[float(x) for x in beats[::4]],[float(x) for x in onsets],.75)
    except Exception as exc: return BeatInfo(0,[],[],[],0,[f"librosa beat detection unavailable: {exc}"])
def save_beat_info(info: BeatInfo, path: str|Path)->None: Path(path).write_text(json.dumps(asdict(info), ensure_ascii=False, indent=2), encoding="utf-8")

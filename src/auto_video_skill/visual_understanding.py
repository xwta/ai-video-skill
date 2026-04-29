from __future__ import annotations
from typing import Protocol
from pathlib import Path
import json
class VisualUnderstandingBackend(Protocol):
    def describe_frames(self, frame_paths: list[str], prompt: str)->list[dict]: ...
class RuleBasedVisualUnderstanding:
    def describe_frames(self, frame_paths: list[str], prompt: str="")->list[dict]:
        return [{"time":float(i),"frame_path":fp,"description":"rule-based frame analysis fallback","scene_type":"unknown","subjects":[],"actions":[],"emotion":"unknown","quality":0.6,"cover_score":0.5,"effect_suggestions":[],"pip_suggestions":[],"warnings":["No AI visual backend configured"]} for i,fp in enumerate(frame_paths)]
def analyze_visual_understanding(frame_paths: list[str], backend: VisualUnderstandingBackend|None=None, prompt: str="")->list[dict]: return (backend or RuleBasedVisualUnderstanding()).describe_frames(frame_paths, prompt)
def save_frame_understanding(reports: list[dict], path: str|Path)->None: Path(path).write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding="utf-8")

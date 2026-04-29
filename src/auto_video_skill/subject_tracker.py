from __future__ import annotations
from dataclasses import dataclass, asdict
from pathlib import Path
import json
from typing import Literal
@dataclass
class TrackingBox:
    time: float; x: float; y: float; w: float; h: float; confidence: float; label: str="subject"
@dataclass
class TrackingTrack:
    label: str; boxes: list[TrackingBox]; source: Literal["mediapipe_face","mediapipe_object","opencv","fallback"]="fallback"; warnings: list[str]|None=None
def track_subject(video_path: str, sample_fps: float=3.0, prefer: str="face")->TrackingTrack:
    warnings=[]
    try:
        import cv2  # type: ignore
        cap=cv2.VideoCapture(video_path); fps=cap.get(cv2.CAP_PROP_FPS) or 30; width=cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1; height=cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 1; step=max(1,int(fps/sample_fps)); boxes=[]; idx=0
        while True:
            ok,_=cap.read()
            if not ok: break
            if idx%step==0: boxes.append(TrackingBox(idx/fps,width*.35,height*.2,width*.3,height*.5,.35,"center_subject"))
            idx+=1
        cap.release()
        if boxes: return TrackingTrack("subject", boxes, "opencv", warnings)
    except Exception as exc: warnings.append(f"OpenCV subject tracking fallback failed: {exc}")
    return TrackingTrack("subject", [TrackingBox(0,.35,.2,.3,.5,.2,"center_subject")], "fallback", warnings)
def save_subject_track(track: TrackingTrack, path: str|Path)->None: Path(path).write_text(json.dumps(asdict(track), ensure_ascii=False, indent=2), encoding="utf-8")

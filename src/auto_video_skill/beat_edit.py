from __future__ import annotations
from .beat_detect import BeatInfo
def _nearest(value: float, candidates: list[float], tolerance: float)->float:
    if not candidates: return value
    best=min(candidates, key=lambda x: abs(x-value)); return best if abs(best-value)<=tolerance else value
def align_cuts_to_beats(cuts: list[dict], beat_info: BeatInfo, tolerance: float=.18)->list[dict]:
    if not beat_info.beats: return cuts
    out=[]
    for cut in cuts:
        c=dict(cut)
        if c.get("keep", True):
            c["target_start"]=_nearest(float(c.get("source_start",c.get("start",0))),beat_info.beats,tolerance); c["target_end"]=_nearest(float(c.get("source_end",c.get("end",0))),beat_info.beats,tolerance); c.setdefault("reasons",[]).append("aligned to nearby beat")
        out.append(c)
    return out

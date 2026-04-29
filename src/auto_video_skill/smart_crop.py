from __future__ import annotations
from .subject_tracker import TrackingTrack
def build_smart_crop_keyframes(track: TrackingTrack, source_width: int, source_height: int, target_width: int=1080, target_height: int=1920, smoothing: float=.82)->list[dict]:
    crop_ratio=target_width/target_height; crop_h=source_height; crop_w=crop_h*crop_ratio
    if crop_w>source_width: crop_w=source_width; crop_h=crop_w/crop_ratio
    frames=[]; last_x=(source_width-crop_w)/2; last_y=(source_height-crop_h)/2
    for b in track.boxes:
        cx=b.x+b.w/2; cy=b.y+b.h*.45; desired_x=min(max(cx-crop_w/2,0),source_width-crop_w); desired_y=min(max(cy-crop_h*.45,0),source_height-crop_h); x=smoothing*last_x+(1-smoothing)*desired_x; y=smoothing*last_y+(1-smoothing)*desired_y
        frames.append({"time":b.time,"x":round(x,2),"y":round(y,2),"w":round(crop_w,2),"h":round(crop_h,2),"source":track.source}); last_x,last_y=x,y
    return frames

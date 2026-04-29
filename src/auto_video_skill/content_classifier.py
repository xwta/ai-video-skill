from __future__ import annotations
from dataclasses import dataclass
from typing import Any
@dataclass
class ContentClassification:
    content_type: str; confidence: float; reasons: list[str]
def _text(transcript: list[dict[str,Any]]|str|None)->str:
    if isinstance(transcript,str): return transcript
    if isinstance(transcript,list): return " ".join(str(s.get("text","")) for s in transcript)
    return ""
def classify_video_content(transcript=None, frame_reports=None, audio_report=None, metadata=None)->ContentClassification:
    text=_text(transcript).lower(); frame_reports=frame_reports or []; reasons=[]; scores={k:0.0 for k in ["talking_head","product_demo","tutorial","vlog","dance","mixed_clip","screen_recording","before_after"]}
    if any(k in text for k in ["购买","下单","价格","优惠","产品","功能","好用","链接","折扣"]): scores["product_demo"]+=.45; reasons.append("product keywords")
    if any(k in text for k in ["第一步","第二步","教程","操作","点击","设置","安装","方法","步骤"]): scores["tutorial"]+=.42; reasons.append("tutorial keywords")
    if any(k in text for k in ["今天","我","大家","分享","告诉你","为什么","如何"]): scores["talking_head"]+=.25; reasons.append("speech-heavy keywords")
    if any(k in text for k in ["vlog","探店","旅行","日常","今天去了","记录"]): scores["vlog"]+=.35; reasons.append("vlog keywords")
    if any(k in text for k in ["跳舞","舞蹈","卡点","节奏","音乐"]): scores["dance"]+=.5; reasons.append("dance/music keywords")
    scene_types=[str(f.get("scene_type","")) for f in frame_reports]
    if scene_types.count("screen") or "screen_recording" in scene_types: scores["screen_recording"]+=.5; reasons.append("screen-like frames")
    if any("before" in s or "after" in s or "对比" in text for s in scene_types): scores["before_after"]+=.5; reasons.append("before/after signal")
    if not reasons: scores["mixed_clip"]=.35; reasons.append("fallback mixed clip")
    best=max(scores.items(), key=lambda kv:kv[1]); return ContentClassification(best[0], min(.95,max(.35,best[1])), reasons)

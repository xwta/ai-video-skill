from __future__ import annotations
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Literal
import json
@dataclass
class AssetItem:
    path: str; type: Literal["video","image","audio","logo","subtitle","overlay"]; role: str; start: float|None=None; end: float|None=None; placement: str="auto"; priority: int=0
def _asset_type(p: Path)->str:
    ext=p.suffix.lower()
    if ext in {".mp4",".mov",".mkv",".webm"}: return "video"
    if ext in {".mp3",".wav",".aac",".m4a"}: return "audio"
    if ext in {".srt",".ass"}: return "subtitle"
    if "logo" in p.stem.lower(): return "logo"
    if ext in {".png",".jpg",".jpeg",".webp"}: return "image"
    return "overlay"
def _role(p: Path)->str:
    name=p.stem.lower()
    for prefix,role in [("broll_","broll"),("product_closeup_","product_closeup"),("screenshot_step_","tutorial_screenshot"),("reaction","reaction"),("logo","logo")]:
        if name.startswith(prefix) or name==prefix.rstrip("_"): return role
    return "extra"
def load_assets(asset_dir: str|Path|None)->list[AssetItem]:
    if not asset_dir: return []
    root=Path(asset_dir)
    if not root.exists(): return []
    return [AssetItem(str(p), _asset_type(p), _role(p)) for p in sorted(root.rglob("*")) if p.is_file()]
def plan_multi_asset_timeline(assets: list[AssetItem], duration: float, low_value_segments: list[dict]|None=None)->list[dict]:
    plan=[]; cursor=2.0
    for a in assets:
        item=asdict(a)
        if a.role=="logo": item.update({"start":0,"end":duration,"placement":"top_right","mode":"watermark"})
        elif a.role in {"broll","product_closeup","tutorial_screenshot"}: item.update({"start":cursor,"end":min(duration,cursor+3),"placement":"top_right" if a.role!="broll" else "full","mode":"pip" if a.role!="broll" else "overlay_keep_audio"}); cursor+=4
        else: item.update({"start":cursor,"end":min(duration,cursor+2.5),"placement":"auto","mode":"overlay"})
        plan.append(item)
    return plan
def save_asset_plan(plan: list[dict], path: str|Path)->None: Path(path).write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

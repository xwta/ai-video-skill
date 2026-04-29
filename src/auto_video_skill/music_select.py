from __future__ import annotations

from pathlib import Path

from .utils import read_json

DEFAULT_VOLUMES = {"talking_head": 0.15, "product": 0.22, "dance": 0.65, "vlog": 0.28, "dynamic": 0.18}


def select_music(assets_dir: str | Path, platform: str, style: str, mood: str = "auto") -> dict:
    assets = Path(assets_dir)
    manifest = read_json(assets / "music_manifest.json", default=[])
    warnings = []
    if not manifest:
        return {"file": None, "volume": DEFAULT_VOLUMES.get(style, 0.18), "warnings": ["No music_manifest.json or no music entries found."]}
    for item in manifest:
        moods = item.get("mood", [])
        styles = item.get("style", [])
        platforms = item.get("platform", [])
        if (mood == "auto" or mood in moods) and (style in styles or not styles) and (platform in platforms or not platforms):
            f = assets / item["file"]
            if f.exists():
                return {"file": str(f), "volume": float(item.get("volume", DEFAULT_VOLUMES.get(style, 0.18))), "warnings": warnings}
    return {"file": None, "volume": DEFAULT_VOLUMES.get(style, 0.18), "warnings": ["No matching music file found."]}

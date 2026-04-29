from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PlatformPreset:
    name: str
    width: int
    height: int
    fps: int | None
    max_subtitle_chars: int
    subtitle_bottom_margin: int
    music_volume_speech: float
    music_volume_no_speech: float
    hook_seconds: float
    default_style: str


PRESETS: dict[str, PlatformPreset] = {
    "douyin": PlatformPreset("douyin", 1080, 1920, 30, 16, 180, 0.15, 0.34, 2.0, "dynamic"),
    "tiktok": PlatformPreset("tiktok", 1080, 1920, 30, 16, 180, 0.15, 0.34, 2.0, "dynamic"),
    "youtube_shorts": PlatformPreset("youtube_shorts", 1080, 1920, 30, 18, 170, 0.14, 0.30, 2.5, "clean"),
    "xiaohongshu": PlatformPreset("xiaohongshu", 1080, 1440, 30, 15, 150, 0.13, 0.25, 2.0, "clean_product"),
    "kuaishou": PlatformPreset("kuaishou", 1080, 1920, 30, 16, 180, 0.16, 0.36, 2.0, "dynamic"),
    "reels": PlatformPreset("reels", 1080, 1920, 30, 16, 180, 0.14, 0.32, 2.0, "dynamic"),
}


def get_preset(platform: str) -> PlatformPreset:
    key = platform.lower().strip()
    return PRESETS.get(key, PRESETS["douyin"])

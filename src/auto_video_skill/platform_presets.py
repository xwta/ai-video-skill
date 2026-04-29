from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Dict, Tuple
@dataclass(frozen=True)
class PlatformPreset:
    name: str
    resolution: Tuple[int, int] = (1080, 1920)
    aspect_ratio: str = "9:16"
    fps: int = 30
    video_codec: str = "libx264"
    audio_codec: str = "aac"
    video_bitrate: str = "8M"
    audio_bitrate: str = "192k"
    pix_fmt: str = "yuv420p"
    movflags: str = "+faststart"
    max_duration: int = 60
    subtitle_safe_bottom: int = 220
    quality_threshold_publish: int = 90
    quality_threshold_review: int = 75
PLATFORM_PRESETS: Dict[str, PlatformPreset] = {
    "douyin": PlatformPreset("douyin"),
    "tiktok": PlatformPreset("tiktok"),
    "xiaohongshu": PlatformPreset("xiaohongshu", max_duration=90, subtitle_safe_bottom=240),
    "youtube_shorts": PlatformPreset("youtube_shorts"),
    "kuaishou": PlatformPreset("kuaishou"),
    "instagram_reels": PlatformPreset("instagram_reels", max_duration=90, subtitle_safe_bottom=230),
    "bilibili_vertical": PlatformPreset("bilibili_vertical", max_duration=180, subtitle_safe_bottom=230),
}
def get_platform_preset(platform: str) -> PlatformPreset:
    return PLATFORM_PRESETS.get(platform, PLATFORM_PRESETS["douyin"])
def preset_dict(platform: str) -> dict:
    return asdict(get_platform_preset(platform))

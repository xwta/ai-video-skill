from __future__ import annotations

from pydantic import BaseModel


class AutoEditConfig(BaseModel):
    platform: str = "douyin"
    style: str = "dynamic"
    language: str = "auto"
    target_duration: float | None = 30
    aspect_ratio: str = "9:16"
    music_mood: str = "auto"
    subtitle_style: str = "default"

"""Image backends for cover generation."""
from auto_video_skill.image_backends.local_fallback import LocalFallbackImageBackend

try:  # optional dependency
    from auto_video_skill.image_backends.openai_gpt_image import OpenAIGPTImageBackend
except Exception:  # pragma: no cover
    OpenAIGPTImageBackend = None  # type: ignore

__all__ = ["LocalFallbackImageBackend", "OpenAIGPTImageBackend"]

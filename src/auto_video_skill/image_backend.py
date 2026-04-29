"""Image generation backend abstractions for cover generation.

The production pipeline must never require an AI image provider.  If no backend
is available, callers should fall back to frame-based cover generation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Protocol, runtime_checkable

ImageMode = Literal["generate", "edit", "enhance"]


@dataclass(slots=True)
class ImageGenerationRequest:
    prompt: str
    output_path: str
    reference_images: list[str] = field(default_factory=list)
    mode: ImageMode = "enhance"
    size: str = "1024x1792"
    quality: str = "high"
    n: int = 1
    metadata: dict | None = None


@dataclass(slots=True)
class ImageGenerationResult:
    output_paths: list[str]
    backend: str
    success: bool
    warnings: list[str] = field(default_factory=list)
    error: str | None = None
    revised_prompt: str | None = None


@runtime_checkable
class ImageGenerationBackend(Protocol):
    name: str

    def is_available(self) -> bool:
        ...

    def generate(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        ...


def select_image_backend(name: str | None = None, model: str | None = None) -> ImageGenerationBackend:
    """Return an image backend, preferring OpenAI when requested/available.

    This function intentionally catches import/configuration failures so the
    video pipeline can continue and use a local frame-only fallback.
    """
    requested = (name or "openai_gpt_image").lower()
    if requested in {"openai", "openai_gpt_image", "gpt_image", "gptimages2"}:
        try:
            from auto_video_skill.image_backends.openai_gpt_image import OpenAIGPTImageBackend
            backend = OpenAIGPTImageBackend(model=model or "gpt-image-1.5")
            if backend.is_available():
                return backend
        except Exception:
            pass
    from auto_video_skill.image_backends.local_fallback import LocalFallbackImageBackend
    return LocalFallbackImageBackend()

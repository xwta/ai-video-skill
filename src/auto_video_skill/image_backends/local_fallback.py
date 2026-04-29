"""Local frame-only image backend used when AI image generation is unavailable."""
from __future__ import annotations

import shutil
from pathlib import Path

from auto_video_skill.image_backend import ImageGenerationRequest, ImageGenerationResult


class LocalFallbackImageBackend:
    name = "local_fallback"

    def is_available(self) -> bool:
        return True

    def generate(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        out = Path(request.output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        if request.reference_images:
            source = Path(request.reference_images[0])
            if source.exists():
                shutil.copyfile(source, out)
                return ImageGenerationResult(
                    output_paths=[str(out)],
                    backend=self.name,
                    success=True,
                    warnings=["Used local frame-only fallback cover."],
                )
        return ImageGenerationResult(
            output_paths=[],
            backend=self.name,
            success=False,
            warnings=["No reference frame available for local fallback cover."],
            error="missing_reference_frame",
        )

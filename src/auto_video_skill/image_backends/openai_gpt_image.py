"""OpenAI GPT Image backend.

This module is optional.  It uses OPENAI_API_KEY from the environment and
returns structured failures instead of raising into the main video pipeline.
"""
from __future__ import annotations

import base64
import os
from pathlib import Path

from auto_video_skill.image_backend import ImageGenerationRequest, ImageGenerationResult


class OpenAIGPTImageBackend:
    name = "openai_gpt_image"

    def __init__(self, model: str = "gpt-image-1.5") -> None:
        self.model = model

    def is_available(self) -> bool:
        if not os.getenv("OPENAI_API_KEY"):
            return False
        try:
            import openai  # noqa: F401
            return True
        except Exception:
            return False

    def generate(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        try:
            from openai import OpenAI
            client = OpenAI()
            n = max(1, int(request.n or 1))
            out = Path(request.output_path)
            out.parent.mkdir(parents=True, exist_ok=True)

            if request.reference_images and request.mode in {"edit", "enhance"}:
                handles = [open(p, "rb") for p in request.reference_images]
                try:
                    response = client.images.edit(
                        model=self.model,
                        image=handles if len(handles) > 1 else handles[0],
                        prompt=request.prompt,
                        size=request.size,
                        n=n,
                    )
                finally:
                    for h in handles:
                        try:
                            h.close()
                        except Exception:
                            pass
            else:
                response = client.images.generate(
                    model=self.model,
                    prompt=request.prompt,
                    size=request.size,
                    n=n,
                )

            paths: list[str] = []
            for idx, item in enumerate(response.data):
                target = out if n == 1 else out.with_name(f"{out.stem}_{idx + 1}{out.suffix}")
                data = getattr(item, "b64_json", None)
                if data:
                    target.write_bytes(base64.b64decode(data))
                else:
                    # Some SDK responses may return URLs depending on account/model settings.
                    return ImageGenerationResult(
                        output_paths=paths,
                        backend=self.name,
                        success=False,
                        warnings=["OpenAI image response did not include base64 image data."],
                        error="missing_b64_json",
                    )
                paths.append(str(target))

            return ImageGenerationResult(output_paths=paths, backend=self.name, success=True)
        except Exception as exc:
            return ImageGenerationResult(
                output_paths=[],
                backend=self.name,
                success=False,
                warnings=["OpenAI image generation failed; using frame-only fallback."],
                error=str(exc),
            )

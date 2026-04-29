"""A/B cover candidate generation helpers."""
from __future__ import annotations

from pathlib import Path

from auto_video_skill.cover_text import draw_cover_title


def generate_cover_variants(
    base_image: str,
    output_dir: str,
    titles: list[str],
    styles: list[str] | None = None,
    variants: int = 3,
) -> list[str]:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[str] = []
    for idx in range(max(1, variants)):
        title = titles[idx % len(titles)] if titles else "精彩内容"
        style = (styles or ["center"])[idx % len(styles or ["center"])]
        position = "top" if "top" in style else ("bottom" if "bottom" in style else "center")
        target = out_dir / f"cover_variant_{idx + 1}.jpg"
        result = draw_cover_title(base_image, str(target), title, position=position)
        if result.get("success"):
            paths.append(str(target))
    return paths

"""Local text drawing for covers."""
from __future__ import annotations

from pathlib import Path


def wrap_chinese_title(text: str, max_chars: int = 12) -> list[str]:
    text = (text or "精彩内容").strip()
    if len(text) <= max_chars:
        return [text]
    mid = min(max_chars, max(1, len(text) // 2))
    return [text[:mid], text[mid:mid + max_chars]]


def draw_cover_title(
    image_path: str,
    output_path: str,
    title: str,
    position: str = "center",
    font_path: str | None = None,
    max_chars: int = 12,
) -> dict:
    warnings: list[str] = []
    try:
        from PIL import Image, ImageDraw, ImageFont
        img = Image.open(image_path).convert("RGB")
        draw = ImageDraw.Draw(img)
        w, h = img.size
        lines = wrap_chinese_title(title, max_chars=max_chars)[:2]
        font_size = max(48, int(w * 0.085))
        try:
            font = ImageFont.truetype(font_path or "Arial.ttf", font_size)
        except Exception:
            font = ImageFont.load_default()
            warnings.append("Preferred cover font unavailable; used PIL default font.")
        line_h = font_size + 12
        if position == "top":
            y = int(h * 0.12)
        elif position == "bottom":
            y = int(h * 0.72)
        else:
            y = int(h * 0.48) - len(lines) * line_h // 2
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font, stroke_width=4)
            x = (w - (bbox[2] - bbox[0])) // 2
            draw.text((x, y), line, font=font, fill="white", stroke_width=5, stroke_fill="black")
            y += line_h
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        img.save(output_path, quality=92)
        return {"success": True, "output_path": output_path, "warnings": warnings}
    except Exception as exc:
        return {"success": False, "output_path": output_path, "warnings": warnings, "error": str(exc)}

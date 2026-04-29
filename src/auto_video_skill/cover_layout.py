"""Cover layout helpers."""
from __future__ import annotations

SIZES = {
    "9:16": (1080, 1920),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}

LAYOUTS = {
    "top_title": {"title_position": "top"},
    "center_title": {"title_position": "center"},
    "bottom_title": {"title_position": "bottom"},
    "product_price_tag": {"title_position": "bottom", "badge": True},
    "before_after_split": {"title_position": "top", "split": True},
}


def get_cover_size(aspect_ratio: str = "9:16") -> tuple[int, int]:
    return SIZES.get(aspect_ratio, SIZES["9:16"])


def get_layout(name: str = "center_title") -> dict:
    return LAYOUTS.get(name, LAYOUTS["center_title"]).copy()

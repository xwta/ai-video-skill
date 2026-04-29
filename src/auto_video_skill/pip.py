from __future__ import annotations


def plan_pip(style: str, duration: float) -> list[dict]:
    if style in {"tutorial", "product"}:
        return [{"start": min(3.0, duration), "end": min(duration, 12.0), "position": "top_right", "type": "detail_window", "reason": f"{style}_support"}]
    if style in {"comparison", "before_after"}:
        return [{"start": 0.0, "end": duration, "position": "split_screen", "type": "comparison", "reason": "before_after"}]
    return []

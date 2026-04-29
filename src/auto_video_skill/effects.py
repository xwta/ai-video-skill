from __future__ import annotations


def plan_effects(cuts: list[dict], style: str = "dynamic") -> list[dict]:
    effects = []
    kept = [c for c in cuts if c.get("keep")]
    if kept:
        effects.append({"time": kept[0]["source_start"], "type": "zoom_in", "reason": "opening_hook"})
    for cut in kept[1:6]:
        effects.append({"time": cut["source_start"], "type": "flash_transition", "reason": "cut_point"})
    if style in {"dynamic", "dance", "product"}:
        for cut in kept[:4]:
            effects.append({"time": cut["source_start"] + 0.3, "type": "quick_zoom", "reason": "rhythm_emphasis"})
    return effects

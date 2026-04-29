"""Cover candidate scoring."""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path

WEIGHTS = {
    "content_consistency": 0.30,
    "subject_clarity": 0.20,
    "title_readability": 0.18,
    "visual_impact": 0.15,
    "composition": 0.10,
    "platform_fit": 0.07,
}


@dataclass(slots=True)
class CoverCandidateScore:
    path: str
    score: float
    dimensions: tuple[int, int] | None
    details: dict
    warnings: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def _image_dimensions(path: str) -> tuple[int, int] | None:
    try:
        from PIL import Image
        with Image.open(path) as img:
            return img.size
    except Exception:
        return None


def score_cover_candidate(path: str, consistency_score: float = 1.0, platform: str = "douyin") -> CoverCandidateScore:
    warnings: list[str] = []
    dims = _image_dimensions(path)
    platform_fit = 0.6
    composition = 0.7
    subject_clarity = 0.7
    title_readability = 0.7
    visual_impact = 0.65

    if not Path(path).exists():
        warnings.append("Candidate image does not exist.")
        return CoverCandidateScore(path=path, score=0.0, dimensions=None, details={}, warnings=warnings)

    if dims:
        w, h = dims
        ratio = w / max(1, h)
        target = 9 / 16
        platform_fit = max(0.0, 1.0 - abs(ratio - target) * 2.0)
        if w < 720 or h < 1280:
            warnings.append("Cover resolution is lower than recommended for vertical platforms.")
            platform_fit *= 0.85
    else:
        warnings.append("Could not inspect cover dimensions.")

    details = {
        "content_consistency": consistency_score,
        "subject_clarity": subject_clarity,
        "title_readability": title_readability,
        "visual_impact": visual_impact,
        "composition": composition,
        "platform_fit": platform_fit,
    }
    total = sum(details[k] * WEIGHTS[k] for k in WEIGHTS)
    if consistency_score < 0.65:
        warnings.append("Content consistency below threshold; should not be final cover.")
        total = min(total, 0.64)
    return CoverCandidateScore(path=path, score=round(total, 3), dimensions=dims, details=details, warnings=warnings)


def score_cover_candidates(paths: list[str], consistency_score: float, output_json: str | None = None) -> dict:
    scores = [score_cover_candidate(p, consistency_score=consistency_score).to_dict() for p in paths]
    result = {"candidates": scores, "best": max(scores, key=lambda x: x["score"], default=None)}
    if output_json:
        Path(output_json).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result

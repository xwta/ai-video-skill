"""Rule-based cover-to-video consistency checks."""
from __future__ import annotations

from dataclasses import dataclass, asdict

EXAGGERATION_TERMS = ["暴富", "稳赚", "治愈", "根治", "100%", "永久", "稳赚不赔", " guaranteed "]
UNSUPPORTED_SCENE_TERMS = ["豪车", "别墅", "医院", "明星", "官方认证"]


@dataclass(slots=True)
class CoverConsistencyReport:
    score: float
    status: str
    issues: list[str]
    suggested_fix: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def check_cover_consistency(
    *,
    transcript_summary: str,
    title_text: str,
    content_type: str,
    product_info: str | None = None,
    scene_info: str | None = None,
    prompt_metadata: dict | None = None,
    min_score: float = 0.65,
) -> CoverConsistencyReport:
    issues: list[str] = []
    fixes: list[str] = []
    text_blob = " ".join([transcript_summary or "", title_text or "", product_info or "", scene_info or ""]).lower()

    for term in EXAGGERATION_TERMS:
        if term.lower() in text_blob:
            issues.append(f"Potential exaggerated claim: {term}")
            fixes.append("Remove exaggerated promise from title or prompt.")

    prompt_text = str(prompt_metadata or {}).lower()
    for term in UNSUPPORTED_SCENE_TERMS:
        if term.lower() in prompt_text and term.lower() not in text_blob:
            issues.append(f"Prompt may introduce unsupported scene/object: {term}")
            fixes.append("Constrain prompt to the reference frame and real video scene.")

    if content_type in {"product_demo", "product_selling"} and not product_info:
        issues.append("Product video has no product_info; AI generation should rely on reference frame.")
        fixes.append("Use ai_enhanced with a real product frame or fallback to frame_only.")

    if not transcript_summary and content_type not in {"dance", "vlog"}:
        issues.append("Missing transcript summary reduces cover consistency confidence.")
        fixes.append("Use frame_only or ai_enhanced with a strong reference frame.")

    score = max(0.0, 1.0 - 0.14 * len(issues))
    status = "PASS" if score >= min_score and not issues else ("WARNING" if score >= min_score else "FAIL")
    return CoverConsistencyReport(score=round(score, 3), status=status, issues=issues, suggested_fix=fixes)

"""Build content-consistent prompts for AI cover generation."""
from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass(slots=True)
class CoverPrompt:
    mode: str
    prompt: str
    negative_prompt: str
    title_text: str
    reference_images: list[str]
    content_constraints: list[str]
    metadata: dict


def build_cover_prompt(
    *,
    content_type: str,
    platform: str,
    style: str,
    transcript_summary: str,
    highlight_summary: str,
    frame_understanding: dict | None,
    subject_description: str,
    product_info: str | None,
    scene_info: str,
    title_text: str,
    cover_style: str,
    mode: str = "ai_enhanced",
    reference_images: list[str] | None = None,
) -> dict:
    constraints = [
        "The cover must match the real video content.",
        "Keep the referenced person, product, and scene consistent.",
        "Do not invent brands, products, people, results, prices, medical/financial claims, or locations.",
        "Create a vertical 9:16 short-video cover with a clear subject and clean title area.",
        "Make it attractive without misleading viewers.",
    ]
    if mode == "ai_enhanced" and not reference_images:
        constraints.append("ai_enhanced mode requires a reference frame; fallback should be used if missing.")

    product_line = f"Product info: {product_info}" if product_info else "Product info: none detected"
    prompt = f"""
You are a professional short-video cover designer.
Create a {platform} vertical 9:16 cover in the style: {cover_style}.

Video type: {content_type}
Video style: {style}
Video summary: {transcript_summary or 'No transcript summary available.'}
Highlight: {highlight_summary or 'No highlight summary available.'}
Subject: {subject_description or 'Unknown subject; keep close to the reference frame.'}
Scene: {scene_info or 'Unknown scene; keep close to the reference frame.'}
{product_line}
Title text: {title_text}

Hard rules:
- The cover must accurately represent the video.
- Preserve the person/product/scene from the reference frame when a reference is provided.
- Do not add unrelated people, products, brands, claims, or scenes.
- Keep the subject clear and leave room for readable title text.
- Use strong but honest visual appeal for mobile platforms.
""".strip()
    neg = "misleading product, unrelated person, fake brand, exaggerated result, cluttered text, unreadable title, wrong scene"
    cp = CoverPrompt(
        mode=mode,
        prompt=prompt,
        negative_prompt=neg,
        title_text=title_text,
        reference_images=reference_images or [],
        content_constraints=constraints,
        metadata={
            "content_type": content_type,
            "platform": platform,
            "style": style,
            "cover_style": cover_style,
            "frame_understanding": frame_understanding or {},
        },
    )
    return asdict(cp)

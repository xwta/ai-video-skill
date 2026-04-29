"""Generate content-consistent cover packages for single and batch videos."""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from auto_video_skill.cover_ab import generate_cover_variants
from auto_video_skill.cover_consistency import check_cover_consistency
from auto_video_skill.cover_prompt_builder import build_cover_prompt
from auto_video_skill.cover_score import score_cover_candidates
from auto_video_skill.cover_text import draw_cover_title
from auto_video_skill.image_backend import ImageGenerationRequest, ImageGenerationBackend, select_image_backend
from auto_video_skill.title_viral import generate_title_candidates


def _first_existing_frame(frame_reports: list[dict], output_dir: Path) -> str | None:
    for item in frame_reports or []:
        p = item.get("frame_path") or item.get("path")
        if p and Path(p).exists():
            return str(p)
    # Search common frame folders as a final fallback.
    for pattern in ("frames/*.jpg", "keyframes/*.jpg", "*.jpg", "*.png"):
        hits = list(output_dir.glob(pattern))
        if hits:
            return str(hits[0])
    return None


def _summary_from_transcript(transcript: list[dict] | str) -> str:
    if isinstance(transcript, str):
        return transcript[:300]
    text = "".join(str(x.get("text", "")) for x in transcript[:20])
    return text[:300]


def generate_cover_package(
    *,
    video_path: str,
    output_dir: str,
    transcript: list[dict] | str | None = None,
    highlights: list[dict] | None = None,
    frame_reports: list[dict] | None = None,
    platform: str = "douyin",
    content_type: str = "talking_head",
    cover_config: dict | None = None,
    image_backend: ImageGenerationBackend | None = None,
) -> dict[str, Any]:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg = cover_config or {}
    mode = cfg.get("mode", "ai_enhanced")
    variants = int(cfg.get("variants", 3))
    cover_style = cfg.get("style", "bold_result")
    warnings: list[str] = []

    transcript_summary = _summary_from_transcript(transcript or [])
    highlight_summary = str((highlights or [{}])[0].get("summary", "")) if highlights else ""
    titles = generate_title_candidates(transcript_summary, platform=platform, style=cover_style, highlights=highlights or [], max_titles=max(3, variants))
    title = titles[0] if titles else "精彩内容"
    reference = _first_existing_frame(frame_reports or [], out_dir)

    prompt = build_cover_prompt(
        content_type=content_type,
        platform=platform,
        style=cover_style,
        transcript_summary=transcript_summary,
        highlight_summary=highlight_summary,
        frame_understanding=(frame_reports or [{}])[0] if frame_reports else {},
        subject_description=cfg.get("subject_description", "Use the main subject from the reference frame."),
        product_info=cfg.get("product_info"),
        scene_info=cfg.get("scene_info", "Use the real video scene."),
        title_text=title,
        cover_style=cover_style,
        mode=mode,
        reference_images=[reference] if reference else [],
    )
    (out_dir / "cover_prompt.json").write_text(json.dumps(prompt, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "title_candidates.json").write_text(json.dumps({"titles": titles}, ensure_ascii=False, indent=2), encoding="utf-8")

    consistency = check_cover_consistency(
        transcript_summary=transcript_summary,
        title_text=title,
        content_type=content_type,
        product_info=cfg.get("product_info"),
        scene_info=cfg.get("scene_info"),
        prompt_metadata=prompt,
        min_score=float(cfg.get("min_consistency_score", 0.65)),
    )
    (out_dir / "cover_consistency_report.json").write_text(json.dumps(consistency.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")

    backend = image_backend or select_image_backend(cfg.get("backend"), cfg.get("model"))
    candidate_paths: list[str] = []
    use_ai = mode in {"ai_enhanced", "ai_generated"} and consistency.score >= float(cfg.get("min_consistency_score", 0.65))
    if mode == "ai_enhanced" and not reference:
        use_ai = False
        warnings.append("ai_enhanced requested but no reference frame was available; using frame_only fallback.")

    if use_ai and backend.is_available():
        request = ImageGenerationRequest(
            prompt=prompt["prompt"],
            output_path=str(out_dir / "cover_ai.jpg"),
            reference_images=prompt.get("reference_images", []),
            mode="enhance" if mode == "ai_enhanced" else "generate",
            size=cfg.get("output_size", "1024x1792"),
            n=variants,
            metadata=prompt.get("metadata", {}),
        )
        result = backend.generate(request)
        warnings.extend(result.warnings)
        if result.success:
            candidate_paths.extend(result.output_paths)
        else:
            warnings.append(result.error or "AI cover backend failed.")
    elif mode != "frame_only":
        warnings.append("Image backend unavailable or consistency failed; using frame_only fallback.")

    if not candidate_paths:
        if not reference:
            # Last-resort placeholder cover.
            try:
                from PIL import Image
                placeholder = out_dir / "cover_base.jpg"
                Image.new("RGB", (1080, 1920), (20, 20, 20)).save(placeholder)
                reference = str(placeholder)
                warnings.append("No frame found; generated placeholder cover base.")
            except Exception as exc:
                return {"success": False, "warnings": warnings + [str(exc)], "cover": None}
        base = out_dir / "cover_base.jpg"
        if reference and Path(reference).exists() and Path(reference) != base:
            shutil.copyfile(reference, base)
        candidate_paths = generate_cover_variants(str(base), str(out_dir), titles=titles, styles=["center", "top", "bottom"], variants=variants)

    if cfg.get("draw_text_locally", True):
        redrawn: list[str] = []
        for idx, p in enumerate(candidate_paths[:variants]):
            target = out_dir / f"cover_variant_{idx + 1}.jpg"
            res = draw_cover_title(p, str(target), titles[idx % len(titles)] if titles else title)
            warnings.extend(res.get("warnings", []))
            if res.get("success"):
                redrawn.append(str(target))
        if redrawn:
            candidate_paths = redrawn

    scores = score_cover_candidates(candidate_paths, consistency_score=consistency.score, output_json=str(out_dir / "cover_score.json"))
    best = scores.get("best") or {}
    best_path = best.get("path") or (candidate_paths[0] if candidate_paths else None)
    final_cover = out_dir / "cover.jpg"
    if best_path and Path(best_path).exists():
        shutil.copyfile(best_path, final_cover)

    return {
        "success": final_cover.exists(),
        "cover": str(final_cover) if final_cover.exists() else None,
        "cover_variants": candidate_paths,
        "cover_score": best.get("score"),
        "cover_mode": mode,
        "cover_backend": getattr(backend, "name", "unknown"),
        "warnings": warnings,
    }

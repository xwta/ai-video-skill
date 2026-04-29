#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from auto_video_skill.audio_analyze import detect_silence, extract_audio
from auto_video_skill.auto_optimize import build_optimize_plans, score_decision
from auto_video_skill.edit_decision import generate_edit_decision
from auto_video_skill.effects import plan_effects
from auto_video_skill.frame_extract import extract_frames
from auto_video_skill.music_select import select_music
from auto_video_skill.pip import plan_pip
from auto_video_skill.probe import probe_video
from auto_video_skill.render import render_video
from auto_video_skill.scene_detect import detect_scenes
from auto_video_skill.subtitle_style import write_ass, write_srt
from auto_video_skill.transcribe import transcribe_audio
from auto_video_skill.utils import write_json
from auto_video_skill.vision_analyze import analyze_keyframes


def _safe_float(value: object, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _choose_best_candidate(candidates: list[dict], desired_duration: float | None) -> dict:
    desired = _safe_float(desired_duration, 30.0)

    def key(item: dict) -> tuple[float, float]:
        score = _safe_float(item.get("score", 0.0))
        keep_duration = _safe_float(item.get("metrics", {}).get("keep_duration", 0.0))
        duration_err = abs(keep_duration - desired)
        # Higher score first, then closer duration.
        return (score, -duration_err)

    return max(candidates, key=key)


def _run_core_pipeline(
    *,
    input_video: Path,
    output_dir: Path,
    platform: str,
    style: str,
    target_duration: float,
    language: str,
    model_size: str,
    skip_transcribe: bool,
    auto_optimize: bool,
    optimize_max_candidates: int,
) -> dict[str, Any]:
    warnings: list[str] = []
    output_dir.mkdir(parents=True, exist_ok=True)

    metadata = probe_video(input_video)
    source_duration = _safe_float(metadata.get("duration", 0.0))
    audio_path = output_dir / "audio.wav"
    if metadata.get("has_audio"):
        extract_audio(input_video, audio_path)
        silence = detect_silence(audio_path)
    else:
        silence = []
        warnings.append("Input video has no audio stream.")

    scenes = detect_scenes(input_video, duration=source_duration)
    frames = extract_frames(input_video, output_dir / "frames", every_seconds=2.0)
    visual = analyze_keyframes(frames)
    warnings.extend(visual.get("warnings", []))

    transcript = {"segments": []}
    if metadata.get("has_audio") and not skip_transcribe:
        try:
            transcript = transcribe_audio(audio_path, language=language, model_size=model_size)
        except Exception as exc:
            warnings.append(str(exc))

    plans = []
    if auto_optimize:
        plans = build_optimize_plans(style=style, target_duration=target_duration, max_candidates=optimize_max_candidates)
    if not plans:
        plans = [type("Plan", (), {"style": style, "target_duration": target_duration, "tag": f"{style}-{target_duration:g}s"})()]

    candidates: list[dict[str, Any]] = []
    for plan in plans:
        decision = generate_edit_decision(
            duration=source_duration,
            transcript_segments=transcript.get("segments", []),
            silence_segments=silence,
            platform=platform,
            style=plan.style,
            target_duration=plan.target_duration,
            scenes=scenes,
            visual_report=visual,
        )
        decision["effects"] = plan_effects(decision["cuts"], style=plan.style)
        decision["pip"] = plan_pip(plan.style, source_duration)
        scored = score_decision(
            decision,
            source_duration=source_duration,
            target_duration=plan.target_duration,
            visual_report=visual,
        )
        candidates.append(
            {
                "plan": {"tag": plan.tag, "style": plan.style, "target_duration": plan.target_duration},
                "score": scored.get("score", 0.0),
                "metrics": scored.get("metrics", {}),
                "decision": decision,
            }
        )

    best = _choose_best_candidate(candidates, target_duration)
    decision = best["decision"]
    decision.setdefault("project", {})
    decision["project"]["optimize"] = {
        "enabled": bool(auto_optimize),
        "selected_plan": best["plan"],
        "selected_score": best.get("score"),
        "candidates": len(candidates),
    }

    srt_path = write_srt(transcript.get("segments", []), output_dir / "subtitles.srt")
    ass_path = write_ass(transcript.get("segments", []), output_dir / "subtitles.ass")
    music = select_music(ROOT / "assets" / "music", platform=platform, style=best["plan"]["style"])
    warnings.extend(music.get("warnings", []))
    decision["music"].update(music)

    analysis = {
        "metadata": metadata,
        "silence_segments": silence,
        "scenes": scenes,
        "frames": frames,
        "transcript": transcript,
        "visual_report": visual,
        "optimize_report": {
            "enabled": bool(auto_optimize),
            "selected_plan": best["plan"],
            "selected_score": best.get("score"),
            "candidates": [
                {"plan": c["plan"], "score": c.get("score"), "metrics": c.get("metrics")}
                for c in candidates
            ],
        },
        "warnings": warnings,
    }
    write_json(output_dir / "analysis.json", analysis)
    write_json(output_dir / "edit_decision.json", decision)
    write_json(output_dir / "optimize_report.json", analysis["optimize_report"])

    render_result = render_video(
        input_video=input_video,
        output_video=output_dir / "final.mp4",
        edit_decision=decision,
        subtitles_ass=ass_path if Path(ass_path).exists() else None,
        music_file=music.get("file"),
        music_volume=float(music.get("volume", 0.18)),
    )
    warnings.extend(render_result.get("warnings", []))

    report = [
        "# Render Report",
        "",
        f"Final video: `{render_result['output']}`",
        f"Clips used: {render_result['clips']}",
        "",
        "## Auto Optimize",
        "",
        f"- enabled: {bool(auto_optimize)}",
        f"- selected plan: {best['plan']}",
        f"- selected score: {best.get('score')}",
        f"- candidate count: {len(candidates)}",
    ]
    if warnings:
        report += ["", "## Warnings"] + [f"- {w}" for w in warnings]
    (output_dir / "render_report.md").write_text("\n".join(report), encoding="utf-8")

    return {
        "status": "success",
        "final_video": str(render_result["output"]),
        "final_publish": str(render_result["output"]),
        "quality_score": float(best.get("score", 0.0)),
        "warnings": warnings,
        "errors": [],
        "caption": "",
        "cover": None,
        "best_plan": best["plan"],
        "optimize_candidates": len(candidates),
    }


def run_auto_edit(input_path: str, output_dir: str, config: dict[str, Any] | None = None) -> dict[str, Any]:
    cfg = config or {}
    try:
        input_video = Path(input_path)
        out_dir = Path(output_dir)
        return _run_core_pipeline(
            input_video=input_video,
            output_dir=out_dir,
            platform=str(cfg.get("platform", "douyin")),
            style=str(cfg.get("style", cfg.get("template", "dynamic"))),
            target_duration=float(cfg.get("target_duration", 30)),
            language=str(cfg.get("language", "auto")),
            model_size=str(cfg.get("model_size", "base")),
            skip_transcribe=bool(cfg.get("skip_transcribe", False)),
            auto_optimize=bool(cfg.get("auto_optimize", True)),
            optimize_max_candidates=int(cfg.get("optimize_max_candidates", 8)),
        )
    except Exception as exc:
        return {
            "status": "failed",
            "final_video": None,
            "final_publish": None,
            "quality_score": 0.0,
            "warnings": [],
            "errors": [str(exc), traceback.format_exc()],
            "caption": "",
            "cover": None,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description="Automatically edit a video for short-form platforms.")
    parser.add_argument("--input", required=True, help="Input video path")
    parser.add_argument("--output", default="outputs", help="Output directory")
    parser.add_argument("--platform", default="douyin")
    parser.add_argument("--style", default="dynamic")
    parser.add_argument("--target-duration", type=float, default=30)
    parser.add_argument("--language", default="auto")
    parser.add_argument("--model-size", default="base", help="Whisper model size, e.g. tiny/base/small/medium/large-v3")
    parser.add_argument("--skip-transcribe", action="store_true")
    parser.add_argument("--auto-optimize", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--optimize-max-candidates", type=int, default=8)
    args = parser.parse_args()

    result = run_auto_edit(
        input_path=args.input,
        output_dir=args.output,
        config={
            "platform": args.platform,
            "style": args.style,
            "target_duration": args.target_duration,
            "language": args.language,
            "model_size": args.model_size,
            "skip_transcribe": args.skip_transcribe,
            "auto_optimize": args.auto_optimize,
            "optimize_max_candidates": args.optimize_max_candidates,
        },
    )

    if result.get("status") != "success":
        sys.stderr.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
        return 1

    print(result["final_video"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

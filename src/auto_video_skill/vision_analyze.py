from __future__ import annotations

from statistics import mean


def _ranges_from_timestamps(timestamps: list[float], span: float = 1.0) -> list[dict]:
    if not timestamps:
        return []
    ts = sorted(float(x) for x in timestamps)
    ranges: list[dict] = []
    start = ts[0]
    prev = ts[0]
    for t in ts[1:]:
        if t - prev <= span * 1.6:
            prev = t
            continue
        ranges.append({"start": round(start, 3), "end": round(prev + span, 3), "duration": round(prev + span - start, 3)})
        start = t
        prev = t
    ranges.append({"start": round(start, 3), "end": round(prev + span, 3), "duration": round(prev + span - start, 3)})
    return ranges


def analyze_keyframes(frames: list[dict]) -> dict:
    warnings: list[str] = []
    if not frames:
        return {"frames_analyzed": 0, "summary": "No extracted frames.", "warnings": ["No keyframes available for visual analysis."]}

    try:
        import cv2  # type: ignore
        import numpy as np  # type: ignore
    except Exception as exc:
        return {
            "frames_analyzed": len(frames),
            "summary": "Visual analysis dependencies are unavailable.",
            "warnings": [f"Visual analysis fallback: {exc}"],
        }

    blur_scores: list[float] = []
    brightness_scores: list[float] = []
    motion_scores: list[float] = []
    blurry_ts: list[float] = []
    dark_ts: list[float] = []
    prev_gray = None

    for item in frames:
        path = str(item.get("path", ""))
        ts = float(item.get("timestamp", 0.0))
        img = cv2.imread(path)
        if img is None:
            continue
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blur = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        brightness = float(np.mean(gray))

        motion = 0.0
        if prev_gray is not None and prev_gray.shape == gray.shape:
            diff = cv2.absdiff(gray, prev_gray)
            motion = float(np.mean(diff))
        prev_gray = gray

        blur_scores.append(blur)
        brightness_scores.append(brightness)
        motion_scores.append(motion)

        if blur < 45.0:
            blurry_ts.append(ts)
        if brightness < 40.0:
            dark_ts.append(ts)

    if not blur_scores:
        return {"frames_analyzed": len(frames), "summary": "Frame decode failed for all samples.", "warnings": ["No readable frames for visual analysis."]}

    motion_threshold = mean(motion_scores) + (0.55 * (max(motion_scores) - mean(motion_scores)) if motion_scores else 0.0)
    high_motion_ts = [float(frames[idx].get("timestamp", 0.0)) for idx, m in enumerate(motion_scores) if m >= motion_threshold]

    blur_mean = mean(blur_scores)
    brightness_mean = mean(brightness_scores)
    motion_mean = mean(motion_scores) if motion_scores else 0.0

    low_quality_ranges = _ranges_from_timestamps(sorted(set(blurry_ts + dark_ts)))
    high_motion_ranges = _ranges_from_timestamps(high_motion_ts)

    summary = (
        f"Analyzed {len(blur_scores)} keyframes. "
        f"Avg blur={blur_mean:.1f}, avg brightness={brightness_mean:.1f}, avg motion={motion_mean:.1f}. "
        f"Low-quality ranges={len(low_quality_ranges)}, high-motion ranges={len(high_motion_ranges)}."
    )

    if low_quality_ranges:
        warnings.append(f"Detected {len(low_quality_ranges)} low-quality visual ranges (dark/blur).")

    return {
        "frames_analyzed": len(blur_scores),
        "summary": summary,
        "warnings": warnings,
        "metrics": {
            "blur_mean": round(blur_mean, 3),
            "brightness_mean": round(brightness_mean, 3),
            "motion_mean": round(motion_mean, 3),
        },
        "low_quality_ranges": low_quality_ranges,
        "high_motion_ranges": high_motion_ranges,
    }

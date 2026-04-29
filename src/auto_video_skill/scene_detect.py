from __future__ import annotations

from pathlib import Path


def detect_scenes(input_video: str | Path, duration: float | None = None, fallback_interval: float = 5.0) -> list[dict[str, float]]:
    try:
        from scenedetect import SceneManager, VideoManager
        from scenedetect.detectors import ContentDetector

        video_manager = VideoManager([str(input_video)])
        scene_manager = SceneManager()
        scene_manager.add_detector(ContentDetector())
        video_manager.start()
        scene_manager.detect_scenes(frame_source=video_manager)
        scene_list = scene_manager.get_scene_list()
        video_manager.release()
        return [
            {"start": s.get_seconds(), "end": e.get_seconds(), "duration": e.get_seconds() - s.get_seconds()}
            for s, e in scene_list
        ]
    except Exception:
        if not duration:
            return []
        scenes = []
        t = 0.0
        while t < duration:
            end = min(duration, t + fallback_interval)
            scenes.append({"start": t, "end": end, "duration": end - t})
            t = end
        return scenes

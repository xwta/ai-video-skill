from pathlib import Path
from auto_video_skill.cover_generator import generate_cover_package


def test_cover_generator_fallback_placeholder(tmp_path):
    result = generate_cover_package(
        video_path="missing.mp4",
        output_dir=str(tmp_path),
        transcript="测试视频内容",
        frame_reports=[],
        cover_config={"mode": "frame_only", "variants": 1},
    )
    assert "success" in result

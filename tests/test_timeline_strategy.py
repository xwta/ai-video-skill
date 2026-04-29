from auto_video_skill.cut_strategy import build_timeline


def test_failed_take_is_cut_but_hook_is_kept():
    timeline = build_timeline(
        source="input.mp4",
        duration=10,
        transcript_segments=[
            {"start": 0.2, "end": 1.0, "text": "今天开始"},
            {"start": 3.0, "end": 4.0, "text": "说错了重来"},
        ],
        silence_segments=[{"start": 5.0, "end": 6.0}],
    )
    data = timeline.to_dict()
    cuts = [s for s in data["segments"] if s["action"] == "cut"]
    assert any("failed take" in s["reason"] for s in cuts)

from auto_video_skill.cover_score import score_cover_candidate


def test_missing_cover_scores_zero():
    result = score_cover_candidate("/tmp/not-exist-cover.jpg")
    assert result.score == 0.0

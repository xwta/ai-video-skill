from auto_video_skill.cover_consistency import check_cover_consistency


def test_cover_consistency_flags_missing_product_info():
    report = check_cover_consistency(
        transcript_summary="产品展示",
        title_text="一键自动剪辑",
        content_type="product_demo",
        product_info=None,
        scene_info="桌面",
    )
    assert report.score < 1.0
    assert report.status in {"PASS", "WARNING", "FAIL"}

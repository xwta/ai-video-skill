from auto_video_skill.cover_prompt_builder import build_cover_prompt


def test_cover_prompt_mentions_consistency():
    result = build_cover_prompt(
        content_type="product_demo",
        platform="douyin",
        style="product_selling",
        transcript_summary="展示自动剪辑工具",
        highlight_summary="成片效果展示",
        frame_understanding={},
        subject_description="电脑界面和讲解者",
        product_info="AI 视频剪辑工具",
        scene_info="桌面工作区",
        title_text="一键自动剪辑",
        cover_style="bold_result",
        reference_images=["frame.jpg"],
    )
    assert "must accurately represent" in result["prompt"]
    assert result["reference_images"] == ["frame.jpg"]

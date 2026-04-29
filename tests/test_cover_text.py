from auto_video_skill.cover_text import wrap_chinese_title


def test_wrap_title():
    lines = wrap_chinese_title("一键自动剪辑生成成片", max_chars=6)
    assert len(lines) <= 2

from auto_video_skill.platform_presets import get_platform_preset
def test_preset():
    assert get_platform_preset('douyin').resolution == (1080,1920)

from auto_video_skill.ab_variants import generate_title_variants
def test_titles():
    assert generate_title_variants(max_titles=3)

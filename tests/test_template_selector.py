from auto_video_skill.template_selector import select_template_for_content
def test_select_template():
    assert select_template_for_content('dance') == 'dance_beat'

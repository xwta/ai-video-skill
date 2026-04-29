from auto_video_skill.image_backend import select_image_backend


def test_select_backend_falls_back():
    backend = select_image_backend("missing")
    assert backend.is_available()

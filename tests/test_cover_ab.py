from pathlib import Path
from auto_video_skill.cover_ab import generate_cover_variants


def test_cover_ab_no_crash_without_real_image(tmp_path):
    try:
        from PIL import Image
    except Exception:
        return
    src = tmp_path / "base.jpg"
    Image.new("RGB", (1080, 1920), (0, 0, 0)).save(src)
    paths = generate_cover_variants(str(src), str(tmp_path), ["测试标题"], variants=1)
    assert paths and Path(paths[0]).exists()

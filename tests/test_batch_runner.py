from auto_video_skill.batch_runner import discover_video_files
from pathlib import Path
def test_discover_video_files(tmp_path: Path):
    (tmp_path/'a.mp4').write_text('x'); (tmp_path/'b.txt').write_text('x')
    assert len(discover_video_files(tmp_path)) == 1

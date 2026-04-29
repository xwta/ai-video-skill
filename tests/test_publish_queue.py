from auto_video_skill.publish_queue import generate_publish_queue
from pathlib import Path
import json
def test_publish_queue(tmp_path: Path):
    (tmp_path/'job_report.json').write_text(json.dumps([{'job_id':'a','quality_score':91,'platform':'douyin'}]))
    assert generate_publish_queue(tmp_path)[0]['status'] == 'ready_to_publish'

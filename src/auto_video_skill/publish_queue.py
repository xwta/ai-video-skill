from __future__ import annotations
from pathlib import Path
import json
def generate_publish_queue(output_root: str|Path, publish_threshold: int=90, review_threshold: int=75)->list[dict]:
    root=Path(output_root); jobs=json.loads((root/"job_report.json").read_text(encoding="utf-8")) if (root/"job_report.json").exists() else []; queue=[]
    for j in jobs:
        score=j.get("quality_score") or 0; status="ready_to_publish" if score>=publish_threshold and not j.get("error") else ("need_review" if score>=review_threshold else "not_publishable")
        queue.append({"job_id":j.get("job_id"),"platform":j.get("platform"),"video":j.get("final_video"),"cover":j.get("cover"),"caption":j.get("caption"),"quality_score":score,"status":status,"suggested_publish_time":"20:00-22:00","warnings":j.get("warnings") or []})
    (root/"publish_queue.json").write_text(json.dumps(queue, ensure_ascii=False, indent=2), encoding="utf-8"); return queue

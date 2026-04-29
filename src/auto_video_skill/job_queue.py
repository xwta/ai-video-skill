from __future__ import annotations
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
from typing import Any, List
import json
class JobStatus(str, Enum):
    PENDING="pending"; RUNNING="running"; SUCCESS="success"; WARNING="warning"; FAILED="failed"; SKIPPED="skipped"; READY_TO_PUBLISH="ready_to_publish"; NEED_REVIEW="need_review"
@dataclass
class QueueJob:
    job_id: str; input_path: str; output_dir: str; platform: str="douyin"; template: str="auto"; style: str="auto"; target_duration: int=30; status: str=JobStatus.PENDING.value; error: str|None=None; warnings: list[str]|None=None; result: dict[str,Any]|None=None
def load_queue(path: str|Path) -> List[QueueJob]:
    p=Path(path)
    if not p.exists(): return []
    return [QueueJob(**item) for item in json.loads(p.read_text(encoding="utf-8"))]
def save_queue(path: str|Path, jobs: List[QueueJob]) -> None:
    p=Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps([asdict(j) for j in jobs], ensure_ascii=False, indent=2), encoding="utf-8")
def update_job_status(path: str|Path, job_id: str, status: str, **kwargs: Any) -> None:
    jobs=load_queue(path)
    for job in jobs:
        if job.job_id==job_id:
            job.status=status
            for k,v in kwargs.items(): setattr(job,k,v)
            break
    save_queue(path,jobs)

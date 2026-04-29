from __future__ import annotations
from dataclasses import dataclass, asdict, field
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable, Any
import csv, json, traceback
from .job_queue import JobStatus, QueueJob, save_queue
VIDEO_EXTENSIONS={".mp4",".mov",".mkv",".avi",".webm",".m4v"}
@dataclass
class BatchJob:
    job_id: str; input_path: str; output_dir: str; platform: str="douyin"; template: str="auto"; style: str="auto"; target_duration: int=30; status: str=JobStatus.PENDING.value; error: str|None=None; final_video: str|None=None; cover: str|None=None; caption: str|None=None; quality_score: float|None=None; warnings: list[str]=field(default_factory=list)
def discover_video_files(input_dir: str|Path) -> list[Path]:
    root=Path(input_dir)
    if not root.exists(): raise FileNotFoundError(f"Input directory not found: {root}")
    return sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS)
def _default_auto_edit(input_path: str, output_dir: str, config: dict[str,Any]) -> dict[str,Any]:
    try:
        from scripts.auto_edit import run_auto_edit  # type: ignore
        return run_auto_edit(input_path=input_path, output_dir=output_dir, config=config)
    except Exception as exc:
        return {"status":"failed","errors":[str(exc)],"warnings":[],"quality_score":0}
def _run_one(job: BatchJob, auto_edit_fn: Callable[[str,str,dict[str,Any]],dict[str,Any]]) -> BatchJob:
    out=Path(job.output_dir); out.mkdir(parents=True, exist_ok=True); job.status=JobStatus.RUNNING.value
    try:
        result=auto_edit_fn(job.input_path, str(out), {"platform":job.platform,"template":job.template,"style":job.style,"target_duration":job.target_duration,"publish_ready":True})
        job.final_video=result.get("final_video") or result.get("final_publish"); job.cover=result.get("cover"); job.caption=result.get("caption"); job.quality_score=result.get("quality_score",0); job.warnings=result.get("warnings",[]) or []
        errors=result.get("errors",[]) or []
        if errors: job.status=JobStatus.FAILED.value; job.error="; ".join(map(str,errors))
        elif (job.quality_score or 0)>=90: job.status=JobStatus.READY_TO_PUBLISH.value
        elif (job.quality_score or 0)>=75: job.status=JobStatus.NEED_REVIEW.value
        elif job.final_video: job.status=JobStatus.WARNING.value
        else: job.status=JobStatus.FAILED.value; job.error="No final video generated"
    except Exception as exc:
        job.status=JobStatus.FAILED.value; job.error=f"{exc}\n{traceback.format_exc()}"
    (out/"job_result.json").write_text(json.dumps(asdict(job), ensure_ascii=False, indent=2), encoding="utf-8")
    return job
def write_job_reports(output_root: str|Path, jobs: list[BatchJob]) -> None:
    root=Path(output_root); root.mkdir(parents=True, exist_ok=True); data=[asdict(j) for j in jobs]
    (root/"job_report.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    if data:
        with (root/"job_report.csv").open("w", encoding="utf-8", newline="") as f:
            writer=csv.DictWriter(f, fieldnames=list(data[0].keys())); writer.writeheader(); writer.writerows(data)
    save_queue(root/"job_queue.json", [QueueJob(job_id=j.job_id,input_path=j.input_path,output_dir=j.output_dir,platform=j.platform,template=j.template,style=j.style,target_duration=j.target_duration,status=j.status,error=j.error,warnings=j.warnings) for j in jobs])
def run_batch(input_dir: str|Path, output_root: str|Path, platform: str="douyin", template: str="auto", target_duration: int=30, max_workers: int=1, skip_existing: bool=True, auto_edit_fn: Callable[[str,str,dict[str,Any]],dict[str,Any]]|None=None) -> dict[str,Any]:
    output_root=Path(output_root); output_root.mkdir(parents=True, exist_ok=True); auto_edit_fn=auto_edit_fn or _default_auto_edit
    jobs=[]
    for i,video in enumerate(discover_video_files(input_dir), start=1):
        job_id=video.stem.replace(" ","_") or f"video_{i:03d}"; out=output_root/job_id
        if skip_existing and (out/"final_publish.mp4").exists(): jobs.append(BatchJob(job_id,str(video),str(out),platform,template,"auto",target_duration,status=JobStatus.SKIPPED.value,final_video=str(out/"final_publish.mp4")))
        else: jobs.append(BatchJob(job_id,str(video),str(out),platform,template,"auto",target_duration))
    pending=[j for j in jobs if j.status!=JobStatus.SKIPPED.value]
    if max_workers<=1:
        for job in pending: jobs[jobs.index(job)]=_run_one(job,auto_edit_fn)
    else:
        with ThreadPoolExecutor(max_workers=max_workers) as ex:
            futures={ex.submit(_run_one,job,auto_edit_fn):job for job in pending}
            for fut in as_completed(futures): jobs[jobs.index(futures[fut])]=fut.result()
    write_job_reports(output_root,jobs)
    summary={"total":len(jobs),"ready_to_publish":sum(j.status==JobStatus.READY_TO_PUBLISH.value for j in jobs),"need_review":sum(j.status==JobStatus.NEED_REVIEW.value for j in jobs),"failed":sum(j.status==JobStatus.FAILED.value for j in jobs),"skipped":sum(j.status==JobStatus.SKIPPED.value for j in jobs),"jobs":[asdict(j) for j in jobs]}
    (output_root/"batch_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary

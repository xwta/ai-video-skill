from __future__ import annotations
from pathlib import Path
import json
from collections import Counter
def collect_batch_quality(output_root: str|Path)->dict:
    root=Path(output_root); jobs=json.loads((root/"job_report.json").read_text(encoding="utf-8")) if (root/"job_report.json").exists() else []
    scores=[j.get("quality_score") or 0 for j in jobs]; warnings=[w for j in jobs for w in (j.get("warnings") or [])]
    return {"total_jobs":len(jobs),"success":sum(j.get("status") in {"success","ready_to_publish","need_review","warning"} for j in jobs),"failed":sum(j.get("status")=="failed" for j in jobs),"ready_to_publish":sum(j.get("status")=="ready_to_publish" for j in jobs),"need_review":sum(j.get("status")=="need_review" for j in jobs),"average_quality_score":round(sum(scores)/len(scores),2) if scores else 0,"warning_counts":dict(Counter(warnings)),"low_quality_jobs":[j for j in jobs if (j.get("quality_score") or 0)<75]}
def write_batch_quality_report(output_root: str|Path)->dict:
    root=Path(output_root); root.mkdir(parents=True, exist_ok=True); report=collect_batch_quality(root)
    (root/"batch_quality_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    md=["# Batch Quality Report","","## Summary",""]+[f"- {k}: {report.get(k)}" for k in ["total_jobs","success","failed","ready_to_publish","need_review","average_quality_score"]]
    md += ["","## Common Warnings",""] + ([f"- {k}: {v}" for k,v in (report.get("warning_counts") or {}).items()] or ["- None"])
    md += ["","## Low Quality Jobs",""] + [f"- {j.get('job_id')}: score={j.get('quality_score')} status={j.get('status')}" for j in report.get("low_quality_jobs", [])]
    (root/"batch_quality_report.md").write_text("\n".join(md), encoding="utf-8"); return report

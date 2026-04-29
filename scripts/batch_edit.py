#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'src'
if str(SRC) not in sys.path: sys.path.insert(0,str(SRC))
from auto_video_skill.batch_runner import run_batch
from auto_video_skill.batch_quality import write_batch_quality_report
from auto_video_skill.publish_queue import generate_publish_queue
from auto_video_skill.batch_packager import make_batch_zip
def main()->int:
    ap=argparse.ArgumentParser(description='Batch produce publish-ready short videos.')
    ap.add_argument('--input-dir', required=True); ap.add_argument('--output-root', required=True); ap.add_argument('--platform', default='douyin'); ap.add_argument('--template', default='auto'); ap.add_argument('--target-duration', type=int, default=30); ap.add_argument('--max-workers', type=int, default=1); ap.add_argument('--publish-ready', action='store_true'); ap.add_argument('--skip-existing', action='store_true'); ap.add_argument('--make-zip', action='store_true')
    args=ap.parse_args(); summary=run_batch(args.input_dir,args.output_root,platform=args.platform,template=args.template,target_duration=args.target_duration,max_workers=args.max_workers,skip_existing=args.skip_existing)
    write_batch_quality_report(args.output_root); generate_publish_queue(args.output_root)
    if args.make_zip: summary['zip']=make_batch_zip(args.output_root)
    print(json.dumps(summary, ensure_ascii=False, indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())

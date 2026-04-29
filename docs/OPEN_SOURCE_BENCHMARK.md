# Open-source benchmark notes for auto-video-skill

This document summarizes design ideas borrowed from mature open-source video automation projects.

## 1. auto-editor

Useful ideas to adopt:

- Treat automatic editing as a two-pass pipeline:
  1. Analyze active/inactive intervals.
  2. Apply actions such as `cut`, `keep`, `speed_up`, or `export`.
- Add a configurable `margin` around kept clips so cuts do not feel too abrupt.
- Support multiple edit signals:
  - audio loudness
  - motion
  - manual forced keep/cut ranges
  - logical combinations such as OR/AND
- Export the edit decision list to external editors.

Implementation added in this patch:

- `src/auto_video_skill/timeline.py`
- `src/auto_video_skill/cut_strategy.py`
- `src/auto_video_skill/exporters.py`

## 2. PySceneDetect

Useful ideas to adopt:

- Make scene detection pluggable.
- Support adaptive and content-based scene detection.
- Export scene lists as structured data for later editing.

Implementation added in this patch:

- `SceneSegment` timeline model
- cut scoring based on scene boundaries
- exporter-friendly timeline schema

## 3. VideoLingo / VideoCaptioner

Useful ideas to adopt:

- Do not use raw Whisper segments directly as final subtitles.
- Re-segment subtitles based on readability.
- Enforce maximum characters per line and single-line mobile subtitles when desired.
- Add terminology/correction hooks without hard-coding one LLM provider.

Implementation added in this patch:

- `src/auto_video_skill/subtitle_segmenter.py`
- `prompts/subtitle_refine.md`

## 4. LosslessCut

Useful ideas to adopt:

- Preserve a lossless rough-cut mode when no subtitles/effects/music are needed.
- Save edit decisions as a project file so users can inspect and revise cuts.
- Keep FFmpeg command logs for debugging.

Implementation added in this patch:

- `src/auto_video_skill/project_io.py`
- `RenderMode.LOSSLESS_ROUGH_CUT` enum

## 5. MoneyPrinterTurbo / OpenShorts

Useful ideas to adopt:

- Separate project generation into clear stages:
  script/planning → materials → subtitles → music → composition.
- Support platform presets: Douyin/TikTok/YouTube Shorts/Xiaohongshu.
- Make model providers configurable instead of hard-coded.

Implementation added in this patch:

- `src/auto_video_skill/profile_presets.py`
- `examples/advanced_douyin.yaml`
- `prompts/video_planner.md`

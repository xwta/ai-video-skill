# How to apply this optimization patch

Copy these files into your `auto-video-skill` repository root.

Then run:

```bash
pip install -e .
python -m pytest tests/test_timeline_strategy.py
```

Recommended next Codex task:

```text
Integrate the new modules into scripts/auto_edit.py:
1. Load examples/advanced_douyin.yaml when --preset advanced_douyin is used.
2. After transcription and silence detection, call build_timeline().
3. Save timeline.json and segments.csv using exporters.py.
4. Use subtitle_segmenter.segment_transcript_for_subtitles() before generating SRT/ASS.
5. Save an AutoVideoProject JSON using project_io.py.
6. Respect platform settings from profile_presets.py.
```

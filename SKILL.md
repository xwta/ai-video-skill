# auto-video-skill

## Purpose

This skill automatically edits videos by combining local video/audio analysis with optional AI planning. It can inspect video metadata, transcribe speech, generate subtitles, remove low-value footage, choose background music, add simple effects, plan picture-in-picture overlays, and render a short-form video.

## When to use this skill

Use this skill when the user asks to:

- Automatically edit a video.
- Create a Douyin, TikTok, YouTube Shorts, Kuaishou, Xiaohongshu, or Reels video.
- Add subtitles to a video.
- Remove silence, filler words, black screens, blurry frames, repeated scenes, or low-value clips.
- Add background music that matches the video content.
- Add rhythm-based effects, transitions, overlays, or picture-in-picture elements.
- Convert horizontal video to vertical short-form video.

## Main workflow

1. Inspect the input video with `ffprobe`.
2. Extract audio and sample frames.
3. Detect silence, black frames, blurry frames, scene changes, and motion level.
4. Transcribe speech with faster-whisper when available.
5. Generate an edit decision list based on transcript, silence, visual quality, platform, target duration, and style.
6. Generate SRT and ASS subtitles.
7. Select suitable background music from `assets/music` using metadata.
8. Plan effects and picture-in-picture overlays.
9. Render the final video with FFmpeg.
10. Return the final file path, subtitles, JSON decision files, and a render report.

## Default output settings

- Platform: Douyin / TikTok style short video.
- Aspect ratio: 9:16.
- Resolution: 1080x1920.
- Subtitle position: lower center, mobile-readable.
- Background music volume: 12% to 22% when speech exists.
- Speech always has priority over background music.
- Effects are used only when they support rhythm, emphasis, or comprehension.

## Editing principles

- Keep a strong hook in the first 1–3 seconds.
- Remove long silence, obvious preparation footage, failed takes, black frames, blurry frames, and repeated low-motion sections.
- Preserve semantic continuity.
- Prefer fast pacing for short-form platforms.
- Keep subtitles readable and avoid covering faces or products.
- Use picture-in-picture only for explanation, product details, reactions, before/after comparison, or screen demonstrations.

## Preferred commands

Full auto edit:

```bash
python scripts/auto_edit.py --input input.mp4 --output outputs --platform douyin --style dynamic --target-duration 30 --auto-optimize
```

Higher-quality transcription and optimization search:

```bash
python scripts/auto_edit.py --input input.mp4 --output outputs --platform douyin --style dynamic --target-duration 30 --model-size small --auto-optimize --optimize-max-candidates 10
```

Analysis only:

```bash
python scripts/analyze_video.py --input input.mp4 --output outputs/analysis.json
```

Subtitle only:

```bash
python scripts/transcribe.py --input input.mp4 --output outputs/subtitles.srt
```

## Outputs

- `final.mp4`
- `subtitles.srt`
- `subtitles.ass`
- `edit_decision.json`
- `analysis.json`
- `render_report.md`
- `optimize_report.json`

## Failure handling

If full AI understanding is unavailable, the skill falls back to local analysis:

1. Video metadata probing.
2. Audio extraction and silence detection.
3. Scene detection.
4. Blur, black-frame, and motion detection.
5. Rule-based edit decision generation.

Never fail silently. Always produce a clear report with warnings and next steps.

## Batch production capability

Use this skill for both single videos and folders of videos. In batch mode, discover videos, create isolated jobs, classify content, select templates, run publish-ready editing, continue after failures, and generate `job_report.csv`, `job_report.json`, `batch_quality_report.md`, and `publish_queue.json`.

Quality score rules: >=90 `ready_to_publish`, 75-89 `need_review`, below 75 requires recut or manual inspection. Missing optional dependencies must not crash the pipeline.

## GPT Image cover generation

This skill can generate platform-ready covers using a content-consistent cover system.

Cover generation principles:

- Covers must not mislead viewers.
- Covers must match the actual video content.
- AI-generated covers must not invent people, products, scenes, brands, prices, or exaggerated results.
- Product covers must not overstate functionality or outcomes.
- Medical, legal, and financial content must avoid unsupported promises.
- The recommended mode is `ai_enhanced`, which uses a real video keyframe as a reference image.
- If content consistency is too low or image generation is unavailable, the skill must fall back to `frame_only` and still output `cover.jpg`.

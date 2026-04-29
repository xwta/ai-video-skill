# GPT Image Cover System

This project now includes a content-consistent cover generation system for single-video editing and batch short-video production.

## Modes

- `frame_only`: select a real video frame and draw a local title.
- `ai_enhanced`: use a real highlight frame as a reference image and enhance it with GPT Image. This is the recommended default.
- `ai_generated`: generate a cover from the video summary when no good frame is available. Use only when content is well understood.

## Principle

Content consistency comes first:

`content match > subject clarity > title readability > visual impact > style`

If consistency is below threshold, the system falls back to a real frame cover.

## Outputs

Each successful job may produce:

- `cover.jpg`
- `cover_variant_1.jpg`
- `cover_variant_2.jpg`
- `cover_variant_3.jpg`
- `cover_prompt.json`
- `cover_score.json`
- `cover_consistency_report.json`
- `title_candidates.json`

## Backend

The image backend is optional. When `OPENAI_API_KEY` and the OpenAI Python package are available, the OpenAI GPT Image backend can generate/enhance covers. Otherwise the local fallback backend still generates `cover.jpg` from a video frame.

# auto-video-skill

AI 自动视频剪辑 Skill：读取视频，分析音频/画面/字幕，自动剪掉静音和废片，生成字幕，选择背景音乐，规划特效和画中画，并渲染短视频。

## 安装

先安装 FFmpeg：

```bash
ffmpeg -version
ffprobe -version
```

然后安装 Python 依赖：

```bash
pip install -r requirements.txt
```

## 使用

完整自动剪辑：

```bash
python scripts/auto_edit.py --input input.mp4 --output outputs --platform douyin --style dynamic --target-duration 30 --auto-optimize
```

开启更强自动优化（多候选策略自动评分并选最优）：

```bash
python scripts/auto_edit.py --input input.mp4 --output outputs --platform douyin --style dynamic --target-duration 30 --model-size small --auto-optimize --optimize-max-candidates 10
```

只分析视频：

```bash
python scripts/analyze_video.py --input input.mp4 --output outputs/analysis.json
```

只生成字幕：

```bash
python scripts/transcribe.py --input input.mp4 --output outputs/subtitles.srt
```

## 输出

```text
outputs/
├── final.mp4
├── subtitles.srt
├── subtitles.ass
├── edit_decision.json
├── analysis.json
├── optimize_report.json
└── render_report.md
```

## 音乐库

在 `assets/music` 里放音乐文件，并创建 `music_manifest.json`：

```json
[
  {
    "file": "energetic_beat.mp3",
    "mood": ["energetic", "dynamic"],
    "style": ["dynamic", "dance", "product"],
    "platform": ["douyin", "tiktok"],
    "volume": 0.18
  }
]
```

## Roadmap

- MVP：字幕、静音裁剪、竖屏、配乐、渲染。
- V2：关键帧视觉理解、关键词高亮、节奏点特效。
- V3：画中画真实渲染、多素材混剪、封面和发布文案。
- V4：接入多模态模型生成完整剪辑脚本。

## Batch Production Mode / 批量生产模式

```bash
python scripts/batch_edit.py \
  --input-dir raw_videos \
  --output-root batch_outputs \
  --platform douyin \
  --template auto \
  --target-duration 30 \
  --max-workers 1 \
  --publish-ready \
  --skip-existing \
  --make-zip
```

Outputs: `job_report.csv`, `job_report.json`, `batch_quality_report.md`, `publish_queue.json`, and one folder per video.

### Web UI

```bash
python scripts/launch_webui.py
```

Optional dependencies: `mediapipe`, `librosa`, `gradio`. Missing optional dependencies should only create warnings and fallback behavior.

## GPT Image / GPT Images 2 封面生成系统

本版本新增内容一致性优先的 AI 封面系统，支持单视频和批量生产。

### 封面模式

- `frame_only`：从视频高光帧生成真实截图封面，并用 PIL 本地绘制标题。
- `ai_enhanced`：默认推荐。使用视频关键帧作为参考图，通过 GPT Image 后端增强构图、光线、主体突出度，再本地绘制标题。
- `ai_generated`：在没有好截图但内容摘要明确时，根据视频理解生成封面。

默认原则：`内容匹配度 > 主体清晰度 > 标题可读性 > 点击吸引力 > 风格化`。

### 环境变量

启用 OpenAI 图片后端：

```bash
export OPENAI_API_KEY="你的 API Key"
```

没有 `OPENAI_API_KEY` 时不会崩溃，会自动回退到 `frame_only`，仍然输出 `cover.jpg`。

### 输出文件

每个成功任务会输出：

```text
cover.jpg
cover_variant_1.jpg
cover_variant_2.jpg
cover_variant_3.jpg
cover_prompt.json
cover_score.json
cover_consistency_report.json
title_candidates.json
```

### 模板配置示例

```yaml
cover:
  mode: ai_enhanced
  backend: openai_gpt_image
  model: gpt-image-1.5
  variants: 3
  output_size: "1024x1792"
  style: bold_result
  title_max_chars: 12
  content_consistency_required: true
  min_consistency_score: 0.65
  draw_text_locally: true
  fallback_mode: frame_only
```

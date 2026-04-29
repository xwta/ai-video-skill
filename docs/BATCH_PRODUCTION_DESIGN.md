# 短视频批量生产系统设计

auto-video-skill 已从单视频自动剪辑升级为批量生产流水线。

## 批量命令

```bash
python scripts/batch_edit.py --input-dir raw_videos --output-root batch_outputs --platform douyin --template auto --target-duration 30 --max-workers 1 --publish-ready --skip-existing --make-zip
```

## 质量分级

- 90-100：ready_to_publish
- 75-89：need_review
- 60-74：warning
- 0-59：failed_or_recut

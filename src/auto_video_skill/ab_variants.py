from __future__ import annotations
from pathlib import Path
import json, shutil
TITLE_PATTERNS={"result":["30秒生成成片","原片秒变短视频","一键剪出发布视频"],"pain":["剪视频太慢？","不会剪也能发","废片太多怎么办"],"contrast":["原来还能这样剪","没想到效果这么好","前后差距太明显"],"benefit":["省下一半剪辑时间","自动剪辑更高效","批量出片不用熬夜"],"suspense":["最后效果有点惊喜","重点在最后一步","别划走，看成片"],"tutorial":["3步做出短视频","新手也能自动剪","发布级剪辑流程"]}
def generate_title_variants(transcript: str="", platform: str="douyin", style: str="product_selling", max_titles: int=8)->list[str]:
    titles=[]
    for group in TITLE_PATTERNS.values(): titles.extend(group)
    out=[]
    for t in titles:
        if t not in out: out.append(t)
        if len(out)>=max_titles: break
    return out
def generate_ab_variants(output_dir: str|Path, transcript: str="", platform: str="douyin", style: str="product_selling")->dict:
    out=Path(output_dir); out.mkdir(parents=True, exist_ok=True); titles=generate_title_variants(transcript,platform,style); (out/"title_candidates.json").write_text(json.dumps(titles, ensure_ascii=False, indent=2), encoding="utf-8")
    variants=[]; cover=out/"cover.jpg"
    if cover.exists():
        for i in range(1,4):
            v=out/f"cover_variant_{i}.jpg"; shutil.copyfile(cover,v); variants.append(str(v))
    return {"titles":titles,"cover_variants":variants}

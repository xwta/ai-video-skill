from __future__ import annotations
from pathlib import Path
from typing import Any
import json
try: import yaml  # type: ignore
except Exception: yaml=None
def load_template(template_name_or_path: str, template_dir: str|Path="templates")->dict[str,Any]:
    p=Path(template_name_or_path)
    if not p.exists(): p=Path(template_dir)/f"{template_name_or_path}.yaml"
    if not p.exists(): raise FileNotFoundError(f"Template not found: {template_name_or_path}")
    if not yaml: raise RuntimeError("PyYAML is required to load templates. Install pyyaml.")
    data=yaml.safe_load(p.read_text(encoding="utf-8")) or {}; data["_template_path"]=str(p); return data
def deep_merge(base: dict, override: dict)->dict:
    out=dict(base)
    for k,v in override.items(): out[k]=deep_merge(out[k],v) if isinstance(v,dict) and isinstance(out.get(k),dict) else (v if v is not None else out.get(k))
    return out
def apply_template(base_config: dict[str,Any], template: dict[str,Any], cli_config: dict[str,Any]|None=None)->dict[str,Any]: return deep_merge(deep_merge(base_config or {}, template or {}), cli_config or {})
def save_resolved_config(config: dict[str,Any], path: str|Path)->None: Path(path).write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")

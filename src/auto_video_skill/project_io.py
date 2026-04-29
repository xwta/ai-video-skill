from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class RenderMode(str, Enum):
    FINAL_COMPOSE = "final_compose"
    LOSSLESS_ROUGH_CUT = "lossless_rough_cut"
    ANALYSIS_ONLY = "analysis_only"


@dataclass
class AutoVideoProject:
    version: str
    source_video: str
    output_dir: str
    platform: str = "douyin"
    style: str = "dynamic"
    render_mode: RenderMode = RenderMode.FINAL_COMPOSE
    metadata: dict[str, Any] = field(default_factory=dict)
    analysis: dict[str, Any] = field(default_factory=dict)
    edit_decision: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["render_mode"] = self.render_mode.value
        return data


def save_project(project: AutoVideoProject, output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(project.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    return output


def load_project(path: str | Path) -> AutoVideoProject:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    data["render_mode"] = RenderMode(data.get("render_mode", RenderMode.FINAL_COMPOSE.value))
    return AutoVideoProject(**data)

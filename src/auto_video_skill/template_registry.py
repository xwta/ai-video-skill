from pathlib import Path
try: import yaml  # type: ignore
except Exception: yaml=None
def list_templates(template_dir: str|Path="templates")->list[dict]:
    root=Path(template_dir); items=[]
    for p in sorted(root.glob("*.yaml")):
        data={}
        if yaml:
            try: data=yaml.safe_load(p.read_text(encoding="utf-8")) or {}
            except Exception: data={}
        items.append({"name":data.get("name",p.stem),"path":str(p),"description":data.get("description","")})
    return items
def get_template_description(name: str, template_dir: str|Path="templates")->str:
    for item in list_templates(template_dir):
        if item["name"]==name or Path(item["path"]).stem==name: return item.get("description","")
    return ""

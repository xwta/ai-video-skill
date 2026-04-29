from pathlib import Path
import zipfile
def make_batch_zip(output_root: str|Path, zip_path: str|Path|None=None)->str:
    root=Path(output_root); zip_path=Path(zip_path) if zip_path else root.with_suffix(".zip")
    with zipfile.ZipFile(zip_path,"w",zipfile.ZIP_DEFLATED) as zf:
        for p in root.rglob("*"):
            if p.is_file(): zf.write(p,p.relative_to(root.parent))
    return str(zip_path)

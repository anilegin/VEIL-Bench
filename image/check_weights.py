"""Record model files and sizes after fetching, then check them before scoring."""
import json
import sys
from pathlib import Path

root = Path("/weights")
manifest = root / ".veilbench-models"
if sys.argv[1:] == ["record"]:
    files = {}
    for folder in ("huggingface/hub", "insightface/models/buffalo_l", "deepface/weights",
                   "torch/hub", "clip", "mediapipe"):
        paths = [p for p in (root / folder).rglob("*")
                 if p.is_file() and not p.name.endswith((".lock", ".incomplete"))]
        if not paths:
            sys.exit(f"Empty model cache: {folder}")
        files.update({str(p.relative_to(root)): p.stat().st_size for p in paths})
    for p in root.glob("*"):
        if p.suffix in {".pth", ".ckpt"}:
            files[p.name] = p.stat().st_size
elif sys.argv[1:] == ["repair"]:
    if manifest.is_file():
        for name, size in json.loads(manifest.read_text()).items():
            path = root / name
            if Path(name).is_absolute() or ".." in Path(name).parts or not path.parent.resolve().is_relative_to(root):
                sys.exit(f"Invalid cache path: {name}")
            if path.is_file() and path.stat().st_size != size:
                # Preserve the damaged file so downloaders can replace it safely.
                backup = path.with_name(path.name + ".incomplete")
                if backup.exists():
                    sys.exit(f"Move {backup} aside before repairing {path}")
                path.rename(backup)
    sys.exit(0)
else:
    if not manifest.is_file():
        sys.exit("Missing /weights/.veilbench-models")
    files = json.loads(manifest.read_text())
for name, size in files.items():
    path = root / name
    if not path.is_file() or path.stat().st_size != size:
        sys.exit(f"Missing or incomplete file: {path}")
if sys.argv[1:] == ["record"]:
    temporary = manifest.with_suffix(".tmp")
    temporary.write_text(json.dumps(files, indent=2))
    temporary.replace(manifest)

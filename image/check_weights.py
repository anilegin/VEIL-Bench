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
        paths = [p for p in (root / folder).rglob("*") if p.is_file() and not p.name.endswith(".lock")]
        if not paths:
            sys.exit(f"Empty model cache: {folder}")
        files.update({str(p.relative_to(root)): p.stat().st_size for p in paths})
    for p in root.glob("*"):
        if p.suffix in {".pth", ".ckpt"}:
            files[p.name] = p.stat().st_size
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

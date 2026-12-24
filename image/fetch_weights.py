#!/usr/bin/env python3
"""Downloads the model files the evaluation needs into /weights (once; files already there are kept). Env: a2.
All of them are public; no account or token is needed. Sources are the ones the cluster used:
  AdaFace IR-101 (MS1MV3)     Google Drive link of the AdaFace README       -> adaface_ir101_ms1mv3.ckpt
  MagFace iResNet-100         Google Drive link of the MagFace README       -> magface_iresnet100.pth
  6DRepNet                    the URL the sixdrepnet package downloads from -> 6DRepNet_300W_LP_AFLW2000.pth
  AMT-S (VBench smoothness)   lalala125/AMT on Hugging Face (go.sh setup)    -> amt-s.pth
  Q-Align                     q-future/one-align on Hugging Face            -> huggingface/ (standard cache)
  InsightFace buffalo_l       InsightFace's own downloader                  -> insightface/
  DeepFace age/gender/race + RetinaFace: DeepFace's own downloader, run in the anonnet env by `veilbench fetch`
Sizes are checked against the cluster's copies."""
import json, os, sys, urllib.request
from pathlib import Path

W = Path("/weights")
UA = {"User-Agent": "Mozilla/5.0 (VEIL-Bench weight fetcher)"}
FILES = [  # name, url, size of the cluster's copy (None: not recorded)
    ("adaface_ir101_ms1mv3.ckpt",
     "https://drive.usercontent.google.com/download?id=1hRI8YhlfTx2YMzyDwsqLTOxbyFVOqpSI&export=download&confirm=t", 452546127),
    ("magface_iresnet100.pth",
     "https://drive.usercontent.google.com/download?id=1Bd87admxOZvbIOAyTkGEntsEz3fyMt7H&export=download&confirm=t", 283040192),
    ("6DRepNet_300W_LP_AFLW2000.pth", "https://cloud.ovgu.de/s/Q67RnLDy6JKLRWm/download/6DRepNet_300W_LP_AFLW2000.pth", 157315191),
    ("amt-s.pth", "https://huggingface.co/lalala125/AMT/resolve/main/amt-s.pth", None),
]


def get(name, url, size):
    dest = W / name
    if dest.is_file() and dest.stat().st_size and (size is None or dest.stat().st_size == size):
        print(f"  have {name}")
        return True
    part = dest.with_name(name + ".part")
    print(f"  get  {name}", flush=True)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, open(part, "wb") as f:
            while True:
                b = r.read(1 << 22)
                if not b:
                    break
                f.write(b)
    except Exception as e:
        part.unlink(missing_ok=True)
        print(f"  FAILED {name}: {e}\n  download it by hand from {url} and put it in your weights folder as {name}")
        return False
    with open(part, "rb") as f:
        if f.read(64).lstrip().startswith(b"<"):
            part.unlink()
            print(f"  FAILED {name}: got a web page instead of the file (Google Drive limit?). Download it by hand from\n"
                  f"  {url}\n  and put it in your weights folder as {name}")
            return False
    if not part.stat().st_size or (size and part.stat().st_size != size):
        n = part.stat().st_size
        part.unlink()
        print(f"  FAILED {name}: {n} bytes, the cluster's copy has {size}")
        return False
    part.rename(dest)
    return True


if not os.access(W, os.W_OK):
    sys.exit("/weights is not writable: mount a folder of yours there")
ok = all([get(*f) for f in FILES])

print("== Q-Align (q-future/one-align), about 16 GB", flush=True)
from huggingface_hub import snapshot_download
from huggingface_hub.errors import LocalEntryNotFoundError


def qalign_snapshot(local):
    snapshot = Path(snapshot_download("q-future/one-align", cache_dir=W / "huggingface/hub",
                                      local_files_only=local))
    index = json.loads((snapshot / "pytorch_model.bin.index.json").read_text())
    required = set(index["weight_map"].values())
    if not required:
        raise ValueError("Q-Align weight index is empty")
    required.update(["config.json", "modeling_mplug_owl2.py", "tokenizer.model",
                     "tokenizer_config.json", "preprocessor_config.json"])
    for name in sorted(required):
        path = snapshot / name
        if not path.is_file() or not path.stat().st_size:
            raise FileNotFoundError(f"Missing or empty Q-Align file: {path}")
    return snapshot


try:
    snapshot = qalign_snapshot(True)
except (LocalEntryNotFoundError, FileNotFoundError, ValueError):
    snapshot = qalign_snapshot(False)
print("  ", snapshot)

print("== InsightFace buffalo_l", flush=True)
from insightface.utils.storage import ensure_available
print("  ", ensure_available("models", "buffalo_l", root=str(W / "insightface")))
sys.exit(0 if ok else 1)

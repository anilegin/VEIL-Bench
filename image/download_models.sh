#!/usr/bin/env bash
set -euo pipefail
cd /opt/veilbench/image
rm -f /weights/.veilbench-models
/opt/envs/a2/bin/python fetch_weights.py
/opt/envs/bench/bin/python mediapipe_assets.py fetch
/opt/envs/vbench/bin/python - <<'PY'
import torch, clip
from pathlib import Path
torch.hub.load("facebookresearch/dino:main", "dino_vitb16", trust_repo=True)
assert (Path(torch.hub.get_dir()) / "checkpoints/dino_vitbase16_pretrain.pth").is_file()
clip.load("ViT-B/32", device="cpu", download_root="/weights/clip")
assert Path("/weights/clip/ViT-B-32.pt").is_file()
PY
/opt/envs/anonnet/bin/python - <<'PY'
from deepface import DeepFace
from retinaface import RetinaFace
for model in ("Age", "Gender", "Race"):
    DeepFace.build_model(model, task="facial_attribute")
RetinaFace.build_model()
PY
/opt/envs/a2/bin/python check_weights.py record
echo "All VEIL-Bench models are cached in /weights."

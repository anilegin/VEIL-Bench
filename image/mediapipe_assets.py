"""Keep wheel-bundled models outside the image, at MediaPipe's expected paths."""
import shutil
import subprocess
import sys
import sysconfig
import tempfile
from importlib.metadata import version
from pathlib import Path

PACKAGE = Path(sysconfig.get_path("purelib")) / "mediapipe"
CACHE = Path("/weights/mediapipe") / version("mediapipe")
MANIFEST = PACKAGE.parent / "mediapipe-assets.txt"


def strip():
    assets = sorted(p.relative_to(PACKAGE) for p in PACKAGE.rglob("*")
                    if p.suffix in {".tflite", ".task", ".onnx", ".model"})
    if not any(p.name == "face_landmark.tflite" for p in assets):
        raise RuntimeError("Missing FaceMesh models in MediaPipe wheel")
    MANIFEST.write_text("".join(f"{p}\n" for p in assets))
    for path in assets:
        target = PACKAGE / path
        target.unlink()
        target.symlink_to(CACHE / path)


def fetch():
    assets = [Path(p) for p in MANIFEST.read_text().splitlines()]
    missing = [p for p in assets if not (CACHE / p).is_file() or not (CACHE / p).stat().st_size]
    if missing:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["uv", "pip", "install", "--no-deps", "--target", tmp,
                            "--python", sys.executable, f"mediapipe=={version('mediapipe')}"], check=True)
            for path in missing:
                dest = CACHE / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                partial = dest.with_suffix(".part")
                shutil.copyfile(Path(tmp) / "mediapipe" / path, partial)
                partial.replace(dest)
    import mediapipe as mp
    for refine in (False, True):
        with mp.solutions.face_mesh.FaceMesh(static_image_mode=True, refine_landmarks=refine):
            pass


if __name__ == "__main__":
    {"strip": strip, "fetch": fetch}[sys.argv[1]]()

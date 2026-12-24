<h1 align="center">AnonNET2: Robust Video Face Anonymization with Standardized Privacy Evaluation</h1>
<h2 align="center">VEIL-Bench</h2>

<p align="center">
  <a href="https://anilegin.github.io/anonnet2-project-website/assets/paper/AnonNET2.pdf"><img src="https://img.shields.io/badge/Paper-AnonNET2-red" alt="AnonNET2 paper"></a>
  <a href="https://anilegin.github.io/anonnet2-project-website/"><img src="https://img.shields.io/badge/Project-AnonNET2-green" alt="AnonNET2 project page"></a>
  <a href="https://github.com/aryank2804/AnonNET2"><img src="https://img.shields.io/badge/Method-AnonNET2-blue" alt="AnonNET2 repository"></a>
</p>

<p align="center">
  Aryan Khurana<sup>1,3</sup>,
  <a href="https://anilegin.com">Anil Egin</a><sup>2</sup>,
  <a href="https://www.michalbalazia.com/">Michal Balazia</a><sup>1</sup>,
  Vinay Chamola<sup>3</sup>,
  <a href="https://www-sop.inria.fr/members/Antitza.Dantcheva/">Antitza Dantcheva</a><sup>1</sup>
  <br>
  <sup>1</sup> Inria, Université Côte d’Azur · <sup>2</sup> Sapienza University of Rome · <sup>3</sup> BITS Pilani
</p>

<p align="center">
  <img src="./assets/inria-logo.png" alt="Inria" height="50">
  <img src="./assets/sapienza-transparent.png" alt="Sapienza University of Rome" height="50">
  <img src="./assets/BITS_Pilani-Logo.svg.webp" alt="Birla Institute of Technology and Science, Pilani" height="50">
</p>

**VEIL-Bench** evaluates how well a video face anonymization method hides a person's identity while preserving facial motion, visual quality, and the surrounding scene. It compares your anonymized videos with the original clips across seven benchmark sets.

We introduced VEIL-Bench in the [AnonNET2 paper](https://anilegin.github.io/anonnet2-project-website/assets/paper/AnonNET2.pdf) and used it to compare video face anonymization methods. You can use the same clips and metrics to evaluate your own method or try the [AnonNET2 pipeline](https://github.com/aryank2804/AnonNET2).

[Metrics](#evaluation-metrics) · [Benchmark sets](#benchmark-sets) · [Setup](#1-prepare-the-image-and-weights-on-a-connected-machine) · [Scoring](#4-score-anonymized-videos) · [Apptainer](#run-with-apptainer) · [Citation](#citation)

## Evaluation metrics

### Privacy and identity

| Category | What VEIL-Bench measures | Sets | Output |
|---|---|---|---|
| Re-identification | AdaFace and MagFace match anonymized clips against original gallery videos. Reports rank-1 and rank-5 accuracy, equal error rate (EER), and true accept rate at 1% false accept rate. | `256`, `side`, `mead` | `privacy.txt` |
| Top-k identification | How often the correct identity appears among the top 1, 5, 10, or 20 matches. | `256`, `side`, `mead` | `topk.txt` |
| Privacy under three attacks | T1 compares average face embeddings, T2 uses the strongest frame match, and T3a uses a gallery from another session. | `256` | `report.txt` |
| Identity consistency | Cosine similarity between faces within the same output clip, including adjacent frames, the 5th percentile, and the worst frame. | All seven | `report.txt` |
| Missed anonymization | Percentage of apparently untouched frames and clips with consecutive untouched frames, estimated from changes inside and outside the face. | All seven | `videonative.txt` |

Lower identification accuracy and higher EER indicate stronger privacy against the tested recognizers. High identity consistency means the output face stays stable across frames. Read it alongside re-identification scores to see whether that face still matches the original person.

### Preservation and visual quality

These measurements run on all seven sets.

| Category | Measurements | How to read them | Output |
|---|---|---|---|
| Head pose and expression | 6DRepNet yaw, pitch, and roll errors, plus MediaPipe expression error | Lower error means closer agreement with the original. | `report.txt` |
| Mouth, eyes, and gaze | Mouth and eye motion correlations, mouth opening difference, and gaze difference | Correlations near 1 and differences near 0 indicate closer tracking. | `quality.txt` |
| Background | Structural similarity (SSIM) and peak signal-to-noise ratio (PSNR) outside the face | Higher values indicate closer agreement. SSIM of 1 means identical regions. | `ssim_outside.txt`, `quality.txt` |
| Facial attributes | Agreement between DeepFace estimates of age, gender, and ethnicity before and after anonymization | These are model estimates. Compare agreement and age differences across clips. | `attributes.txt` |
| Temporal stability | Face flicker, motion-compensated warping error, and changes between consecutive frames | Lower warping error indicates steadier motion. A flicker ratio above 1 means more flicker than the original. | `warp.txt`, `videonative.txt`, `quality.txt` |
| Video consistency | VBench subject consistency, background consistency, motion smoothness, and DINO inter-frame distance | Higher VBench scores indicate greater consistency or smoothness. DINO distance measures change between frames. | `report.txt` |
| Perceptual quality | Q-Align quality and aesthetics on eight sampled frames, scored separately for full frames and face crops | Higher scores indicate better predicted quality or aesthetics. | `report.txt`, `qalign_face.txt` |
| Face quality | AdaFace feature norm, MagFace magnitude, and sharpness relative to the original | Higher recognition quality scores indicate clearer faces. A sharpness ratio of 1 matches the original. | `face_quality.txt`, `quality.txt` |

Use `stratify.txt` to compare results by head angle, face size, gender, ethnicity, and age. For `256`, the `privacy_utility_*.pdf` plots compare privacy with face quality and other measures of preservation.

## Benchmark sets

The seven sets contain **800 evaluation clips** plus reference gallery clips. The included manifests and clip lists let you recreate the selections from the source datasets.

| Set | Evaluation clips | Source dataset |
|---|---:|---|
| `256` | 256 | VoxCeleb2 development and test sets |
| `side` | 48 | VoxCeleb2 test set |
| `mead` | 96 | MEAD |
| `ava` | 150 | AVA-ActiveSpeaker validation set |
| `hdtf` | 50 | [HDTF](https://github.com/MRzzm/HDTF) |
| `pexels` | 100 | Pexels videos listed by HumanVid; downloaded automatically |
| `tiktok` | 100 | HDNet TikTok dataset |

The clip builder also prepares original gallery videos for `256`, `side`, and `mead`. Keep these in the benchmark directory for re-identification. Only the evaluation clips listed in [run256.txt](sets/256/run256.txt) or each other set's `list.txt` need anonymized counterparts.

## Requirements

- Linux and Docker with the NVIDIA Container Toolkit
- An NVIDIA GPU with at least 40 GB of memory and driver 580 or newer
- Approximately 30 GB for the container image, 20 GB for model weights, plus space for the source datasets, generated clips, anonymized videos, and results

All evaluation weights are public; no Hugging Face account or token is required.

## 1. Prepare the image and weights on a connected machine

From the repository root, build the image locally or pull the published image from GitHub Container Registry.

```bash
docker build -t veilbench .
```

To use the published image instead, run these commands to give it the same local tag used throughout this guide.

```bash
docker pull ghcr.io/anilegin/veil-bench:latest
docker tag ghcr.io/anilegin/veil-bench:latest veilbench
```

For a GPU host without internet access, download the evaluation weights in advance. This step runs on CPU. On a connected GPU host, you can skip it and let the first scoring run fill the cache.

```bash
W="$HOME/veilbench-weights"
bash download_weights.sh "$W"
```

The script runs `veilbench fetch` inside the image. Set `VEILBENCH_IMAGE` to use a different local image tag. Run the same command again after an interrupted download to reuse cached files.

The cache includes AdaFace, MagFace, InsightFace buffalo_l, 6DRepNet, MediaPipe, Q-Align, DeepFace age, gender and race models, RetinaFace, DINO ViT-B/16, CLIP ViT-B/32 and AMT-S. It also contains DINO source code and the Q-Align configuration and code.

To transfer the image and weights to a disconnected machine, create two archives:

```bash
docker save veilbench -o veilbench.tar
tar -cf veilbench-weights.tar -C "$W" .
```

Copy both archives to the GPU host. The weights archive preserves the Hugging Face symlinks and the hidden `.veilbench-models` manifest. For Docker, load the image and extract the weights:

```bash
docker load -i veilbench.tar
W="$HOME/veilbench-weights"
mkdir -p "$W"
tar -xf veilbench-weights.tar -C "$W"
```

## 2. Build the benchmark clips

Prepare clips on a connected machine if using `pexels`, which downloads source videos. Transfer the resulting benchmark directory and anonymized videos to the GPU host or use shared storage.

Place or link your downloaded datasets below one directory using this layout:

```text
DATA/voxceleb2/mp4/<id>/<video>/<utterance>.mp4
DATA/voxceleb2/dev/mp4/<id>/<video>/<utterance>.mp4
DATA/mead/<actor>/video/<view>/neutral/level_1/<number>.mp4
DATA/ava/<video-file>
DATA/hdtf/<name>.mp4
DATA/tiktok/<sequence>/YouTube.mp4
```

Then cut the frozen benchmark selections:

```bash
DATA=/path/to/datasets
B=/path/to/veilbench-data
mkdir -p "$B"

docker run --rm --user "$(id -u):$(id -g)" \
  -v "$DATA:/data:ro" -v "$B:/bench" \
  veilbench build 256 side mead ava hdtf pexels tiktok
```

The generated clips are written to `$B/<set>/clips_81f/<clip>.mp4`.

HDTF is distributed as YouTube links with timestamps and face windows. Download and split it with the scripts from the [HDTF repository](https://github.com/MRzzm/HDTF). VEIL-Bench uses the first 81 frames of 50 resulting clips. Differences in upstream downloading or preprocessing may produce slightly different clips.

## 3. Run your anonymization method

Process the listed evaluation clips in `$B/<set>/clips_81f` with your anonymization method. Preserve the input resolution and frame count. Save each result using the original clip name under your output directory.

```text
VIDEOS/<set>/<clip>.mp4
```

VEIL-Bench also accepts `VIDEOS/<set>/<clip>_anonymized.mp4`.

## 4. Score anonymized videos

Scoring uses the cached models first. If the cache is incomplete, VEIL-Bench tries to download the missing files and retries once after five seconds. If the download fails, scoring stops with an error. For a disconnected GPU host, transfer the complete cache from step 1.

```bash
W="$HOME/veilbench-weights"
B=/path/to/veilbench-data
VIDEOS=/path/to/anonymized-videos
OUT=/path/to/veilbench-results
mkdir -p "$W" "$OUT"

docker run --rm --gpus all --user "$(id -u):$(id -g)" \
  -v "$W:/weights" \
  -v "$B:/bench:ro" \
  -v "$VIDEOS:/videos:ro" \
  -v "$OUT:/out" \
  veilbench score 256 side mead ava hdtf pexels tiktok
```

Results are written to `$OUT/<set>/`. Your submitted method appears as `ours` or `swaps` in the generated tables; `original` denotes the unchanged source clips.

A complete evaluation takes several hours. Work is cached in `$OUT/_work`, so the same command can resume an interrupted run. To run selected measurements only, pass `--stages "..."`. Run `docker run --rm veilbench help` for the available stages.

For a first run, replace the set list with `256 --stages "quality ssim"` to check facial motion and background preservation. See [evaluation metrics](#evaluation-metrics) for the corresponding output files.

## Run with Apptainer

Convert the Docker archive from step 1 to an Apptainer image:

```bash
apptainer build veilbench.sif docker-archive://veilbench.tar
```

Transfer the SIF and weights archive to the GPU host. Extract the weights as in step 1 and set the paths from steps 2–4.

```bash
apptainer run --nv \
  -B "$W:/weights" \
  -B "$B:/bench:ro" \
  -B "$VIDEOS:/videos:ro" \
  -B "$OUT:/out" \
  veilbench.sif score 256
```

## Reproducibility notes

- `sets/` contains the frozen clip lists and metadata, not the source videos.
- `code/` contains the evaluation scripts used for the paper.
- `envs/` pins the separate Python environments required by the evaluation stages.
- The original evaluation used MediaPipe 0.10.14. This build uses 0.10.15 from PyPI. Face landmark measurements may differ between versions.
- `download_weights.sh` runs the model downloader in `image/download_models.sh`.

## Citation

If you use VEIL-Bench, please cite the paper that introduced it:

```bibtex
@article{khurana2026anonnet2,
  title  = {AnonNET2: Robust Video Face Anonymization with Standardized Privacy Evaluation},
  author = {Khurana, Aryan and Egin, Anil and Balazia, Michal and Chamola, Vinay and Dantcheva, Antitza},
  year   = {2026}
}
```

## Licences

The source datasets retain their respective licences. AdaFace, MagFace, 6DRepNet, Q-Align, VBench, DeepFace, and InsightFace models are downloaded from their authors and retain their original licences. InsightFace models are restricted to non-commercial research use.

## Contact

For questions or feedback, contact [Anil Egin](mailto:anilegin@gmail.com).

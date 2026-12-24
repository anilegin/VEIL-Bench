<h1 align="center">VEIL-Bench: Standardized Evaluation for Video Face Anonymization</h1>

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

**VEIL-Bench** evaluates video face anonymization methods using the protocol introduced in *AnonNET2: Robust Video Face Anonymization with Standardized Privacy Evaluation*. You can score videos from any anonymization method.

For the anonymization pipeline described in the paper, see [AnonNET2 on GitHub](https://github.com/aryank2804/AnonNET2).

VEIL-Bench measures re-identification privacy, identity consistency, pose and expression preservation, mouth and eye motion, gaze, background preservation, temporal stability, perceptual quality, and demographic-attribute preservation. The Docker image packages the frozen evaluation code and environments used for the paper.

## Benchmark sets

VEIL-Bench uses seven sets. Videos are not redistributed: the included manifests and clip lists let you reproduce the benchmark clips from your own copies of the source datasets.

| Set | Clips | Source dataset |
|---|---:|---|
| `256` | 256, plus gallery | VoxCeleb2 development and test sets |
| `side` | 48, plus gallery | VoxCeleb2 test set |
| `mead` | 96, plus gallery | MEAD |
| `ava` | 150 | AVA-ActiveSpeaker validation set |
| `hdtf` | 50 | [HDTF](https://github.com/MRzzm/HDTF) |
| `pexels` | 100 | Pexels videos listed by HumanVid; downloaded automatically |
| `tiktok` | 100 | HDNet TikTok dataset |

## Requirements

- Linux and Docker with the NVIDIA Container Toolkit
- An NVIDIA GPU with at least 40 GB of memory and driver 580 or newer
- Approximately 30 GB for the container image, 20 GB for model weights, plus space for the source datasets, generated clips, anonymized videos, and results

All evaluation weights are public; no Hugging Face account or token is required.

## 1. Prepare the image and weights on a connected machine

Build the software image and download the evaluation weights separately. The download runs on CPU and requires no GPU.

```bash
docker build -t veilbench .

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

Process every file in `$B/<set>/clips_81f` with the method you want to evaluate. Preserve the input resolution and frame count, and write each result as:

```text
VIDEOS/<set>/<clip>.mp4
```

VEIL-Bench also accepts `VIDEOS/<set>/<clip>_anonymized.mp4`.

## 4. Score anonymized videos offline

Set `W` and `B` to the absolute paths of the weights and benchmark directories on the GPU host. Scoring checks the cached files against the manifest before starting. Docker disables networking for this run.

```bash
VIDEOS=/path/to/anonymized-videos
OUT=/path/to/veilbench-results
mkdir -p "$OUT"

docker run --rm --network none --gpus all --user "$(id -u):$(id -g)" \
  -v "$W:/weights:ro" \
  -v "$B:/bench:ro" \
  -v "$VIDEOS:/videos:ro" \
  -v "$OUT:/out" \
  veilbench score 256 side mead ava hdtf pexels tiktok
```

Results are written to `$OUT/<set>/`. Your submitted method appears as `ours` or `swaps` in the generated tables; `original` denotes the unchanged source clips.

A complete evaluation takes several hours. Work is cached in `$OUT/_work`, so the same command can resume an interrupted run. To run selected measurements only, pass `--stages "..."`. Run `docker run --rm veilbench help` for the available stages.

## Outputs

| File | Contents |
|---|---|
| `privacy.txt` | AdaFace and MagFace rank-1 identification and EER for `256`, `side`, and `mead` |
| `report.txt` | T1/T2/T3a privacy, identity consistency, pose and expression error, Q-Align, and VBench |
| `topk.txt` | Rank-1/5/10/20 identification for `256`, `side`, and `mead` |
| `quality.txt` | Mouth and eye motion, gaze, head pose, background, sharpness, and flicker |
| `ssim_outside.txt` | SSIM and PSNR outside the face region |
| `attributes.txt` | DeepFace age, gender, and ethnicity preservation |
| `videonative.txt`, `warp.txt` | Untouched frames, flicker, and warping error |
| `face_quality.txt`, `qalign_face.txt` | Face-region quality measurements |
| `stratify.txt` | Results stratified by head angle, face size, gender, ethnicity, and age |
| `privacy_utility_*.pdf` | Privacy–utility plots for the `256` set |

## Run with Apptainer

Convert the Docker archive from step 1 to an Apptainer image:

```bash
apptainer build veilbench.sif docker-archive://veilbench.tar
```

Transfer the SIF and weights archive to the GPU host. Extract the weights as in step 1 and set the paths from steps 2–4.

```bash
apptainer run --nv \
  -B "$W:/weights:ro" \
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

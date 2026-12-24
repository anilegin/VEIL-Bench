#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 1 ]]; then
    echo "Usage: bash download_weights.sh WEIGHTS_DIRECTORY" >&2
    exit 2
fi
mkdir -p "$1"
weights=$(cd "$1" && pwd -P)
docker run --rm --user "$(id -u):$(id -g)" \
    -v "$weights:/weights" "${VEILBENCH_IMAGE:-veilbench}" fetch

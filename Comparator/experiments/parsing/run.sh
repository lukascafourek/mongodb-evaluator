#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
if (( $# != 0 )); then
    echo "Usage: bash run.sh" >&2
    exit 2
fi
if ! docker info >/dev/null 2>&1; then
    echo "Docker must be running and accessible to the current user." >&2
    exit 1
fi
# Require Docker Buildx for multi-platform builds and advanced features.
if ! docker buildx version >/dev/null 2>&1; then
    echo "Missing Docker Buildx plugin. Install Buildx for your Docker installation." >&2
    exit 1
fi
# Accept the installed layout and the nested staging layout.
comparator=$(cd "$here/../.." && pwd)
if [[ ! -f "$comparator/BasicTests/prototype_selection.csv" ]]; then
    comparator=$(dirname "$comparator")
fi
for suite in BasicTests HiddenTests TaskTests; do
    if [[ ! -d "$comparator/$suite" ]]; then
        echo "Missing fixture directory: $comparator/$suite" >&2
        exit 1
    fi
done
results="$here/results"
mkdir -p "$results"
work=$(mktemp -d "$results/run-$(date +%Y%m%d-%H%M%S)-XXXXXX")
echo "Results: $work"
image=comparator-parser-experiments:toolchain
docker buildx build --load --tag "$image" "$here"
cd "$here"
# MongoDB storage types and field order
# Run the pinned MongoDB image without exposing a host port.
docker run --rm -i --network none mongo:7.0.28 bash -ec '
    mongod --fork --logpath /tmp/probe.log --dbpath /data/db --bind_ip 127.0.0.1
    cat >/tmp/probe.js
    mongosh --quiet --norc --file /tmp/probe.js' < mongo.js | tee "$work/mongo.log"
# Run the remaining measurements in the prepared toolchain image.
docker run --rm \
    --user "$(id -u):$(id -g)" \
    --env HOME=/tmp \
    --mount "type=bind,source=$comparator,target=/fixtures,readonly" \
    --mount "type=bind,source=$here,target=/experiments,readonly" \
    --mount "type=bind,source=$work,target=/results" \
    "$image" bash /experiments/run_experiments.sh
echo "All experiments completed. Results: $work"

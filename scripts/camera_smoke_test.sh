#!/usr/bin/env bash

# Record a short, headless 720p30 H.264 clip to validate the camera pipeline.

set -euo pipefail

output_path="${1:-camera-test-720p30.h264}"

if ! command -v rpicam-vid >/dev/null 2>&1; then
    printf 'ERROR: rpicam-vid is not installed or not available on PATH.\n' >&2
    exit 1
fi

printf 'Recording 10 seconds of 1280x720 video at 30 FPS to %s\n' "$output_path"
rpicam-vid \
    --nopreview \
    --timeout 10000 \
    --width 1280 \
    --height 720 \
    --framerate 30 \
    --codec h264 \
    --output "$output_path"

if [[ ! -s "$output_path" ]]; then
    printf 'ERROR: recording did not produce a non-empty file.\n' >&2
    exit 1
fi

printf 'Recording complete.\n'
ls -lh -- "$output_path"


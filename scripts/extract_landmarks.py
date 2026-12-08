#!/usr/bin/env python3
"""Extract MediaPipe hand landmarks from raw SignPi H.264 clips."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import mediapipe as mp
import numpy as np
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


def decode_frames(video_path: Path, width: int, height: int):
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error"]
    if video_path.suffix.lower() == ".h264":
        command.extend(["-f", "h264"])
    command.extend([
        "-i", str(video_path),
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "pipe:1",
    ])
    process = subprocess.Popen(command, stdout=subprocess.PIPE)
    frame_size = width * height * 3
    try:
        while True:
            data = process.stdout.read(frame_size) if process.stdout else b""
            if len(data) != frame_size:
                break
            yield data
    finally:
        if process.stdout:
            process.stdout.close()
        return_code = process.wait()
        if return_code != 0:
            raise RuntimeError(f"ffmpeg failed for {video_path} with exit code {return_code}")


def landmarks_for_frame(detector, frame_bytes: bytes, width: int, height: int, timestamp_ms: int):
    frame = np.frombuffer(frame_bytes, dtype=np.uint8).reshape((height, width, 3))
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
    result = detector.detect_for_video(image, timestamp_ms)
    hands = []
    for hand_index, hand in enumerate(result.hand_landmarks):
        handedness = "unknown"
        if hand_index < len(result.handedness) and result.handedness[hand_index]:
            handedness = result.handedness[hand_index][0].category_name or "unknown"
        hands.append(
            {
                "handedness": handedness,
                "landmarks": [{"x": p.x, "y": p.y, "z": p.z} for p in hand],
            }
        )
    return hands


def process_clip(
    detector,
    clip_path: Path,
    output_path: Path,
    width: int,
    height: int,
    fps: int,
    timestamp_offset_ms: int,
):
    frames = []
    for index, frame_bytes in enumerate(decode_frames(clip_path, width, height)):
        timestamp_ms = timestamp_offset_ms + round(index * 1000 / fps)
        hands = landmarks_for_frame(detector, frame_bytes, width, height, timestamp_ms)
        frames.append({"frame": index, "timestamp_ms": timestamp_ms, "hands": hands})
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "source_video": clip_path.name,
                "width": width,
                "height": height,
                "fps": fps,
                "frame_count": len(frames),
                "frames": frames,
            },
            separators=(",", ":"),
        )
        + "\n",
        encoding="utf-8",
    )
    return len(frames), sum(bool(frame["hands"]) for frame in frames)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="raw dataset root, e.g. data/raw")
    parser.add_argument("--model", type=Path, default=Path("hand_landmarker.task"))
    parser.add_argument("--output", type=Path, default=Path("data/landmarks"))
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()
    if not args.model.is_file():
        print(f"ERROR: MediaPipe model not found: {args.model}", file=sys.stderr)
        print("Download hand_landmarker.task before running extraction.", file=sys.stderr)
        return 2
    clips = sorted([*args.root.rglob("*.h264"), *args.root.rglob("*.mp4")])
    if not clips:
        print(f"ERROR: no .h264 clips found under {args.root}", file=sys.stderr)
        return 2

    options = vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=str(args.model)),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=2,
        min_hand_detection_confidence=0.5,
        min_hand_presence_confidence=0.5,
        min_tracking_confidence=0.5,
    )
    manifest = []
    with vision.HandLandmarker.create_from_options(options) as detector:
        for index, clip in enumerate(clips, start=1):
            relative = clip.relative_to(args.root).with_suffix(".json")
            output = args.output / relative
            print(f"[{index}/{len(clips)}] {clip}", flush=True)
            try:
                frame_count, detected_frames = process_clip(
                    detector,
                    clip,
                    output,
                    args.width,
                    args.height,
                    args.fps,
                    timestamp_offset_ms=(index - 1) * 1_000_000,
                )
            except RuntimeError as exc:
                print(f"  ERROR skipped: {exc}", flush=True)
                continue
            manifest.append(
                {
                    "source_video": str(clip),
                    "landmarks": str(output),
                    "frame_count": frame_count,
                    "detected_frames": detected_frames,
                }
            )
            print(f"  frames={frame_count} detected_frames={detected_frames}", flush=True)

    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "manifest.json").write_text(
        json.dumps({"clips": manifest}, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote manifest: {args.output / 'manifest.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


#!/usr/bin/env python3
"""Interactive, restart-safe labeled capture tool for the Raspberry Pi.

The Pi records the camera stream; the Windows machine is used later for
preprocessing and training. Raw clips are intentionally kept outside Git.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

LABELS = (
    "HELLO",
    "GOOD-MORNING",
    "YES",
    "NO",
    "HOW-ARE-YOU",
    "NICE-TO-MEET-YOU",
    "THANK-YOU",
    "K",
    "E",
    "N",
)


def next_clip_number(label_dir: Path) -> int:
    highest = 0
    for metadata_path in label_dir.glob("clip_*.json"):
        try:
            highest = max(highest, int(metadata_path.stem.removeprefix("clip_")))
        except ValueError:
            continue
    return highest + 1


def choose_label() -> str:
    print("\nChoose a sign:")
    for index, label in enumerate(LABELS, start=1):
        print(f"  {index:2d}. {label}")
    while True:
        value = input("Sign number (q to quit): ").strip().lower()
        if value == "q":
            raise SystemExit(0)
        try:
            label = LABELS[int(value) - 1]
        except (ValueError, IndexError):
            print("Please enter a number from 1 to 10.")
            continue
        return label


def positive_int(prompt: str, default: int) -> int:
    while True:
        value = input(f"{prompt} [{default}]: ").strip()
        if not value:
            return default
        try:
            parsed = int(value)
            if parsed > 0:
                return parsed
        except ValueError:
            pass
        print("Please enter a positive whole number.")


def run_capture(video_path: Path, duration: int, preview: bool, width: int, height: int) -> None:
    command = [
        "rpicam-vid",
        "--qt-preview" if preview else "--nopreview",
        "--timeout",
        str(duration * 1000),
        "--width",
        str(width),
        "--height",
        str(height),
        "--framerate",
        "30",
        "--codec",
        "h264",
        "--inline",
        "--output",
        str(video_path),
    ]
    try:
        subprocess.run(command, check=True)
    except FileNotFoundError as error:
        raise RuntimeError("rpicam-vid is not installed or is not on PATH") from error
    except subprocess.CalledProcessError as error:
        raise RuntimeError(f"camera command failed with exit code {error.returncode}") from error


def write_metadata(metadata_path: Path, values: dict[str, object]) -> None:
    metadata_path.write_text(
        json.dumps(values, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=Path("data/raw"))
    parser.add_argument("--signer-id", default="signer_001")
    parser.add_argument("--session-id", default="session_001")
    parser.add_argument("--duration", type=int, default=6)
    parser.add_argument("--count", type=int, default=0, help="0 means keep recording")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument(
        "--preview",
        action="store_true",
        help="show the camera preview on the Pi's HDMI display",
    )
    args = parser.parse_args()

    if args.duration <= 0 or args.count < 0:
        parser.error("--duration must be positive and --count cannot be negative")
    if not args.signer_id or not args.session_id:
        parser.error("signer and session IDs cannot be empty")

    print("SignPi labeled capture")
    print("Use anonymous IDs only. Press Ctrl+C to stop safely.")
    print(f"Data root: {args.data_root.resolve()}")
    if args.width <= 0 or args.height <= 0:
        parser.error("--width and --height must be positive")
    print(f"Duration: {args.duration} seconds | Resolution: {args.width}x{args.height} | FPS: 30")

    captured = 0
    try:
        while args.count == 0 or captured < args.count:
            label = choose_label()
            repetition = positive_int("Repetition number", captured + 1)
            label_dir = args.data_root / args.signer_id / args.session_id / label
            label_dir.mkdir(parents=True, exist_ok=True)
            clip_number = next_clip_number(label_dir)
            video_path = label_dir / f"clip_{clip_number:03d}.h264"
            metadata_path = label_dir / f"clip_{clip_number:03d}.json"

            print("Position the signer, then get ready.")
            for seconds in (3, 2, 1):
                print(f"  Recording in {seconds}...", flush=True)
                time.sleep(1)
            print("  RECORDING", flush=True)

            started_at = datetime.now(timezone.utc).isoformat()
            try:
                run_capture(video_path, args.duration, args.preview, args.width, args.height)
            except RuntimeError as error:
                print(f"ERROR: {error}", file=sys.stderr)
                return 1
            finished_at = datetime.now(timezone.utc).isoformat()

            if not video_path.is_file() or video_path.stat().st_size == 0:
                print("ERROR: camera produced an empty or missing clip.", file=sys.stderr)
                return 1

            status = input("Accept this clip? [Y/n]: ").strip().lower()
            accepted = status in ("", "y", "yes")
            metadata = {
                "schema_version": 1,
                "sign": label,
                "signer_id": args.signer_id,
                "session_id": args.session_id,
                "repetition": repetition,
                "capture_started_utc": started_at,
                "capture_finished_utc": finished_at,
                "duration_seconds_requested": args.duration,
                "fps": 30,
                "resolution": [args.width, args.height],
                "codec": "h264",
                "video_file": video_path.name,
                "status": "accepted" if accepted else "rejected",
            }
            write_metadata(metadata_path, metadata)
            captured += 1
            print(f"Saved {video_path}")
            print(f"Saved {metadata_path} ({metadata['status']})")

        print(f"Capture complete: {captured} clip(s).")
    except KeyboardInterrupt:
        print("\nCapture stopped. Existing clips and metadata were preserved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


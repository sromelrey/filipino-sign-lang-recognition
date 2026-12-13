#!/usr/bin/env python3
"""Capture labeled sign clips from a Windows webcam for offline training."""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import cv2

SIGNS = {
    "1": "HELLO",
    "2": "GOOD-MORNING",
    "3": "YES",
    "4": "NO",
    "5": "HOW-ARE-YOU",
    "6": "NICE-TO-MEET-YOU",
    "7": "THANK-YOU",
    "8": "K",
    "9": "E",
    "10": "N",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/raw_windows"))
    parser.add_argument("--signer-id", default="signer_001")
    parser.add_argument("--session-id", default="windows_session_001")
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--duration", type=float, default=6.0)
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()
    capture = cv2.VideoCapture(args.camera, cv2.CAP_DSHOW)
    if not capture.isOpened():
        raise SystemExit(f"Could not open camera index {args.camera}")
    capture.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
    for _ in range(args.count):
        print("Choose sign: 1 HELLO, 2 GOOD-MORNING, 3 YES, 4 NO,")
        print("5 HOW-ARE-YOU, 6 NICE-TO-MEET-YOU, 7 THANK-YOU,")
        print("8 K, 9 E, 10 N, or q to quit")
        choice = input("Sign number: ").strip().lower()
        if choice == "q":
            break
        if choice not in SIGNS:
            print("Invalid choice")
            continue
        label = SIGNS[choice]
        repetition = input("Repetition number: ").strip() or "1"
        target = args.output / args.signer_id / args.session_id / label
        target.mkdir(parents=True, exist_ok=True)
        existing = sorted(target.glob("clip_*.mp4"))
        clip_number = len(existing) + 1
        video_path = target / f"clip_{clip_number:03d}.mp4"
        metadata_path = target / f"clip_{clip_number:03d}.json"
        print("Position yourself. Recording in 3...")
        time.sleep(1)
        print("2...")
        time.sleep(1)
        print("1...")
        time.sleep(1)
        writer = cv2.VideoWriter(str(video_path), cv2.VideoWriter_fourcc(*"mp4v"),
                                 args.fps, (width, height))
        start = time.monotonic()
        frames = 0
        while time.monotonic() - start < args.duration:
            ok, frame = capture.read()
            if not ok:
                break
            writer.write(frame)
            cv2.putText(frame, f"RECORDING {label}", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            cv2.imshow("SignPi Windows capture - press Q to stop", frame)
            frames += 1
            if cv2.waitKey(1) & 0xFF == ord("q"):
                writer.release()
                capture.release()
                cv2.destroyAllWindows()
                return 0
        writer.release()
        metadata = {
            "schema_version": 1, "signer_id": args.signer_id,
            "session_id": args.session_id, "sign": label,
            "repetition": repetition, "source": "windows_webcam",
            "video": str(video_path), "width": width, "height": height,
            "fps": args.fps, "duration_seconds": args.duration,
            "captured_at": datetime.now(timezone.utc).isoformat(),
            "accepted": True,
        }
        metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        print(f"Saved {video_path}")
    capture.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Show a live webcam framing check before recording signs."""

from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path

import cv2
import mediapipe as mp


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--task-model", type=Path, default=Path("hand_landmarker.task"))
    parser.add_argument("--window", type=int, default=30)
    parser.add_argument("--required-ratio", type=float, default=0.8)
    parser.add_argument("--margin", type=float, default=0.08)
    args = parser.parse_args()
    if not args.task_model.is_file():
        raise SystemExit(f"Hand model not found: {args.task_model}")
    if args.window <= 0 or not 0 < args.required_ratio <= 1 or not 0 <= args.margin < 0.5:
        parser.error("invalid window, required-ratio, or margin")

    capture = cv2.VideoCapture(args.camera, cv2.CAP_DSHOW)
    if not capture.isOpened():
        raise SystemExit(f"Could not open camera index {args.camera}")
    capture.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    history = deque(maxlen=args.window)
    frame_no = 0
    options = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(args.task_model)),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_hands=2,
    )
    with mp.tasks.vision.HandLandmarker.create_from_options(options) as detector:
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            height, width = frame.shape[:2]
            image = mp.Image(image_format=mp.ImageFormat.SRGB,
                             data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            result = detector.detect_for_video(image, frame_no * 33)
            boxes = []
            for hand in result.hand_landmarks:
                xs = [point.x for point in hand]
                ys = [point.y for point in hand]
                left, right = min(xs), max(xs)
                top, bottom = min(ys), max(ys)
                boxes.append((left, top, right, bottom))
                cv2.rectangle(frame, (int(left * width), int(top * height)),
                              (int(right * width), int(bottom * height)), (0, 220, 0), 2)
            visible = bool(boxes)
            safely_inside = visible and all(
                left >= args.margin and top >= args.margin and
                right <= 1 - args.margin and bottom <= 1 - args.margin
                for left, top, right, bottom in boxes
            )
            history.append(safely_inside)
            ratio = sum(history) / len(history)
            good = len(history) == args.window and ratio >= args.required_ratio
            status = "FRAMING GOOD" if good else "ADJUST CAMERA"
            color = (0, 210, 0) if good else (0, 165, 255)
            cv2.putText(frame, status, (20, 42), cv2.FONT_HERSHEY_SIMPLEX, 1,
                        color, 2)
            cv2.putText(frame, f"Hands: {len(boxes)}  In-frame: {ratio:.0%}",
                        (20, 78), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            cv2.putText(frame, "Keep hands visible. Press Q to quit.", (20, 112),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 220, 0), 2)
            cv2.imshow("Framing check", frame)
            if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q")):
                break
            frame_no += 1
    capture.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

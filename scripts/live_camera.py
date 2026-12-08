#!/usr/bin/env python3
"""Run the three-class recognizer from a local webcam on Windows."""

from __future__ import annotations

import argparse
import time
from collections import deque
from pathlib import Path

import cv2
import joblib
import mediapipe as mp
import numpy as np

from live_replay import OUTPUTS, frame_features, speak


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--model", type=Path, default=Path("models/baseline.joblib"))
    parser.add_argument("--task-model", type=Path, default=Path("hand_landmarker.task"))
    parser.add_argument("--buffer", type=int, default=30)
    parser.add_argument("--threshold", type=float, default=0.65)
    parser.add_argument("--speak", action="store_true")
    parser.add_argument("--only", action="append", default=[],
                        help="Only announce these labels; repeatable")
    args = parser.parse_args()

    model = joblib.load(args.model)
    capture = cv2.VideoCapture(args.camera, cv2.CAP_DSHOW)
    if not capture.isOpened():
        raise SystemExit(f"Could not open camera index {args.camera}")
    options = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(args.task_model)),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_hands=2,
    )
    values = deque(maxlen=args.buffer)
    last_label = None
    last_spoken = 0.0
    frame_no = 0
    with mp.tasks.vision.HandLandmarker.create_from_options(options) as detector:
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            timestamp = int(time.monotonic() * 1000)
            image = mp.Image(image_format=mp.ImageFormat.SRGB,
                             data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            result = detector.detect_for_video(image, timestamp)
            vector = frame_features(result)
            values.append(vector if np.any(vector) else None)
            valid = [item for item in values if item is not None]
            label, confidence = "NO SIGN", 0.0
            if len(valid) == args.buffer:
                features = np.mean(np.vstack(valid), axis=0).reshape(1, -1)
                label = str(model.predict(features)[0])
                probabilities = model.predict_proba(features)[0]
                confidence = float(probabilities[list(model.classes_).index(label)])
                if confidence < args.threshold or (args.only and label not in args.only):
                    label = "UNCERTAIN"
                elif args.speak and (label != last_label or time.monotonic() - last_spoken > 3):
                    english, filipino = OUTPUTS.get(label, (label, label))
                    speak(f"{filipino}. {english}")
                    last_spoken = time.monotonic()
                last_label = label
            english, filipino = OUTPUTS.get(label, (label, label))
            cv2.putText(frame, f"{label} {confidence:.0%}", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 220, 0), 2)
            cv2.putText(frame, f"EN: {english} | FIL: {filipino}", (20, 78),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 220, 0), 2)
            cv2.imshow("SignPi live recognition - press Q to quit", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
            frame_no += 1
    capture.release()
    cv2.destroyAllWindows()
    print(f"Processed frames: {frame_no}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

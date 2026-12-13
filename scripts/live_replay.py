#!/usr/bin/env python3
"""Replay a video through the landmark classifier using a rolling frame buffer."""

from __future__ import annotations

import argparse
import json
import subprocess
from collections import deque
from pathlib import Path

import cv2
import joblib
import mediapipe as mp
import numpy as np

from temporal_features import temporal_sequence_features

OUTPUTS = {
    "HELLO": ("Hi/Hello", "Kumusta"),
    "GOOD-MORNING": ("Good morning", "Magandang umaga"),
    "YES": ("Yes", "Oo"), "NO": ("No", "Hindi"),
    "HOW-ARE-YOU": ("How are you?", "Kumusta ka?"),
    "NICE-TO-MEET-YOU": ("Nice to meet you", "Ikinagagalak kong makilala ka"),
    "THANK-YOU": ("Thank you", "Salamat"),
    "K": ("K", "K"), "E": ("E", "E"), "N": ("N", "N"),
}


def speak(text: str) -> None:
    command = ("Add-Type -AssemblyName System.Speech; "
               "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
               f"$s.Speak({json.dumps(text)})")
    subprocess.run(["powershell.exe", "-NoProfile", "-Command", command], check=False)


def frame_features(result: object) -> np.ndarray:
    values = {"Left": None, "Right": None}
    for hand, handedness in zip(result.hand_landmarks, result.handedness):
        side = handedness[0].category_name
        if side in values and values[side] is None and len(hand) == 21:
            values[side] = [[p.x, p.y, p.z] for p in hand]
    output = []
    for side in ("Left", "Right"):
        output.extend(np.asarray(values[side], dtype=np.float32).reshape(-1).tolist()
                      if values[side] is not None else [0.0] * 63)
    return np.asarray(output, dtype=np.float32)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--model", type=Path, default=Path("models/baseline.joblib"))
    parser.add_argument("--buffer", type=int, default=30)
    parser.add_argument("--min-valid", type=int, default=25)
    parser.add_argument("--threshold", type=float, default=0.65)
    parser.add_argument("--speak", action="store_true")
    args = parser.parse_args()
    if args.buffer <= 0 or args.min_valid <= 0 or args.min_valid > args.buffer:
        parser.error("--min-valid must be positive and no greater than --buffer")
    model = joblib.load(args.model)
    temporal_steps = getattr(model, "temporal_steps_", None)
    capture = cv2.VideoCapture(str(args.video))
    if not capture.isOpened():
        raise SystemExit(f"Could not open video: {args.video}")
    options = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path="hand_landmarker.task"),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_hands=2,
    )
    buffer = deque(maxlen=args.buffer)
    last_label = None
    spoken = False
    frame_no = 0
    with mp.tasks.vision.HandLandmarker.create_from_options(options) as detector:
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            timestamp = frame_no * 1000 // max(1, int(capture.get(cv2.CAP_PROP_FPS) or 30))
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            result = detector.detect_for_video(image, timestamp)
            vector = frame_features(result)
            buffer.append(vector if np.any(vector) else None)
            valid = [item for item in buffer if item is not None]
            if len(valid) >= args.min_valid:
                if temporal_steps is None:
                    features = np.mean(np.vstack(valid), axis=0).reshape(1, -1)
                else:
                    features = temporal_sequence_features(
                        valid, temporal_steps
                    ).reshape(1, -1)
                label = str(model.predict(features)[0])
                probabilities = model.predict_proba(features)[0]
                confidence = float(probabilities[list(model.classes_).index(label)])
                if confidence >= args.threshold:
                    print(f"frame={frame_no} prediction={label} confidence={confidence:.1%}")
                    if label != last_label:
                        spoken = False
                    if args.speak and not spoken:
                        english, filipino = OUTPUTS.get(label, (label, label))
                        speak(f"{filipino}. {english}")
                        spoken = True
                    last_label = label
            frame_no += 1
    capture.release()
    print(f"Processed frames: {frame_no}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

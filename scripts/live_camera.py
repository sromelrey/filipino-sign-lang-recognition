#!/usr/bin/env python3
"""Run the three-class recognizer from a local webcam on Windows."""

from __future__ import annotations

import argparse
import subprocess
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
    parser.add_argument("--speech-language", choices=("filipino", "english", "both"),
                        default="filipino")
    parser.add_argument("--only", action="append", default=[],
                        help="Only announce these labels; repeatable")
    parser.add_argument("--whisper-python", type=Path,
                        default=Path(".venv-whisper/Scripts/python.exe"))
    parser.add_argument("--speech-script", type=Path,
                        default=Path("scripts/speech_to_text_whisper.py"))
    args = parser.parse_args()
    if not args.whisper_python.is_absolute():
        args.whisper_python = Path.cwd() / args.whisper_python
    if not args.speech_script.is_absolute():
        args.speech_script = Path.cwd() / args.speech_script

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
    speech_text = "Press S to speak"
    display_label, display_confidence = "NO SIGN", 0.0
    hold_until = 0.0
    speech_process = None
    sign_paused = False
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
            if speech_process is not None and speech_process.poll() is not None:
                output, _ = speech_process.communicate()
                speech_lines = [line for line in output.splitlines() if line.startswith("TEXT:")]
                if speech_lines:
                    speech_text = speech_lines[-1][5:].strip()
                elif speech_process.returncode != 0:
                    speech_text = f"Speech error ({speech_process.returncode})"
                else:
                    speech_text = "No speech detected"
                hold_until = time.monotonic() + 3.0
                speech_process = None
            if speech_process is not None:
                speech_text = "Listening..."
            label, confidence = display_label, display_confidence
            if not sign_paused and len(valid) == args.buffer and time.monotonic() >= hold_until:
                features = np.mean(np.vstack(valid), axis=0).reshape(1, -1)
                label = str(model.predict(features)[0])
                probabilities = model.predict_proba(features)[0]
                confidence = float(probabilities[list(model.classes_).index(label)])
                if confidence < args.threshold or (args.only and label not in args.only):
                    label = "UNCERTAIN"
                display_label, display_confidence = label, confidence
                if (label != "UNCERTAIN" and args.speak and
                        (label != last_label or time.monotonic() - last_spoken > 3)):
                    english, filipino = OUTPUTS.get(label, (label, label))
                    speech = (filipino if args.speech_language == "filipino" else
                              english if args.speech_language == "english" else
                              f"{filipino}. {english}")
                    speak(speech)
                    last_spoken = time.monotonic()
                    sign_paused = True
                last_label = label
            english, filipino = OUTPUTS.get(display_label, (display_label, display_label))
            cv2.putText(frame, f"{display_label} {display_confidence:.0%}", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 220, 0), 2)
            cv2.putText(frame, f"EN: {english} | FIL: {filipino}", (20, 78),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 220, 0), 2)
            cv2.putText(frame, f"Speech: {speech_text}", (20, 112),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 220, 0), 2)
            if sign_paused:
                cv2.putText(frame, "SIGN PAUSED - press S, then R for next sign", (20, 146),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 180, 255), 2)
            cv2.imshow("SignPi live recognition - press Q to quit", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("r"):
                values.clear()
                display_label, display_confidence = "NO SIGN", 0.0
                last_label = None
                speech_text = "Warming up..."
                hold_until = 0.0
                sign_paused = False
                continue
            if key in (ord("s"), ord("S")):
                if speech_process is None:
                    speech_process = subprocess.Popen(
                        [str(args.whisper_python), str(args.speech_script), "--model", "tiny.en"],
                        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    )
            if key == ord("q"):
                break
            frame_no += 1
    capture.release()
    cv2.destroyAllWindows()
    print(f"Processed frames: {frame_no}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

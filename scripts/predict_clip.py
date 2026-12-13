#!/usr/bin/env python3
"""Predict a sign from an extracted landmark JSON file."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import joblib

from train_baseline import clip_features
from temporal_features import temporal_clip_features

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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("landmarks", type=Path)
    parser.add_argument("--model", type=Path, default=Path("models/baseline.joblib"))
    parser.add_argument("--language", choices=("both", "english", "filipino", "off"), default="both")
    parser.add_argument("--speak", action="store_true")
    args = parser.parse_args()
    model = joblib.load(args.model)
    temporal_steps = getattr(model, "temporal_steps_", None)
    if temporal_steps is None:
        features = clip_features(args.landmarks).reshape(1, -1)
    else:
        features = temporal_clip_features(args.landmarks, temporal_steps).reshape(1, -1)
    label = str(model.predict(features)[0])
    probabilities = model.predict_proba(features)[0]
    classes = list(model.classes_)
    confidence = float(probabilities[classes.index(label)])
    english, filipino = OUTPUTS.get(label, (label, label))
    print(f"Prediction: {label}")
    print(f"Confidence: {confidence:.1%}")
    if args.language in ("both", "english"):
        print(f"English: {english}")
    if args.language in ("both", "filipino"):
        print(f"Filipino: {filipino}")
    if args.speak and args.language != "off":
        speech = f"{filipino}. {english}" if args.language == "both" else (filipino if args.language == "filipino" else english)
        speak(speech)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


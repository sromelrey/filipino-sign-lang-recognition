#!/usr/bin/env python3
"""Train a simple clip-level landmark baseline for pipeline validation."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report


def clip_features(landmark_path: Path) -> np.ndarray:
    data = json.loads(landmark_path.read_text(encoding="utf-8"))
    # Fixed layout: Left hand followed by Right hand, 21 landmarks x XYZ.
    values = {"Left": [], "Right": []}
    for frame in data.get("frames", []):
        current = {"Left": None, "Right": None}
        for hand in frame.get("hands", []):
            side = hand.get("handedness")
            if side in current and current[side] is None and len(hand.get("landmarks", [])) == 21:
                current[side] = hand["landmarks"]
        for side in values:
            if current[side] is not None:
                values[side].append(
                    [[point["x"], point["y"], point["z"]] for point in current[side]]
                )
    feature_values = []
    for side in ("Left", "Right"):
        hands = values[side]
        if hands:
            array = np.asarray(hands, dtype=np.float32)
            feature_values.extend(array.mean(axis=0).reshape(-1).tolist())
        else:
            feature_values.extend([0.0] * (21 * 3))
    return np.asarray(feature_values, dtype=np.float32)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--model-out", type=Path, default=Path("models/baseline.joblib"))
    parser.add_argument("--metrics-out", type=Path, default=Path("models/baseline_metrics.json"))
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    records = manifest.get("clips", [])
    if not records:
        raise SystemExit("No curated clips found in the manifest")

    features = []
    labels = []
    for record in records:
        landmark_path = Path(record["landmarks"])
        features.append(clip_features(landmark_path))
        labels.append(Path(record["source_video"]).parent.name)
    x = np.vstack(features)
    y = np.asarray(labels)

    classifier = RandomForestClassifier(n_estimators=200, random_state=42, class_weight="balanced")
    classifier.fit(x, y)
    predictions = classifier.predict(x)
    accuracy = float(np.mean(predictions == y))
    report = classification_report(y, predictions, output_dict=True, zero_division=0)

    args.model_out.parent.mkdir(parents=True, exist_ok=True)
    args.metrics_out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(classifier, args.model_out)
    metrics = {
        "evaluation_type": "training-set smoke test only",
        "warning": "All current clips come from one signer; do not report this as unseen-signer accuracy.",
        "clips": len(labels),
        "features": int(x.shape[1]),
        "class_counts": dict(sorted(Counter(labels).items())),
        "training_accuracy": accuracy,
        "classification_report": report,
        "model": str(args.model_out),
    }
    args.metrics_out.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(f"Clips: {len(labels)}")
    print(f"Features per clip: {x.shape[1]}")
    print(f"Training accuracy (smoke test only): {accuracy:.1%}")
    print(f"Model: {args.model_out}")
    print(f"Metrics: {args.metrics_out}")
    print("WARNING: collect multiple signers before claiming generalization.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


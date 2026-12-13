#!/usr/bin/env python3
"""Train an ordered temporal landmark model for multi-part sign phrases."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

from temporal_features import temporal_clip_features


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--steps", type=int, default=30)
    parser.add_argument("--model-out", type=Path,
                        default=Path("models/temporal_candidate.joblib"))
    parser.add_argument("--metrics-out", type=Path,
                        default=Path("models/temporal_candidate_metrics.json"))
    args = parser.parse_args()
    if args.steps < 2:
        parser.error("--steps must be at least 2")

    records = json.loads(args.manifest.read_text(encoding="utf-8")).get("clips", [])
    if not records:
        raise SystemExit("No curated clips found in the manifest")
    features = []
    labels = []
    for record in records:
        features.append(temporal_clip_features(Path(record["landmarks"]), args.steps))
        labels.append(Path(record["source_video"]).parent.name)
    x = np.vstack(features)
    y = np.asarray(labels)

    classifier = RandomForestClassifier(
        n_estimators=400, random_state=42, class_weight="balanced_subsample"
    )
    classifier.fit(x, y)
    classifier.temporal_steps_ = args.steps
    predictions = classifier.predict(x)
    accuracy = float(np.mean(predictions == y))

    args.model_out.parent.mkdir(parents=True, exist_ok=True)
    args.metrics_out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(classifier, args.model_out)
    metrics = {
        "evaluation_type": "training-set temporal smoke test only",
        "warning": "All clips come from one signer; do not report as generalization.",
        "clips": len(labels),
        "steps": args.steps,
        "features": int(x.shape[1]),
        "class_counts": dict(sorted(Counter(labels).items())),
        "training_accuracy": accuracy,
        "classification_report": classification_report(
            y, predictions, output_dict=True, zero_division=0
        ),
        "model": str(args.model_out),
    }
    args.metrics_out.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(f"Clips: {len(labels)}")
    print(f"Temporal steps: {args.steps}")
    print(f"Features per clip: {x.shape[1]}")
    print(f"Training accuracy (smoke test only): {accuracy:.1%}")
    print(f"Model: {args.model_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Ordered hand-landmark features for multi-part sign phrases."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np


def frame_vector(frame: dict[str, object]) -> np.ndarray | None:
    values = {"Left": None, "Right": None}
    for hand in frame.get("hands", []):
        side = hand.get("handedness")
        landmarks = hand.get("landmarks", [])
        if side in values and values[side] is None and len(landmarks) == 21:
            values[side] = [
                [point["x"], point["y"], point["z"]] for point in landmarks
            ]
    if all(values[side] is None for side in values):
        return None
    output = []
    for side in ("Left", "Right"):
        if values[side] is None:
            output.extend([0.0] * 63)
        else:
            output.extend(np.asarray(values[side], dtype=np.float32).reshape(-1))
    return np.asarray(output, dtype=np.float32)


def temporal_sequence_features(
    vectors: list[np.ndarray], steps: int = 30
) -> np.ndarray:
    if steps < 2:
        raise ValueError("steps must be at least 2")
    if not vectors:
        raise ValueError("sequence contains no detected hands")
    sequence = np.vstack(vectors)
    source = np.linspace(0.0, 1.0, len(sequence))
    target = np.linspace(0.0, 1.0, steps)
    sampled = np.vstack(
        [np.interp(target, source, sequence[:, column])
         for column in range(sequence.shape[1])]
    ).T.astype(np.float32)
    motion = np.diff(sampled, axis=0)
    return np.concatenate((sampled.reshape(-1), motion.reshape(-1)))


def temporal_clip_features(landmark_path: Path, steps: int = 30) -> np.ndarray:
    data = json.loads(landmark_path.read_text(encoding="utf-8"))
    vectors = []
    for frame in data.get("frames", []):
        vector = frame_vector(frame)
        if vector is not None:
            vectors.append(vector)
    return temporal_sequence_features(vectors, steps)

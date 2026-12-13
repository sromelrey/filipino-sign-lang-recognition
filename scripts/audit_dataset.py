#!/usr/bin/env python3
"""Validate raw SignPi clips and their JSON metadata."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

LABELS = {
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
}
REQUIRED_FIELDS = {
    "schema_version",
    "sign",
    "signer_id",
    "session_id",
    "repetition",
    "fps",
    "resolution",
    "video_file",
    "status",
}


def error(errors: list[str], message: str) -> None:
    errors.append(message)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="dataset root, e.g. data/raw")
    parser.add_argument(
        "--allow-missing-labels",
        action="store_true",
        help="audit a partial batch without requiring every vocabulary label",
    )
    args = parser.parse_args()
    root = args.root
    if not root.is_dir():
        print(f"ERROR: dataset root does not exist: {root}", file=sys.stderr)
        return 2

    errors: list[str] = []
    clips = sorted(root.rglob("*.h264"))
    metadata_files = sorted(root.rglob("*.json"))
    labels = Counter()
    signers = set()
    sessions = set()

    for clip in clips:
        metadata_path = clip.with_suffix(".json")
        if not metadata_path.is_file():
            error(errors, f"missing metadata: {metadata_path}")
            continue
        if clip.stat().st_size == 0:
            error(errors, f"empty video: {clip}")
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            error(errors, f"invalid JSON {metadata_path}: {exc}")
            continue

        missing = REQUIRED_FIELDS - metadata.keys()
        if missing:
            error(errors, f"missing fields in {metadata_path}: {sorted(missing)}")
        label = metadata.get("sign")
        relative_parts = clip.relative_to(root).parts
        parent_label = relative_parts[-2] if len(relative_parts) >= 2 else ""
        if label not in LABELS:
            error(errors, f"unknown label in {metadata_path}: {label!r}")
        if label != parent_label:
            error(errors, f"label/folder mismatch: {metadata_path}")
        if metadata.get("video_file") != clip.name:
            error(errors, f"video_file mismatch: {metadata_path}")
        if metadata.get("status") not in {"accepted", "rejected"}:
            error(errors, f"invalid status in {metadata_path}")
        if isinstance(label, str):
            labels[label] += 1
        signer = metadata.get("signer_id")
        session = metadata.get("session_id")
        if isinstance(signer, str):
            signers.add(signer)
        if isinstance(signer, str) and isinstance(session, str):
            sessions.add((signer, session))

    clip_stems = {path.relative_to(root).with_suffix("") for path in clips}
    metadata_stems = {path.relative_to(root).with_suffix("") for path in metadata_files}
    for orphan in sorted(metadata_stems - clip_stems):
        error(errors, f"metadata has no video: {root / orphan}.json")

    print(f"Dataset root: {root.resolve()}")
    print(f"Videos: {len(clips)}")
    print(f"Metadata files: {len(metadata_files)}")
    print(f"Signers: {', '.join(sorted(signers)) or '(none)'}")
    print(f"Sessions: {len(sessions)}")
    print("Class counts:")
    for label in sorted(LABELS):
        print(f"  {label}: {labels[label]}")

    if errors:
        print(f"\nAUDIT FAILED: {len(errors)} issue(s)")
        for item in errors:
            print(f"- {item}")
        return 1
    missing_labels = LABELS - labels.keys()
    if missing_labels and not args.allow_missing_labels:
        print(f"\nAUDIT FAILED: missing labels: {sorted(missing_labels)}")
        return 1
    if len(clips) != len(metadata_files):
        print("\nAUDIT FAILED: video and metadata counts differ")
        return 1
    print("\nAUDIT PASSED: files and metadata are structurally consistent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


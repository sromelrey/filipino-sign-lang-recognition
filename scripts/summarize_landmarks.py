#!/usr/bin/env python3
"""Print landmark detection coverage from an extraction manifest."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--threshold", type=float, default=0.80)
    args = parser.parse_args()
    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    rows = []
    for item in data.get("clips", []):
        frames = int(item.get("frame_count", 0))
        detected = int(item.get("detected_frames", 0))
        ratio = detected / frames if frames else 0.0
        rows.append((ratio, detected, frames, item["source_video"]))
    for ratio, detected, frames, source in sorted(rows):
        flag = "REVIEW" if ratio < args.threshold else "OK"
        print(f"{flag:6} {ratio:6.1%} ({detected}/{frames}) {source}")
    print(f"\nClips: {len(rows)}")
    print(f"Review threshold: {args.threshold:.0%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


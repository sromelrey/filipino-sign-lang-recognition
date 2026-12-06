#!/usr/bin/env python3
"""Build a curated landmark manifest using a minimum detection ratio."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, default=Path("data/landmarks/training_manifest.json"))
    parser.add_argument("--min-ratio", type=float, default=0.80)
    args = parser.parse_args()
    source = json.loads(args.manifest.read_text(encoding="utf-8"))
    kept = []
    excluded = []
    for item in source.get("clips", []):
        frames = int(item.get("frame_count", 0))
        detected = int(item.get("detected_frames", 0))
        ratio = detected / frames if frames else 0.0
        record = {**item, "detection_ratio": ratio}
        if ratio >= args.min_ratio:
            kept.append(record)
        else:
            excluded.append(record)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = {
        "schema_version": 1,
        "minimum_detection_ratio": args.min_ratio,
        "source_manifest": str(args.manifest),
        "clips": kept,
        "excluded": excluded,
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Kept: {len(kept)}")
    print(f"Excluded: {len(excluded)}")
    print(f"Wrote: {args.output}")
    if excluded:
        print("Excluded clips:")
        for item in excluded:
            print(f"  {item['detection_ratio']:.1%} {item['source_video']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


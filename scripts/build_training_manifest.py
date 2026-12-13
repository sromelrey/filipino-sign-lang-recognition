#!/usr/bin/env python3
"""Build a curated landmark manifest using a minimum detection ratio."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, default=Path("data/landmarks/training_manifest.json"))
    parser.add_argument("--min-ratio", type=float, default=0.80)
    parser.add_argument("--exclude-source", action="append", default=[],
                        help="Exclude clips whose source path contains this text; repeatable")
    args = parser.parse_args()
    kept = []
    excluded = []
    seen_sources = set()
    items = []
    for manifest_path in args.manifest:
        source = json.loads(manifest_path.read_text(encoding="utf-8"))
        items.extend(source.get("clips", []))
    for item in items:
        source_video = str(item.get("source_video", ""))
        if source_video in seen_sources:
            continue
        seen_sources.add(source_video)
        frames = int(item.get("frame_count", 0))
        detected = int(item.get("detected_frames", 0))
        ratio = detected / frames if frames else 0.0
        record = {**item, "detection_ratio": ratio}
        manually_excluded = any(text in source_video for text in args.exclude_source)
        metadata_path = Path(source_video).with_suffix(".json")
        rejected = False
        if metadata_path.is_file():
            try:
                metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
                rejected = (
                    metadata.get("accepted") is False
                    or metadata.get("status") == "rejected"
                )
            except (OSError, json.JSONDecodeError):
                pass
        if ratio >= args.min_ratio and not manually_excluded and not rejected:
            kept.append(record)
        else:
            if manually_excluded:
                record["exclusion_reason"] = "manual source exclusion"
            elif rejected:
                record["exclusion_reason"] = "recording rejected in metadata"
            excluded.append(record)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = {
        "schema_version": 1,
        "minimum_detection_ratio": args.min_ratio,
        "source_manifests": [str(path) for path in args.manifest],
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
            reason = f" ({item['exclusion_reason']})" if item.get("exclusion_reason") else ""
            print(f"  {item['detection_ratio']:.1%} {item['source_video']}{reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


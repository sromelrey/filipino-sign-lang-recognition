#!/usr/bin/env python3
"""Run one Windows-native microphone speech-to-text recognition pass."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--script", type=Path,
                        default=Path(__file__).with_name("speech_to_text_windows.ps1"))
    args = parser.parse_args()
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
         "-File", str(args.script)],
        text=True,
        capture_output=False,
        check=False,
    )
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())

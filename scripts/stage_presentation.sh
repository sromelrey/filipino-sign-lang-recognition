#!/usr/bin/env bash
set -euo pipefail

# Run from the repository root. This stages source/docs plus the files needed
# to run the Windows presentation. Participant recordings, datasets, virtual
# environments, and other generated artifacts remain excluded by .gitignore.

git add .gitignore README.md docs scripts
git add -f hand_landmarker.task models/windows_temporal_candidate.joblib

echo "Staged presentation files. Review with:"
git status --short
echo "Then commit with: git commit -m 'Prepare presentation build'"

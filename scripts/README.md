# Raspberry Pi scripts

## Labeled capture

Run this on the Pi from the repository root:

```bash
cd ~/UCTHESIS
python3 scripts/capture_dataset.py \
  --signer-id signer_001 \
  --session-id session_001 \
  --count 2
```

When running locally on the Pi with an HDMI monitor, add `--preview` to show a
camera window while recording:

```bash
python3 scripts/capture_dataset.py --signer-id signer_001 --session-id session_001 --count 1 --preview
```

The preview is intended for a local HDMI/desktop session. It may not appear in
an SSH-only session without display forwarding.

The first test records two four-second clips. Choose a label, enter the
repetition number, wait for the countdown, and perform the sign. Accept or
reject each clip. Press `q` at the label prompt or `Ctrl+C` between recordings
to stop without deleting existing data.

Output is stored under `data/raw/`, which is excluded from Git:

```text
data/raw/signer_001/session_001/HELLO/clip_001.h264
data/raw/signer_001/session_001/HELLO/clip_001.json
```

Use anonymous signer IDs only. Do not use participant names.

## Dataset audit

From the repository root on Windows, run:

```powershell
py scripts/audit_dataset.py data/raw
```

The audit checks video/metadata pairs, labels, filenames, statuses, non-empty
files, and coverage of all ten classes. It does not decode video yet; decoding
and landmark extraction are separate Phase 4 steps.


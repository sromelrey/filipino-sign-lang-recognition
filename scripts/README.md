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

## Landmark extraction

Download the MediaPipe hand model in the repository root:

```powershell
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task' -OutFile hand_landmarker.task
```

Then run extraction in WSL:

```powershell
wsl /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/.venv-wsl/bin/python /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/scripts/extract_landmarks.py /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/data/raw --model /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/hand_landmarker.task --output /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/data/landmarks
```

Summarize detection coverage:

```powershell
wsl /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/.venv-wsl/bin/python /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/scripts/summarize_landmarks.py /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/data/landmarks/manifest.json
```

Build a curated manifest without deleting low-quality raw data:

```powershell
wsl /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/.venv-wsl/bin/python /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/scripts/build_training_manifest.py /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/data/landmarks/manifest.json --output /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/data/landmarks/training_manifest.json
```

Train the first smoke-test baseline:

```powershell
wsl /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/.venv-wsl/bin/python /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/scripts/train_baseline.py /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/data/landmarks/training_manifest.json
```

Predict a saved landmark clip and print bilingual output:

```powershell
wsl /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/.venv-wsl/bin/python /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/scripts/predict_clip.py /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/data/landmarks/signer_001/session_001/HELLO/clip_001.json --model /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/models/baseline.joblib --speak
```

This is a recorded-clip end-to-end smoke test, not live recognition.


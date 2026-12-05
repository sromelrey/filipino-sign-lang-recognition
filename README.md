# Raspberry Pi Sign-Language Recognition

This repository will contain the data-capture, preprocessing, training, and
live-inference software for the thesis project.

Development is currently in **Phase 0: scope and hardware discovery**. Project
state is tracked in [`docs/PROJECT_MEMORY.md`](docs/PROJECT_MEMORY.md), and work
history is recorded in [`docs/WORKLOG.md`](docs/WORKLOG.md).

## First Raspberry Pi diagnostic

After this repository has been copied or cloned onto the Raspberry Pi, run:

```bash
cd ~/ucthesis
chmod +x scripts/pi_diagnostics.sh
./scripts/pi_diagnostics.sh | tee pi-diagnostics.txt
```

Return the complete terminal output to the developer. The generated
`pi-diagnostics.txt` is intentionally ignored by Git because it describes the
local machine.

The diagnostic is read-only. It does not install packages, change Raspberry Pi
settings, access recordings, or expose passwords and keys.

## Phase 2 labeled capture

After the diagnostic and camera smoke test have passed, run the first two-clip
capture test on the Pi:

```bash
cd ~/UCTHESIS
python3 scripts/capture_dataset.py \
  --signer-id signer_001 \
  --session-id session_001 \
  --count 2
```

Choose a sign from the menu, enter its repetition number, perform it during the
recording, and accept or reject the clip. Return the complete terminal output.

## Phase 3 dataset audit

After transferring the captured data to Windows, run this from the repository
root:

```powershell
py scripts/audit_dataset.py data/raw
```

## Data safety

Captured videos, participant data, generated datasets, trained models, and
credentials must not be committed to this repository. The `.gitignore` file
excludes their standard locations and file types.


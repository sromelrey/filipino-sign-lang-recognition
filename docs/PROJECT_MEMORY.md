# Project Memory: Raspberry Pi Sign-Language Recognition

> Purpose: durable context for future LLM sessions. Keep this file concise and
> current. Historical detail belongs in `WORKLOG.md`.

Last updated: 2026-12-01 (Asia/Manila)

## Current objective

Develop a Raspberry Pi system that captures sign-language performances, builds
a labeled dataset, trains a recognition model, and performs live offline
recognition through a camera.

Phase 1 camera validation was completed on **2026-12-02**. The immediate
objective is to resolve the remaining Phase 0 scope questions before building
the Phase 2 capture application.

## Working agreement

- The assistant owns application development, repository changes, tests,
  documentation, and exact command preparation.
- The user owns physical hardware actions, participant recording, and running
  Raspberry Pi commands supplied by the assistant.
- The user returns complete terminal output and errors so the assistant can
  diagnose and continue.
- No credentials or participant-identifying information are stored in this
  repository.

## Confirmed environment

- Raspberry Pi SSH username: `signuser`
- Raspberry Pi hostname: `signpi`
- Expected local-network SSH target: `signuser@signpi.local`
- SSH connectivity: confirmed by the user on 2026-12-01
- Board: Raspberry Pi Zero W Rev 1.1 (`armv6l`, one CPU core)
- Usable memory reported by the OS: 426 MiB
- OS: Raspbian GNU/Linux 13 (trixie), 32-bit ARM
- Kernel: Linux 6.18.60+rpt-rpi-v6
- Camera sensor: IMX219, detected successfully by `rpicam-hello`
- Camera modes include 1640x1232, 1920x1080, and 3280x2464
- Picamera2 0.3.39 and rpicam-apps 1.15.0 are installed
- NumPy 2.2.4 is installed
- OpenCV, MediaPipe, and TFLite Runtime are not installed
- No PCIe AI accelerator was detected
- Storage: approximately 51 GiB free during diagnostics
- Thermal/power state: 37.9 C and `throttled=0x0` during diagnostics
- Windows training computer: Intel Core i5-12500H (12 cores/16 logical
  processors), 15.7 GiB RAM, Intel Iris Xe, and NVIDIA GeForce RTX 3050 Laptop
  GPU with approximately 4 GiB dedicated VRAM

## Provisional MVP

Status: **Unconfirmed**

- Target language: Filipino Sign Language (FSL)
- Vocabulary: 10 isolated signs
- Input: short RGB video clips from a Raspberry Pi camera or USB webcam
- Operation: offline on the Raspberry Pi
- Output: predicted sign, confidence score, and a no-sign/uncertain state
- Recognition unit: one isolated sign at a time, not continuous sentences
- Initial capture target: 1280 x 720 at 30 FPS

These are planning assumptions only. The user must confirm or replace them.

## Planned architecture

1. Camera input through Picamera2 for a CSI camera or OpenCV/V4L2 for USB.
2. Labeled video and JSON metadata written by a capture application.
3. Hand landmarks, plus pose landmarks when body-relative motion requires them.
4. Fixed-length temporal feature sequences for dynamic signs.
5. Landmark extraction and model training on the Windows development computer;
   the Pi Zero W does not have enough compute or memory for that workload.
6. The Pi Zero W acts as the capture endpoint. Live on-device inference remains
   an evaluation item and will require a very small model or newer Pi hardware.

Architecture status: **Provisional until hardware and sign set are confirmed.**

## Phase tracker

| Phase | Goal | Status | Exit evidence |
|---|---|---|---|
| 0. Scope and hardware | Confirm equipment, language, sign set, and success criteria | In progress | All open Phase 0 questions answered |
| 1. Camera validation | Reliably preview and record usable video | Complete | Second 10-second 720p30 clip decoded; hands and upper body visible |
| 2. Capture application | Save labeled clips and metadata without overwriting data | Not started | At least 20 successful test clips across restart |
| 3. Pilot dataset | Collect balanced recordings from multiple consenting signers | Not started | Dataset audit passes and signer groups are documented anonymously |
| 4. Preprocessing | Produce quality-checked temporal landmark sequences | Not started | Processing report and model-ready dataset manifest |
| 5. Model baseline | Train and evaluate without signer leakage | Not started | Reproducible metrics, confusion matrix, and exported model |
| 6. Live recognition | Run stable predictions on the Raspberry Pi | Not started | Measured FPS, latency, and live test results |
| 7. Formal evaluation | Evaluate accuracy and robustness for the thesis | Not started | Final experiment tables and failure analysis |
| 8. Packaging | Make installation and demonstration reproducible | Not started | Clean-install test and complete demo procedure |

## Phase goals and gates

### Phase 0: Scope and hardware

Goal: define a small, testable MVP and eliminate hardware uncertainty.

Required decisions:

- Raspberry Pi model and RAM
- Raspberry Pi OS version and architecture
- CSI camera model or USB webcam model
- Target sign language
- Initial sign vocabulary
- Static, dynamic, or mixed sign set
- Availability and specifications of a separate training computer
- Whether evaluation must generalize to previously unseen signers

Exit gate: all decisions above are recorded and the provisional architecture is
adjusted if necessary.

### Phase 1: Camera validation

Goal: establish reliable camera capture before application development depends
on it.

Exit gate: camera preview works, a 10-second video is playable, hands and upper
body are visible, and the tested resolution and frame rate are recorded.

### Phase 2: Capture application

Goal: record reproducible labeled clips with signer, session, sign, repetition,
and camera metadata.

Exit gate: at least 20 clips can be captured, the application can restart and
resume, existing data is not overwritten, and invalid input is rejected.

### Phase 3: Pilot dataset

Goal: collect an initial balanced dataset suitable for pipeline testing.

Provisional target: 10 signs, 3-5 signers, and 20-30 clips per sign per signer.

Exit gate: videos and metadata pass an automated audit. Training, validation,
and testing remain separated by signer.

### Phase 4: Preprocessing

Goal: transform videos into normalized temporal landmark sequences and identify
poor-quality samples.

Exit gate: the pilot dataset produces a model-ready manifest and a report of
missing detections, rejected clips, sequence lengths, and class balance.

### Phase 5: Model baseline

Goal: establish a reproducible signer-independent baseline.

Metrics: accuracy, macro precision/recall/F1, per-class results, and confusion
matrix. An 80% accuracy target is provisional and is not a guaranteed result.

Exit gate: a reproducible training run produces test metrics and an exported
edge model.

### Phase 6: Live recognition

Goal: integrate the camera, preprocessing, temporal smoothing, confidence
thresholding, and model inference on the Raspberry Pi.

Provisional performance target: at least 10 processed FPS and less than 250 ms
prediction latency.

Exit gate: a sustained live test records FPS, latency, prediction behavior, and
failure cases.

### Phase 7: Formal evaluation

Goal: produce defensible thesis evidence across signers and operating
conditions.

Exit gate: planned experiments are complete and results include accuracy,
latency, robustness, limitations, and failure analysis.

### Phase 8: Packaging

Goal: make the system reproducible and demonstration-ready.

Exit gate: setup, capture, preprocessing, training, evaluation, and live demo
instructions succeed from a clean environment.

## Data and evaluation rules

- Obtain informed consent before recording participants.
- Use anonymous signer identifiers in filenames and metadata.
- Never place clips from one signer in both training and test sets.
- Preserve original videos so preprocessing can be repeated.
- Record rejected or retaken samples without silently replacing history.
- Track lighting, background, distance, handedness, and session where practical.
- Report signer-independent results; do not rely only on frame-level accuracy.
- Use bright, even front lighting and neutral, non-fluorescent clothing during
  collection. The validated camera becomes noisy and green-tinted in low light,
  and bright fluorescent clothing can bias exposure away from the hands.

## Open questions

1. Is the target language FSL? If not, which language?
2. What are the initial 10 signs?
3. Are the selected signs static, dynamic, or mixed?
4. Must the final system recognize signers who were not in the training set?
5. Is upgrading to a Pi 4 or Pi 5 possible if live inference is not practical
   on the Pi Zero W?

## Next action

Confirm the target sign language, initial sign vocabulary, static/dynamic mix,
unseen-signer requirement, and whether a future Pi upgrade is possible. Then
close Phase 0 and implement the Phase 2 labeled capture application.


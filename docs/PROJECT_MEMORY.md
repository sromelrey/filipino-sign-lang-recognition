# Project Memory: Raspberry Pi Sign-Language Recognition

> Purpose: durable context for future LLM sessions. Keep this file concise and
> current. Historical detail belongs in `WORKLOG.md`.

Last updated: 2026-12-12 (Asia/Manila)

## Current objective

Develop a system in which a Raspberry Pi captures FSL performances, a Windows
application recognizes isolated signs, displays the recognized text, and reads
that text aloud using offline text-to-speech.

Phases 0 and 1 were completed on **2026-12-02**. The immediate objective is to
build the Phase 2 labeled capture application.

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

## MVP scope

Status: **Confirmed for application development; human FSL validation remains
a dataset-collection prerequisite**

- Target language: Filipino Sign Language (FSL), confirmed 2026-12-02
- Vocabulary: 10 isolated signs, approved by the user on 2026-12-02
- Input: short RGB video clips from a Raspberry Pi camera or USB webcam
- Operation: offline over the local network; no cloud dependency
- Output: bilingual English/Filipino text, confidence score,
  no-sign/uncertain state, and offline bilingual text-to-speech
- Default speech behavior: speak Filipino then English; the application will
  also provide Filipino-only, English-only, and speech-off modes
- Recognition unit: one isolated sign at a time, not continuous sentences
- Initial capture target: 1280 x 720 at 30 FPS
- Evaluation must include previously unseen signers
- The original research assumed that the Raspberry Pi Zero W could perform the
  complete recognition pipeline independently. Development diagnostics showed
  that its single-core ARMv6 processor and 426 MiB usable memory are not
  sufficient for the selected feature-extraction and recognition stack.
- The current feasibility prototype therefore uses the Pi Zero W as the camera
  endpoint and a Windows laptop for feature extraction, model inference, UI,
  and speech.
- A Raspberry Pi 5 is the intended stronger deployment target, but acquisition
  and on-device performance validation are still pending. Do not claim that the
  current software has been demonstrated on a Raspberry Pi 5.

### Approved initial gloss vocabulary and output mapping

| Model gloss | English output | Filipino output |
|---|---|---|
| HELLO | Hello | Kumusta |
| THANK-YOU | Thank you | Salamat |
| YES | Yes | Oo |
| NO | No | Hindi |
| HELP | Help | Tulong |
| EAT | Eat | Kain |
| WATER | Water | Tubig |
| TOILET | Toilet | Banyo |
| GOOD | Good | Mabuti |
| BAD | Bad | Masama |

These labels are semantic glosses, not claims that FSL maps word-for-word to
English. `WATER` replaces the ambiguous `DRINK/WATER` proposal so one model
class represents one intended concept. Before recording the dataset, each
selected sign and regional variant must be validated with a Deaf-produced FSL
reference or qualified FSL signer.

## Planned architecture

1. The Pi Zero W and IMX219 camera capture labeled training clips and later
   provide frames or short sequences over the local network. This split
   architecture is the implemented feasibility prototype, not the originally
   proposed standalone deployment.
2. The capture application writes video plus anonymous JSON metadata.
3. The Windows computer extracts hand, pose, and necessary face/non-manual
   features and trains a temporal classifier.
4. The Windows application performs live inference, rejects uncertain input,
   displays English and Filipino text, and sends the selected language to an
   offline TTS engine.
5. The Pi Zero W remains the prototype camera endpoint because it cannot
   practically host the selected full recognition stack.
6. Windows audio is the baseline. Optional later work can pair a Bluetooth
   speaker with the Pi and send only recognized text to the Pi for lightweight
   local TTS, subject to voice-quality and language-support testing.
7. The intended next hardware iteration is to deploy and benchmark as much of
   the pipeline as practical on a Raspberry Pi 5 after that device is obtained.
   Its achievable FPS, latency, thermals, and model compatibility are
   unconfirmed until measured.

Architecture status: **Pi Zero W plus Windows laptop feasibility prototype is
confirmed. Raspberry Pi 5 standalone or reduced-laptop deployment remains a
planned, untested future iteration.**

### Architecture evolution and thesis interpretation

The initial research design overestimated the processing capability of the
Raspberry Pi Zero W. Hardware diagnostics during development provided evidence
that the chosen computer-vision feature extraction and recognition workload
requires a stronger processor and substantially more memory. Rather than
abandoning the study, the prototype separated responsibilities: the Pi Zero W
handles camera capture, while the Windows laptop performs the computationally
intensive stages. This prototype demonstrates the feasibility of the complete
workflow and identifies the minimum hardware constraint that must be addressed
in the next iteration. A Raspberry Pi 5 is the proposed target for that
iteration, but no Raspberry Pi 5 performance claim may be made before testing.

## Phase tracker

| Phase | Goal | Status | Exit evidence |
|---|---|---|---|
| 0. Scope and hardware | Confirm equipment, language, sign set, and success criteria | Complete | Hardware, vocabulary, evaluation, deployment, and output scope recorded |
| 1. Camera validation | Reliably preview and record usable video | Complete | Second 10-second 720p30 clip decoded; hands and upper body visible |
| 2. Capture application | Save labeled clips and metadata without overwriting data | Complete | Windows contains 20 videos and 20 matching JSON files; restart test passed |
| 3. Pilot dataset | Audit and prepare recordings before landmark extraction | In progress - structural audit passed | Final participant data, FSL validation, and signer separation remain |
| 4. Preprocessing | Produce quality-checked temporal landmark sequences | In progress - quality review passed for replacements | Curate usable clips and prepare baseline representation |
| 5. Model baseline | Train and evaluate without signer leakage | Smoke test passed; signer-independent evaluation pending | Reproducible held-out metrics, confusion matrix, and exported model |
| 6. Live recognition and output | Run stable Windows predictions from Pi camera input, then display and speak text | Not started | Measured FPS/latency plus verified text and speech output |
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

Status: **Complete on 2026-12-05.** The Pi produced 20 clips and 20 matching
metadata files; Windows verified 20 `.h264` and 20 `.json` files. The restart
test created `clip_002` without overwriting `clip_001`.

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

Goal: integrate Pi camera input with Windows preprocessing, temporal smoothing,
confidence thresholding, model inference, text display, and offline TTS.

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

## Prerequisites before Phase 3 participant collection

1. Which qualified Deaf FSL signer, teacher, interpreter, or Deaf-led
   organization can validate the performed variants before participant
   recording? Until identified, use the Benilde FSL Signbank as the initial
   reference and do not call the sign variants finally validated.

## Next action

Build the Windows preprocessing environment and extract landmarks from the 20
audited test clips. These clips validate the pipeline only; they are not final
participant training data because there is one signer and FSL variant validation
is still pending. Extraction completed. The quality report found 17/20 clips at
or above 80% coverage and three below threshold: `NO/clip_001` (9.1%),
`HELP/clip_001` (50.0%), and `YES/clip_001` (75.5%). The selected replacements
`HELP/clip_005`, `NO/clip_005`, and `YES/clip_005` each achieved 100% detection
coverage. Older low-coverage clips remain in raw history but must be excluded
from modeling.
These 20 clips are software-test data, not final validated FSL participant
data.

Update 2026-12-07: HELLO augmentation produced a curated manifest with 25
kept clips and 11 excluded low-coverage clips. The baseline retrained with 25
clips and 126 features per clip; 100% is training smoke-test accuracy from one
signer, not generalization. Next action: predict a good HELLO clip with the
updated model, then collect signer-independent data. Recorded prediction of
`HELLO/clip_010` correctly returned HELLO at 73% confidence with English and
Filipino output and speech. Next action: test several other good clips, then
begin the live-recognition prototype. Recorded prediction of `NO/clip_009`
correctly returned NO at 69.5% confidence with bilingual output and speech.
The recorded path has now been checked on HELLO, THANK-YOU, YES, and NO.
Next action: implement the replay/live recognition prototype.

Update 2026-12-07: User clarified that previously labeled HELP clips contain
random hand counting rather than the HELP sign. They must not be used as HELP
training data. The manifest builder now supports repeatable `--exclude-source`
filters; exclude the existing HELP source paths until genuine HELP recordings
are transferred.

Update 2026-12-07: User clarified that BAD, EAT, GOOD, THANK-YOU, WATER, and
TOILET recordings were also random gestures. The current valid pilot vocabulary
is therefore HELLO, YES, and NO only. The curated manifest contains 14 clips
for these three classes and the baseline retrained successfully. The other
seven classes remain planned but have no valid training data yet.

Update 2026-12-07: Added `scripts/live_replay.py`, a first Phase 6 replay
prototype using frame-by-frame MediaPipe detection, a rolling feature buffer,
confidence thresholding, and optional Windows speech. It is not yet Pi network
streaming or a GUI. The first replay processed 109 frames and stabilized on
HELLO at roughly 70-77% confidence; the initial low-buffer false NO output led
to increasing the default minimum valid-frame warm-up to 30 frames.
Replay testing then showed NO stable to 90.5%, HELLO stable above 70%, and YES
unstable at 55-58% before changing to HELLO. The live prototype default
confidence threshold is therefore 65%, suppressing uncertain YES results until
more genuine YES examples are collected.

## Phase 6 implementation plan

1. Replay stability: rolling buffer, confidence threshold, and uncertain state.
2. Windows camera input using the existing classifier.
3. Pi local-network stream using the same Windows inference path.
4. Live UI with preview, bilingual text, confidence, and status.
5. Speech cooldown so stable signs are not repeated continuously.
6. Separate Windows microphone speech-to-text extension.
7. FPS, latency, no-sign, uncertain-case, and limitation testing.

Current gate: replay stability is working; steps 2-7 are not complete.

Update 2026-12-07: Added `scripts/live_camera.py` for local webcam input. It
reuses the classifier, 30-frame buffer, 65% threshold, bilingual overlay, and
optional speech. WSL syntax compilation passed; Windows camera runtime test is
pending because the webcam must be accessed from a Windows Python environment.

Update 2026-12-08: Added `scripts/capture_windows.py`, which records labeled
HELLO/YES/NO MP4 clips from a Windows webcam with countdown and metadata. The
script compiles successfully in `.venv-windows`. This is an offline data
collection option while the Pi is unavailable; extraction support for MP4
curation is the next integration task.

Update 2026-12-08: Added Windows-native speech-to-text prototype
(`scripts/speech_to_text_windows.py` and `.ps1`) using the default microphone
and System.Speech. It performs one 8-second recognition pass and reports text
and confidence; continuous two-way UI integration remains pending.

Update 2026-12-08: The Python 3.12 `.venv-whisper` environment works with
`faster-whisper`, `sounddevice`, and PyAV 13.1.0. A five-second microphone test
correctly transcribed `Yes. No.` locally. Next action: integrate Whisper input
with the live sign-recognition interface.

Update 2026-12-12: Added a constrained speech vocabulary and intent-matching
design. Whisper transcripts will be normalized to approved canonical phrases
and intents; low-confidence or unmatched speech maps to `PLEASE_REPEAT`. This
reduces transcription errors and makes two-way communication measurable and
reproducible. The final sign-language target (FSL versus ASL) must still be
confirmed before final recordings.


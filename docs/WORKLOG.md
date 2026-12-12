# Development Worklog

> Chronological, append-only memory for LLM sessions. Do not store secrets or
> participant-identifying information here.

## 2026-12-07 (Asia/Manila) - Phase 6 implementation plan

- Defined the live-app sequence: replay stability, Windows camera input, Pi
  network stream, UI, speech cooldown, speech-to-text, and performance tests.
- Current gate is replay stability; camera streaming and GUI are not complete.

Implementation plan recorded for Phase 6; future work must satisfy each gate
in order and retain the replay prototype as a regression test.

## 2026-12-07 (Asia/Manila) - Windows camera input prototype

- Added `scripts/live_camera.py` with webcam capture, MediaPipe detection,
  rolling buffer, confidence threshold, bilingual overlay, and optional speech.
- Python syntax compilation passed in WSL.
- Runtime test is pending in Windows because WSL does not automatically expose
  the laptop webcam.

## 2026-12-08 (Asia/Manila) - Windows capture fallback

- Added `scripts/capture_windows.py` for labeled HELLO/YES/NO webcam clips,
  countdown, MP4 output, and JSON metadata.
- The script compiles successfully in `.venv-windows`.
- Next action: integrate MP4 files with landmark extraction and curation.

## 2026-12-08 (Asia/Manila) - Windows speech-to-text prototype

- Added a one-pass Windows-native microphone recognizer using System.Speech.
- Python wrapper syntax compiled successfully in `.venv-windows`.
- Continuous two-way UI integration remains future work.

## 2026-12-07 (Asia/Manila) - HELLO augmentation and retraining

- Curated manifest kept 25 clips and excluded 11 low-coverage clips.
- Baseline retraining completed with 25 clips and 126 features per clip.
- Training smoke-test accuracy was 100.0%; this is not signer-independent
  evaluation because all clips are from one signer.
- Next action: predict a good HELLO clip using the updated model.

## 2026-12-07 (Asia/Manila) - Recorded HELLO prediction

- `predict_clip.py` evaluated `HELLO/clip_010.json` with the retrained model.
- Result: `Prediction: HELLO`, confidence `73.0%`, English `Hello`, Filipino
  `Kumusta`; speech output was requested with `--speak`.
- This validates the recorded prediction path for this clip only; it is not a
  signer-independent accuracy result.

## 2026-12-07 (Asia/Manila) - Recorded NO prediction

- Landmark quality for `NO/clip_009` was 92.7% (102/110 frames).
- The updated model predicted `NO` at 69.5% confidence and produced English and
  Filipino output with speech requested.
- Recorded predictions have now been checked for HELLO, THANK-YOU, YES, and NO.
- Next action: implement the replay/live recognition prototype.

## 2026-12-07 (Asia/Manila) - Corrected mislabeled HELP data

- User clarified that existing HELP-labeled clips were random hand counting,
  not the HELP sign.
- Added `--exclude-source` to `build_training_manifest.py` so mislabeled raw
  clips remain preserved but are excluded from training.
- Genuine HELP recordings should be transferred and quality-checked before
  reintroducing the HELP class.

## 2026-12-07 (Asia/Manila) - Restricted pilot to valid signs

- User clarified that BAD, EAT, GOOD, THANK-YOU, WATER, and TOILET clips were
  random gestures and must not be used as labels.
- Training was restricted to HELLO, YES, and NO using source exclusions.
- Baseline retraining completed with 14 clips and 126 features per clip;
  training smoke-test accuracy was 100.0%.
- The remaining seven planned classes require genuine recordings later.

## Entry format

Each material session should append an entry containing:

- Date/time in Asia/Manila
- Objective
- Work completed
- Commands given to the user, when applicable
- Evidence or verification
- Decisions made
- Blockers or unresolved questions
- Exact next action

---

## 2026-12-01 - Project memory initialized

### Objective

Create persistent plan and activity records so future LLM sessions can recover
the project state without relying on chat history.

### Work completed

- Added repository-level agent instructions in `AGENTS.md`.
- Added the current source of truth in `docs/PROJECT_MEMORY.md`.
- Added this append-only development worklog.
- Recorded the eight-phase development plan and the assistant/user working
  agreement.

### Evidence

- The repository was inspected before creation and contained only `.git`.
- No implementation or hardware validation existed at initialization.

### Decisions

- Phase 0 is the only active phase.
- FSL, 10 isolated signs, offline inference, and 720p30 capture are provisional
  assumptions, not confirmed requirements.
- A phase is complete only when its exit evidence is recorded.

### Commands given to the user

None in this entry.

### Unresolved

- Raspberry Pi and camera hardware are unknown.
- Operating system details are unknown.
- Target language and initial vocabulary are unconfirmed.
- Training computer availability is unknown.

### Next action

Ask the user for the Phase 0 hardware and scope answers, then update
`PROJECT_MEMORY.md` before beginning camera diagnostics.

---

## 2026-12-01 - Phase 0 diagnostic prepared

### Objective

Start development by making Raspberry Pi hardware and software discovery
repeatable and safe.

### Work completed

- Added the initial repository README and data-safety guidance.
- Added `.gitignore` rules for credentials, participant recordings, datasets,
  model artifacts, and local diagnostic output.
- Added `scripts/pi_diagnostics.sh`, a read-only environment report.
- Updated project memory with the new next action.

### Evidence

- The repository had no remote configured when the diagnostic was prepared.
- The script does not install packages or change device configuration.
- `git diff --check` passed after file creation.
- Bash was not available in the Windows development environment, so the final
  `bash -n` syntax check will run on the Raspberry Pi before execution.

### Decisions

- Hardware detection will precede package installation and camera application
  development.
- The diagnostic omits IP addresses, MAC addresses, device serial numbers,
  credentials, and user files.

### Commands to run on the Raspberry Pi

```bash
cd ~/ucthesis
chmod +x scripts/pi_diagnostics.sh
./scripts/pi_diagnostics.sh | tee pi-diagnostics.txt
```

### Unresolved

- The repository still needs to be transferred to the Raspberry Pi.
- Hardware and operating-system results have not yet been received.
- The target sign language, vocabulary, and training computer remain
  unconfirmed.

### Next action

Transfer the repository to the Raspberry Pi, run `bash -n` and then the
diagnostic, and return its complete output.

---

## 2026-12-01 - Raspberry Pi SSH identity confirmed

### Objective

Identify the Raspberry Pi SSH destination needed to transfer and test the
project.

### Evidence received from the user

- `whoami` returned `signuser`.
- `hostname` returned `signpi`.
- The shell prompt showed a successful interactive SSH session.

### Decisions

- Use `signuser@signpi.local` as the expected local-network SSH target.
- Transfer the Windows repository to `~/UCTHESIS` on the Pi for the initial
  diagnostic. No password or key is recorded.

### Next action

Exit the SSH session, copy the repository with `scp`, reconnect, run the Bash
syntax check, and execute the diagnostic.

### Transfer troubleshooting update

- The user's PowerShell session reported `scp` as an unrecognized command.
- Inspection confirmed `C:\Windows\System32\OpenSSH\scp.exe` exists; Git for
  Windows also provides `C:\Program Files\Git\usr\bin\scp.exe`.
- Use the explicit Windows OpenSSH executable path, because the user's current
  `PATH` does not expose `scp` by command name.

### Transfer result

- The Pi resolved as `signpi.local` at the same address already represented in
  the user's SSH known-hosts file.
- The first password attempt was rejected; the next attempt authenticated.
- SCP reported successful transfer of the repository metadata, memory files,
  README, and ignore file.
- The pasted output ended on `pi_diagnostics.sh` before showing its completion
  percentage, so the script must be verified on the Pi before execution.

---

## 2026-12-01 - Pi diagnostic completed

### Objective

Confirm the Raspberry Pi hardware, OS, camera, and installed vision stack.

### Evidence received from the user

- `bash -n scripts/pi_diagnostics.sh` passed.
- Board: Raspberry Pi Zero W Rev 1.1, ARMv6, one core, 426 MiB usable RAM.
- OS: Raspbian 13 trixie with Linux 6.18.60+rpt-rpi-v6.
- IMX219 camera was detected by rpicam-apps with supported capture modes.
- Picamera2 0.3.39, rpicam-apps 1.15.0, and NumPy 2.2.4 are installed.
- OpenCV, MediaPipe, and TFLite Runtime are not installed.
- Approximately 51 GiB storage was free; temperature was 37.9 C; no
  throttling was reported.
- No PCIe AI accelerator was detected.

### Decisions

- Use the Pi Zero W as the initial camera and capture endpoint.
- Run landmark extraction and model training on the Windows computer.
- Treat live inference on the Pi Zero W as a constrained feasibility target;
  a very small model or newer Pi may be required.
- Phase 1 is now in progress because the camera is detected but a recorded clip
  has not yet been inspected.

### Work completed

- Added `scripts/camera_smoke_test.sh` for a headless 10-second 720p30 H.264
  recording.
- Updated project memory with confirmed hardware and architecture decisions.

### User-command note

The user entered a PowerShell `$env:Path` command inside the Pi's Bash shell,
which produced `-bash: :Path: command not found`. This was harmless and did not
change the Pi.

### Next action

Run the 720p30 smoke test, confirm the output file is non-empty, transfer it to
Windows, and visually inspect framing and image quality.

### Camera smoke-test result

- `camera-test-720p30.h264` transferred successfully from the Pi to Windows.
- File size: 11,951,304 bytes (approximately 11.4 MiB).
- VLC decoded the raw H.264 stream successfully and extracted frames 1, 76,
  and 151 at 1280x720.
- The camera and encoding pipeline therefore work at the requested resolution.
- The quality gate failed: frames were severely underlit, visibly noisy, and
  had a strong green cast.
- Framing failed: the hand was very close to the camera, was partially cropped,
  and the head, shoulders, torso, elbows, and second-hand signing area were not
  visible.

### Camera-test decision

Phase 1 remains in progress. Repeat the same recording with bright, even front
lighting, a stable camera, a plain background, and full upper-body framing.

---

## 2026-12-01 - Progress checkpoint and pause

### Reason

The user asked to save progress and perform the second camera test later.

### Saved state

- Raspberry Pi diagnostics are complete.
- The Pi Zero W and IMX219 camera are detected and functional.
- The first 720p30 recording transferred and decoded successfully.
- The first recording failed only the lighting and framing quality gate.
- Phase 1 remains incomplete and is paused pending a second recording.

### Exact resume point

Record `camera-test-720p30-v2.h264` with bright front lighting, a stable camera,
a plain background, and full upper-body/two-hand framing. Transfer the file to
the Windows repository and inspect representative frames before changing the
Phase 1 status.

---

## 2026-12-02 - Phase 1 resumed

### Objective

Resume camera validation at the saved checkpoint.

### Planned action

Power on the Pi, connect from Windows PowerShell, record the second 720p30 test
with corrected lighting and full upper-body framing, transfer it to Windows,
and inspect it before deciding whether Phase 1 passes.

---

## 2026-12-02 - Phase 1 camera validation completed

### Evidence

- `camera-test-720p30-v2.h264` transferred successfully to Windows.
- File size: 11,964,230 bytes.
- VLC decoded the clip without error and extracted representative frames 1,
  51, 101, and 151 at 1280x720.
- The signer, upper torso, face, and both hands were visible throughout the
  inspected frames.
- The hands remained within the frame and individual finger shapes were
  distinguishable.

### Quality observations

- Brightness and framing improved enough to pass the hardware validation gate.
- Low-light noise, a green color cast, motion ghosting, and some compression
  artifacts remain visible.
- The fluorescent shirt is much brighter than the hands and can bias automatic
  exposure. Dataset capture should use more front light and neutral clothing.

### Decision

Phase 1 is complete. Camera capture at the requested 1280x720 and nominal
30 FPS setting is operational. The next gate is completion of the remaining
Phase 0 scope decisions before Phase 2 development begins.

### Training-computer evidence

The Windows development machine reports an Intel Core i5-12500H, 12 physical
cores/16 logical processors, 15.7 GiB RAM, Intel Iris Xe graphics, and an NVIDIA
GeForce RTX 3050 Laptop GPU with approximately 4 GiB dedicated VRAM. This is
suitable for the planned landmark extraction and baseline model training.

---

## 2026-12-02 - Recognition-to-speech scope added

### User decisions

- Target language: Filipino Sign Language.
- Evaluation must include unseen signers.
- No Raspberry Pi upgrade is planned.
- Desired final behavior: recognize a sign, convert it to displayed text, and
  read the text aloud.

### Architecture decision

The Pi Zero W remains the camera endpoint. The Windows computer performs
feature extraction, inference, text display, and baseline offline TTS. This
keeps the end-to-end system feasible without replacing the Pi. Continuous FSL
sentence translation is outside the initial isolated-sign MVP.

### Proposed vocabulary

`HELLO`, `THANK-YOU`, `YES`, `NO`, `HELP`, `EAT`, `DRINK/WATER`, `TOILET`,
`GOOD`, and `BAD`.

The list remains provisional until the user confirms it and the selected FSL
variants are validated using a Deaf-produced reference or qualified FSL signer.

### Open output decisions

- English, Filipino, or bilingual text/speech
- Windows audio output or Pi-connected audio

### Follow-up decisions

- The user approved the ten-class vocabulary.
- Output will support both English and Filipino.
- Windows audio is the initial speech device.
- A Pi-connected Bluetooth speaker is a desired optional extension.
- Default speech will play Filipino then English, with selectable single-language
  and speech-off modes.
- The ambiguous `DRINK/WATER` class was narrowed to `WATER` so a model class
  has one intended semantic output.

### FSL validation clarification

An FSL validator checks that the recorded handshape, orientation, movement,
location, non-manual markers, and community/regional variant are valid FSL.
The validator may be a qualified Deaf FSL signer, teacher, interpreter, or
Deaf-led organization. The Benilde FSL Signbank is the initial documentary
reference, but human/community validation remains required before the dataset
is treated as linguistically final.

### Bluetooth-audio decision

Raspberry Pi documentation confirms that Bluetooth-equipped Pi models support
Bluetooth audio. Windows remains the baseline TTS endpoint. A later option may
send recognized text to the Pi, synthesize it with a lightweight engine, and
play it through a paired Bluetooth speaker; this requires separate bilingual
voice-quality testing and is not a Phase 2 blocker.

### Phase decision

Phase 0 is complete for application development. Identification of a qualified
human or Deaf-led validation source is moved to the Phase 3 participant-data
collection gate and does not block building the capture application.

---

## 2026-12-02 - Runbook simplified

### Objective

Make the development runbook easier for the user and future LLM sessions to
resume, while keeping it aligned with the verified work.

### Work completed

- Replaced the long linear runbook with collapsible accordion sections.
- Removed stale SFTP/image-transfer checkpoints that no longer represent the
  active project state.
- Marked Phase 0 and Phase 1 complete.
- Marked Phase 2 labeled capture application as the current phase.
- Added the approved FSL vocabulary, bilingual output, Windows TTS baseline,
  and optional Pi Bluetooth-audio note.
- Added short connection, transfer, resume, and safety instructions.

### Evidence

- `git diff --check` passed.
- The runbook now reflects the latest `PROJECT_MEMORY.md` and worklog decisions.

### Next action

Implement the Phase 2 labeled capture application and its metadata format.

---

## 2026-12-02 - Phase 2 capture application created

### Objective

Create the first restart-safe labeled capture workflow on the Raspberry Pi.

### Work completed

- Added `scripts/capture_dataset.py`.
- Added `scripts/README.md` with the first two-clip test procedure.
- Added an interactive label menu for the ten approved classes.
- Added anonymous signer/session IDs, countdown, fixed 1280x720/30 FPS capture,
  unique clip numbering, acceptance/rejection status, and JSON metadata.
- Updated the root README, project memory, and this worklog.

### Safety and data behavior

- Captures are stored under `data/raw/`, excluded from Git.
- Existing clips are not overwritten; the next available clip number is used.
- `Ctrl+C` preserves completed clips and metadata.
- The script rejects empty/missing output files.
- The script does not store participant names or credentials.

### Verification

- `git diff --check` passed.
- The first Pi execution is pending; Python syntax and camera behavior must be
  verified on the Pi.

### Next action

Transfer the updated repository to the Pi and run the two-clip capture test.

---

## 2026-12-04 - Two-clip capture test passed

### Evidence received from the user

- The capture script started successfully on the Pi Zero W.
- Clip 1 was accepted and saved as
  `data/raw/signer_001/session_001/HELLO/clip_001.h264` with matching JSON.
- Clip 2 was accepted and saved as
  `data/raw/signer_001/session_001/THANK-YOU/clip_001.h264` with matching JSON.
- Both recordings completed the requested four-second timeout.
- The application reported `Capture complete: 2 clip(s).`

### Decision

Phase 2 remains in progress. The application behavior is proven for two clips;
the exit gate still requires Windows file verification, restart/resume, and at
least 20 successful test clips without overwriting.

### Next action

Exit the Pi shell, transfer the `data/raw/signer_001` directory to Windows,
verify the four files, then rerun the capture application for additional clips.

### Restart/resume evidence

- The application was run again after the first session.
- It created `HELLO/clip_002.h264` and `HELLO/clip_002.json` beside the existing
  `clip_001` files.
- Both files transferred to Windows successfully.
- The Windows listing confirmed both clip numbers and matching metadata files;
  no overwrite occurred.

### Updated next action

Record 17 more test clips to reach the Phase 2 target of 20 successful clips.

---

## 2026-12-05 - Phase 2 capture gate completed

### Evidence received from the user

- Windows count: 20 `.h264` video files.
- Windows count: 20 `.json` metadata files.
- The restart test had already verified that `clip_002` was created without
  overwriting `clip_001`.

### Decision

Phase 2 is complete. The project is now in Phase 3: dataset audit and pilot
dataset preparation.

### Important data note

The 20 clips are software-test clips. They demonstrate capture and metadata
behavior but are not yet final validated FSL training data. A qualified Deaf/FSL
source must validate sign variants before participant collection.

### Next action

Implement a Windows audit script that checks file/metadata matching, labels,
non-empty files, class coverage, and signer/session split readiness.

---

## 2026-12-05 - Phase 3 dataset audit created

### Work completed

- Added `scripts/audit_dataset.py`.
- Added Windows run instructions to the README and script guide.
- The audit checks matching `.h264`/`.json` files, metadata schema fields,
  label/folder agreement, file names, status values, non-empty clips, and all
  ten-label coverage.

### Verification

- Python syntax check and Git diff check passed.
- The audit has not yet been run against the transferred dataset.

### Next action

Run `py scripts/audit_dataset.py data/raw` from the repository root and return
the complete output.

---

## 2026-12-05 - Dataset structural audit passed

### Evidence received from the user

- Audit reported 20 videos and 20 metadata files.
- One anonymous signer (`signer_001`) and one session were detected.
- All ten classes were represented.
- Class counts: BAD 2, EAT 2, GOOD 2, HELLO 3, HELP 2, NO 2, THANK-YOU 2,
  TOILET 1, WATER 2, YES 2.
- Audit result: `AUDIT PASSED: files and metadata are structurally consistent`.

### Decision

The structural Phase 3 audit gate passed. Phase 4 preprocessing can begin using
these clips as a pipeline test. They are not final participant training data:
there is one signer and FSL variant validation remains pending.

### Next action

Prepare the Windows preprocessing environment and decode/extract landmarks from
the audited test clips.

---

## 2026-12-05 - Landmark extractor created

### Work completed

- Added `scripts/extract_landmarks.py`.
- The extractor uses FFmpeg to decode raw H.264, MediaPipe Hand Landmarker in
  VIDEO mode, and up to two hands per frame.
- It writes per-clip landmark JSON and a dataset manifest under
  `data/landmarks/`.
- Added model/artifact ignore rules and run instructions.

### Verification

- Python syntax check and Git diff check passed.
- Extraction has not yet run; the MediaPipe `.task` model still needs to be
  downloaded.

### Next action

Download `hand_landmarker.task`, run the WSL extraction command, and return the
complete output including the per-clip frame and detection counts.

### Extraction attempt result

- MediaPipe initialized successfully after installing `libegl1`, `libgl1`, and
  `libgles2` in WSL.
- The first clip failed because the extractor passed raw `bytes` to
  `mp.Image`; MediaPipe requires a NumPy image array.
- FFmpeg's broken-pipe message was a consequence of that Python exception, not
  a corrupt video.
- Fixed `scripts/extract_landmarks.py` to reshape each decoded frame into a
  NumPy `(height, width, 3)` array before creating `mp.Image`.

### Second extraction attempt result

- Clip 1 processed successfully: 99 frames and 99 frames with detected hands.
- Clip 2 stopped because timestamps restarted at zero while the same MediaPipe
  VIDEO detector was reused; MediaPipe requires monotonically increasing
  timestamps across the detector lifetime.
- FFmpeg's broken-pipe message was a consequence of that timestamp exception.
- Fixed the extractor to apply a large per-clip timestamp offset.

### Final extraction result

- All 20 clips processed successfully.
- Frame counts ranged from 92 to 99 per clip.
- Detection coverage was strong for most clips.
- Lower coverage requires review in `HELP/clip_001` (49/98), `NO/clip_001`
  (9/99), `YES/clip_001` (74/98), and `EAT/clip_002` (85/99).
- The manifest was written to `data/landmarks/manifest.json`.
- MediaPipe initialization and XNNPACK CPU messages were informational; the
  `ALREADY_EXISTS` engine warning did not stop processing.

### Decision

Phase 4 extraction is successful for the pipeline test. Do not train a final
model yet: review low-coverage clips and collect multi-signer, validated FSL
data first.

### Next action

Generate a landmark quality summary and inspect low-coverage clips before the
baseline training phase.

### Quality summary result

- 20 clips were summarized.
- 17 clips met or exceeded the 80% detection threshold.
- Review required for `NO/clip_001` (9/99, 9.1%), `HELP/clip_001` (49/98,
  50.0%), and `YES/clip_001` (74/98, 75.5%).
- `EAT/clip_002` passed at 85.9%.

### Decision

Do not train on the three low-coverage test clips. Re-record replacements with
the hand clearly visible, good front lighting, and the same stable framing. The
capture tool will create the next clip number, preserving the originals.

### Next action

On the Pi, record one replacement each for `NO`, `HELP`, and `YES`, then transfer
the new clips to Windows and rerun landmark extraction and the quality summary.

### Replacement quality result

- `HELP/clip_005`: 109/109 frames detected (100.0%).
- `NO/clip_005`: 110/110 frames detected (100.0%).
- `YES/clip_005`: 110/110 frames detected (100.0%).

### Decision

The replacement quality gate passed. Older low-coverage clips remain preserved
as raw history but are excluded from any model-training manifest.

### Next action

Curate a usable clip set and prepare the first baseline model representation.

---

## 2026-12-07 - Recorded prediction and speech demo created

### Work completed

- Added `scripts/predict_clip.py` to load the baseline model, predict a saved
  landmark clip, print confidence, and map labels to English/Filipino output.
- Added optional `--speak`, which invokes Windows System.Speech through WSL.
- Added `scripts/speak_prediction.ps1` as a direct Windows speech helper.

### Limitation

This uses the one-signer smoke-test model and is for end-to-end validation only.

### Next action

Run prediction on a saved HELLO clip with `--speak`, then test another label.

---

## 2026-12-06 - Curated training manifest prepared

### Work completed

- Added `scripts/build_training_manifest.py`.
- The script retains clips at or above 80% hand-detection coverage and records
  excluded clips without deleting raw video or landmark output.

### Next action

Run the script against `data/landmarks/manifest.json`, then inspect the kept and
excluded counts before installing the baseline classifier dependencies.

---

## 2026-12-06 - Baseline classifier prepared

### Work completed

- Added `scripts/train_baseline.py`.
- The baseline averages per-frame left/right hand landmarks into a fixed
  126-feature clip vector and trains a Random Forest classifier.
- It saves a smoke-test model and metrics JSON under `models/`.
- Metrics explicitly identify training-set accuracy as non-generalizing because
  all current clips are from one signer.

### Next action

Run the baseline command using `data/landmarks/training_manifest.json` and return
the output. Treat the result as pipeline validation only.

### Baseline attempt result

- The script loaded the landmark files but failed when converting JSON landmark
  dictionaries directly to floats.
- Fixed `scripts/train_baseline.py` to convert each `{x, y, z}` point into a
  numeric triplet before averaging.

### Next action

Rerun the same baseline command.

### Baseline smoke-test result

- The baseline trained on 22 curated clips.
- Each clip was represented by 126 averaged left/right hand-landmark features.
- Training accuracy was 100.0%.
- Model saved to `models/baseline.joblib`.
- Metrics saved to `models/baseline_metrics.json`.

### Interpretation

The 100% score is expected to be optimistic because the model was evaluated on
the same one-signer clips used for training. It is evidence that the feature,
training, and export pipeline works—not evidence of generalization.

### Next action

Obtain qualified FSL validation and collect recordings from additional anonymous
signers. Keep at least one signer completely held out for the first meaningful
evaluation. Then rerun preprocessing and train a signer-independent baseline.

### Next action

Rerun the same extraction command after transferring/using the updated script.

---

## 2026-12-05 - Landmark quality report prepared

### Work completed

- Added `scripts/summarize_landmarks.py` to flag clips below 80% hand-detection
  coverage from the extraction manifest.

### Next action

Exit the Pi SSH session and run the WSL summary command against
`data/landmarks/manifest.json`. Review the flagged clips before training.

---

## 2026-12-04 - HDMI preview option added

### Objective

Let the user check camera angle and framing on the Pi monitor while capturing.

### Work completed

- Added `--preview` to `scripts/capture_dataset.py`.
- Preview mode uses the Pi's Qt camera preview and is intended for a local HDMI
  desktop session.
- Headless mode remains the default for SSH-driven capture.
- Updated the script README and accordion runbook.

### Verification

- Python syntax check and Git diff check are pending after this update.

### Next action

Transfer the updated capture script to the Pi, run it locally on the HDMI
desktop with `--preview`, and verify that the framing is visible during capture.

### Phase 2 transfer attempt

- SSH connection to `signuser@signpi.local` succeeded.
- The SCP command was entered with literal backslash/backtick characters before
  the arguments, so SCP printed its usage text and did not transfer `scripts`.
- The Pi then correctly reported that
  `/home/signuser/UCTHESIS/scripts/capture_dataset.py` did not exist.
- No capture was attempted and no Pi files were changed by this failed command.

### Next action

Exit the Pi shell, rerun SCP with normal PowerShell backticks or as one line,
then verify the script exists before running the capture test.

## 2026-12-07 (Asia/Manila) - Phase 6 replay prototype

- Added `scripts/live_replay.py` for frame-by-frame replay with MediaPipe,
  rolling feature buffer, confidence threshold, and optional Windows speech.
- Python syntax compilation passed under the WSL project environment.
- Network camera streaming and on-screen GUI remain future work.
- Replay of `HELLO/clip_010.h264` processed 109 frames and stabilized on HELLO
  at roughly 70-77% confidence. Initial low-buffer NO predictions were treated
  as startup noise, so the default warm-up was increased to 30 valid frames.
- Replay testing showed NO stable to 90.5%, HELLO above 70%, and YES unstable at
  55-58% before changing to HELLO. Raised the default confidence threshold to
  65% so uncertain YES results are suppressed.

## 2026-12-08 (Asia/Manila) - Whisper speech-to-text verified

- Created `.venv-whisper` with Python 3.12 and installed `faster-whisper`.
- Pinned PyAV to 13.1.0 for compatibility.
- Five-second microphone test correctly produced `Yes. No.` with language `en`.
- Next action: integrate Whisper input with the live sign interface.

---

## 2026-12-12 (Asia/Manila) - Architecture evolution clarified

### Context received

- The initial research assumed that the Raspberry Pi Zero W could host the
  system's selected feature-extraction and recognition workload.
- Development showed that the Pi Zero W is underpowered for that complete
  pipeline.
- The current prototype therefore assigns camera capture to the Pi Zero W and
  computationally intensive processing to a Windows laptop.
- A Raspberry Pi 5 is the intended stronger hardware target, but acquisition
  and runtime validation are pending.

### Decision

Present the Pi Zero W plus laptop implementation as a feasibility prototype and
an evidence-based architecture adaptation. Do not describe Raspberry Pi 5
deployment or performance as completed until it is tested and measured.

### Defense implication

Students should explain the original assumption, the hardware evidence that
invalidated it, the resulting split architecture, and the Raspberry Pi 5
deployment as future work. This is a development finding and limitation, not
proof that the untested Raspberry Pi 5 will meet the target performance.

## 2026-12-12 (Asia/Manila) - Constrained speech intents added

- Added a 20-phrase canonical speech vocabulary and intent-normalization design
  to the runbook.
- Unmatched or low-confidence transcripts should produce `PLEASE_REPEAT`.
- Rationale: fewer unintended outputs, reproducible evaluation, and clearer
  comparison with constrained speech-interface/AAC-style systems.
- Open decision: confirm whether the final sign-language target is FSL or ASL.


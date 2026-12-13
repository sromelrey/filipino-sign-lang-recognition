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

---

## 2026-12-13 10:22 (Asia/Manila) - Remote camera preview command prepared

- Confirmed that Windows `ffplay` is unavailable and VLC is installed at
  `C:\Program Files\VideoLAN\VLC\vlc.exe`.
- Prepared an SSH-tunneled `rpicam-vid` H.264 stream from the Pi at
  `signuser@signpi.local`, with VLC viewing the feed locally on TCP port 8888.
- Runtime verification is pending user execution on the connected Pi.
- User clarified that the Pi has its own attached monitor; VLC/network viewing
  is unnecessary. Use `rpicam-hello` remotely and render the preview on HDMI.
- First HDMI-preview attempt did not reach the Pi: PowerShell reported that
  `ssh` was not recognized. The next check is whether
  `%WINDIR%\System32\OpenSSH\ssh.exe` exists before installing or repairing the
  Windows OpenSSH Client capability.
- User reported that the full OpenSSH client path exists (`Test-Path` returned
  `True`). The issue is command lookup/PATH, so the next attempt uses the full
  `ssh.exe` path and does not require installation.
- The full-path SSH command started `rpicam-hello` continuously, but no preview
  appeared on the Pi monitor. The indefinite process is expected from `-t 0`;
  the preview failure indicates that the SSH session is not attached to the
  Pi's active graphical display. Direct execution from a terminal on the Pi
  monitor is the reliable next check.
- Direct execution was reported to run continuously again without a usable
  visible preview. Next step is a finite five-second verbose run so the exact
  preview/display error can be inspected without another indefinite process.
- The finite diagnostic was mistakenly entered in Windows PowerShell without
  SSH, so Windows correctly reported that `rpicam-hello` was unknown. The next
  command invokes the Pi-only program through the confirmed full `ssh.exe`
  path and returns its diagnostic output to PowerShell.
- The remote five-second diagnostic succeeded: approximately 30 FPS, 142
  displayed frames, zero dropped frames, and a clean camera shutdown. This
  confirms camera capture is healthy. The unresolved issue is attaching the
  SSH-launched preview to the graphical session on the Pi monitor; the next
  attempt explicitly targets the user's Wayland display.

---

## 2026-12-13 (Asia/Manila) - Raspberry Pi command book created

- Added `docs/RASPBERRY_PI_COMMANDS.md` with a table of contents.
- Recorded only the PowerShell command for remotely launching a continuous
  camera preview on the Raspberry Pi's attached monitor, as requested.
- Updated the command-book entry after successful framing adjustment. It now
  names the command **Live HDMI Camera Preview (Viewfinder/Framing Preview)**
  and includes a table explaining that it is used to adjust the 1280x720 camera
  angle and framing before recording.

---

## 2026-12-13 (Asia/Manila) - Ten-sign recording status checked

- Verified that the current baseline model contains three classes: `HELLO`,
  `NO`, and `YES`.
- Existing replay evidence shows `HELLO` and `NO` working above the 65%
  confidence threshold; `YES` remains unstable at approximately 55-58%.
- The other seven planned classes have no valid training data because their
  earlier recordings were identified as random gestures rather than the
  intended signs.

### Requested next capture

- User requested additional `YES` recordings to improve recognition.
- Proposed capture: ten four-second clips under a fresh `session_004`, using
  the existing restart-safe Raspberry Pi capture script.
- Capture is pending confirmation that the performed `YES` variant is the
  intended FSL or ASL variant and has been checked against an appropriate
  reference. This prevents adding another mislabeled gesture set.
- User confirmed the intended variant is FSL `YES`. Prepared an interactive
  SSH command for ten new four-second clips in `signer_001/session_004`, with
  HDMI preview targeted through the Pi's Wayland desktop. Execution evidence
  is pending.
- The capture attempt exited before recording because the Pi's installed copy
  of `capture_dataset.py` rejected `--preview`; it is older than the repository
  copy. No new clip evidence was produced. Next step: transfer the current
  script to `/home/signuser/UCTHESIS/scripts/capture_dataset.py`, verify its
  help output includes `--preview`, and only then retry capture.
- The updated script transferred successfully to the Pi. After camera framing
  was corrected with the HDMI preview, a 10-clip FSL `YES` capture run completed
  under `signer_001/session_005`. The final output confirmed
  `clip_020.h264` plus matching accepted metadata and reported
  `Capture complete: 10 clip(s).`
- Windows does not yet contain `data/raw/signer_001/session_005/YES`. Transfer
  and pair/status verification are the next steps; landmark extraction and
  retraining must wait for those checks.

---

## 2026-12-13 (Asia/Manila) - FSL YES retrained and replay-verified

- Transfer verification found 20 nonempty H.264 videos and 20 matching JSON
  files in `signer_001/session_005/YES`: 18 accepted and 2 rejected
  (`clip_004` and `clip_010`).
- The first ten clips were excluded because they preceded the corrected camera
  framing. Landmark extraction completed for all 20 clips without decode
  failures.
- Among corrected clips 011-020, clips 013 and 015-020 passed the 80% landmark
  coverage threshold. Clips 011, 012, and 014 were held out at 66.7%, 66.7%,
  and 68.8% coverage.
- Fixed `build_training_manifest.py` to recognize current
  `status: rejected` metadata, merge multiple manifests, and deduplicate source
  paths. This also removed one older rejected NO clip that had previously
  entered the curated set.
- Promoted a 33-clip manifest with class counts HELLO 7, NO 8, and YES 18.
  The previous active model and metrics were preserved under
  `baseline_before_yes_session005*` before retraining.
- Held-out corrected YES clip-level predictions were 97.5%, 93.0%, and 96.5%.
  HELLO and NO regression predictions were correct at 88% and 83%.
- A 30-of-30 live warm-up prevented classification whenever even one frame
  missed hand detection. Verified a 25-of-30 rule across YES, HELLO, and NO,
  then applied it to both replay and live-camera scripts. Default replay of
  corrected YES `clip_020` was stable from 92.5% to 99% confidence.
- Python syntax checks passed for the modified curation, replay, and live-camera
  scripts. These are one-signer prototype results, not generalization evidence.

---

## 2026-12-13 (Asia/Manila) - Revised ten-class FSL vocabulary implemented

- Replaced the seven untrained legacy targets while retaining the three trained
  classes. The current ordered vocabulary is GOOD-MORNING, GOOD-AFTERNOON,
  GOOD-EVENING, HELLO, YES, NO, HOW-ARE-YOU, NICE-TO-MEET-YOU, IM-FINE, and
  THANK-YOU.
- Updated the Raspberry Pi capture menu, dataset auditor, clip prediction
  outputs, live-app bilingual mappings, project memory, and Pi command book.
- Added command-book entries for transferring the updated capture app and
  launching labeled capture with the revised menu.
- Python syntax, exact menu order, label-set equality, bilingual mapping keys,
  and Markdown whitespace checks passed.
- The active model still recognizes only HELLO, YES, and NO. The seven new
  classes require validated recordings, preprocessing, and retraining. The Pi
  copy of the capture app remains pending user transfer.

### Capture-duration revision

- Increased Raspberry Pi and Windows capture defaults from four to six seconds
  for multi-part phrases such as GOOD-MORNING, GOOD-AFTERNOON, and GOOD-EVENING.
- Updated the Pi command book and script instructions to use six-second clips.
- Kept the verified three-class live-recognition window at 25 valid frames in a
  30-frame buffer. The current baseline averages landmarks and cannot represent
  movement order; the seven new phrase classes require a temporal sequence
  model before their live recognition duration can be finalized.
- Python syntax/import checks and Markdown whitespace checks passed.

---

## 2026-12-13 (Asia/Manila) - GOOD-MORNING three-clip pilot evaluated

- Recorded and transferred three accepted six-second GOOD-MORNING clips under
  `signer_001/session_006`; all videos were nonempty and had matching metadata.
- Landmark extraction completed without decode failures. Coverage was 90.4%,
  84.7%, and 84.9%, so all three passed the 80% detection gate.
- Built an isolated four-class pilot using clips 001-002 while holding out clip
  003. The held-out clip was misclassified as HELLO at 68.5% confidence.
- Did not promote the pilot model; the verified HELLO/YES/NO active model is
  unchanged. More varied GOOD-MORNING recordings and temporal sequence modeling
  are required before Windows live-app testing is meaningful.

### Ten-clip extension and temporal pilot

- Transferred ten accepted, nonempty six-second clips from session 007 with
  complete metadata pairs. Five passed the 80% coverage gate; five at 63-77.8%
  were excluded.
- The updated averaged candidate predicted two held-out clips as GOOD-MORNING
  at 67.5% and 79.5%, but misclassified the third as HELLO at 49.5%.
- Added isolated temporal features using 30 resampled ordered steps and
  frame-to-frame motion, plus a temporal candidate trainer and compatible
  prediction/live-app paths.
- The temporal candidate correctly labeled all three held-out clips as
  GOOD-MORNING at 49.0%, 39.2%, and 51.5%. Replay still alternated with HELLO
  and peaked at 58.8%, so the candidate remains experimental and was not
  promoted over the active three-class model.
- Windows syntax checks passed. The next evidence needed is a restricted live
  Windows test at a deliberately lowered threshold, followed by more data.

---

## 2026-12-13 (Asia/Manila) - General recording command documented

- Simplified `docs/RASPBERRY_PI_COMMANDS.md` to keep one general recording
  command for the full ten-class FSL menu.
- Removed sign-specific Good Afternoon and Good Evening command entries.
- Kept six-second capture, HDMI preview, ten clips per batch, and guidance to
  choose the sign number from the menu and use a fresh session ID per batch.

---

## 2026-12-13 (Asia/Manila) - New-batch registration commands documented

- Added a general `Register a New Recording Batch` section to the Raspberry Pi
  command book for `session_010`.
- The section includes PowerShell commands to create the Windows destination,
  transfer the Pi videos and metadata, audit the batch, extract landmarks, and
  report hand-detection coverage.
- The user reported that two new FSL signs were recorded. Transfer and quality
  evidence are still pending.

---

## 2026-12-13 (Asia/Manila) - Partial-batch audit clarified

- The `session_010` audit found 20 videos and 20 metadata files, with 10
  `GOOD-AFTERNOON` and 10 `GOOD-EVENING` clips.
- The audit reported missing labels because it was checking a two-class batch
  against the full ten-class vocabulary. No files were missing or malformed.
- Added `--allow-missing-labels` to `scripts/audit_dataset.py` and documented
  the option for partial recording batches. The session audit now passes.

### Session 010 quality result

- Landmark extraction completed for all 20 transferred clips.
- Coverage review found 1/20 clips at or above 80%. The remaining 19 clips
  ranged from 49.3% to 78.4% and should be retaken after correcting framing and
  hand visibility.
- No model training or live-app promotion was performed from this batch.

### Session 011 quality result

- Transfer verification found 10 nonempty GOOD-MORNING videos and 10 matching
  metadata files.
- Landmark extraction completed for all 10 clips.
- Only 2/10 clips passed the 80% gate at 84.9% and 94.7%. The other eight
  ranged from 31.1% to 74.0% and were excluded from training.
- The production model was not changed.

---

## 2026-12-13 (Asia/Manila) - Session 012 retake completed

- User completed ten accepted six-second GOOD-MORNING recordings in
  `signer_001/session_012`, ending at `clip_010`.
- Added transfer, partial-batch audit, extraction, and coverage commands for
  session 012 to the Raspberry Pi command book.
- Defined the quality evidence needed before training. The audit must report
  `AUDIT PASSED`, and landmark summaries must show `OK` at 80% or higher.

---

## 2026-12-13 (Asia/Manila) - Command book generalized

- Reworked the Raspberry Pi command book table of contents to describe reusable
  command purposes instead of individual sign batches.
- Replaced the session-specific registration section with a variable-based
  workflow that accepts any session ID and covers transfer, audit, extraction,
  and landmark-quality reporting.

### Session 012 quality result

- Landmark extraction completed for all 10 GOOD-MORNING clips.
- Only `clip_006` passed the 80% gate at 91.8%. The other nine ranged from
  50.0% to 78.1%.
- The batch is not ready for training or Windows production testing.

---

## 2026-12-13 (Asia/Manila) - Recording guidelines expanded

- Added table-of-contents entries and reusable guidelines for retaking a failed
  sign batch with 10 new clips in a fresh session.
- Added a new-signer workflow using an anonymous signer ID, all 10 FSL signs,
  and 10 clips per sign for 100 clips total.
- Generalized recording and registration commands to use signer and session
  variables.

---

## 2026-12-13 (Asia/Manila) - Windows webcam capture expanded

- Expanded `scripts/capture_windows.py` from three labels to the revised 10-sign
  FSL menu.
- Added a command-book entry for recording six-second Windows webcam MP4 clips
  when Pi-camera landmark coverage is poor.
- Windows capture script syntax checks passed.

---

## 2026-12-13 (Asia/Manila) - Windows webcam GOOD-MORNING comparison

- Captured 10 six-second Windows webcam MP4 clips in
  `windows_session_004/GOOD-MORNING`, all with matching metadata and nonempty
  video files.
- Landmark extraction completed. Only `clip_003` passed the 80% gate at 80.4%.
  The other nine ranged from 38.0% to 50.5%.
- The low coverage occurs with both Pi and Windows cameras. Framing, lighting,
  and hand visibility need correction before model training.

---

## 2026-12-13 (Asia/Manila) - Full-sensor Pi preview added

- Added a 1640x1232 4:3 IMX219 preview command to the Raspberry Pi command
  book. This provides a wider framing reference than the cropped 1280x720
  preview when adjusting camera position.

### Preview and recording resolution aligned

- Confirmed that the preview and recordings differed because capture defaulted
  to 1280x720 while the full-sensor preview used 1640x1232.
- Added explicit `--width` and `--height` options to the Pi capture app.
- Updated the general recording workflow to use 1640x1232 and landmark
  extraction to use matching dimensions. Python syntax and diff checks passed.

### Session 014 quality result

- Landmark extraction completed at the matching 1640x1232 dimensions.
- `clip_002` passed at 96.7% and `clip_005` passed at 90.2%.
- The remaining eight clips ranged from 62.9% to 77.0% and remain excluded
  from training.

### Session 015 controlled YES result

- One 1640x1232 YES clip was transferred and extracted successfully.
- Coverage was 69.5%, below the 80% gate. The simple-sign control also failed
  the gate, confirming that resolution alone is insufficient.

### Windows standing-angle comparison

- The second clip in `windows_session_006/YES` passed the landmark gate at
  83.7%. The first clip remained at 46.7%.
- The second standing-angle setup is suitable for collecting additional YES
  clips.

### Final-pose capture guidance

- User identified that successful clips kept the hands in position after the
  sign finished. Added guidance to perform each sign once and hold the final
  hand position until recording ends, for both Pi and Windows capture.

### Windows live-app reset key fix

- Fixed `scripts/live_camera.py` so both lowercase `r` and uppercase `R` reset
  the paused recognition state. Syntax and diff checks passed.

### Windows framing-check UI added

- Added `scripts/framing_check.py` for a live Windows webcam view with hand
  bounding boxes, an in-frame ratio, and `FRAMING GOOD` or `ADJUST CAMERA`
  status.
- Added the command-book entry and usage instructions.
- Python syntax and help checks passed.

---

## 2026-12-13 (Asia/Manila) - Final recording vocabulary set

- Finalized 11 classes for the demo dataset: HELLO, GOOD-MORNING, YES, NO,
  HOW-ARE-YOU, NICE-TO-MEET-YOU, THANK-YOU, IM-GOOD, K, E, and N.
- Updated Pi capture, Windows capture, auditing, prediction outputs, project
  memory, and command-book counts to use 11 classes.
- The collection target is 10 clips per class, or 110 clips total.
- Python syntax, exact Pi/Windows label order, and diff checks passed.

## 2026-12-13 (Asia/Manila) - Windows session 010 quality check

- Verified `windows_session_010` contains 20 clips: 10 HELLO and 10
  GOOD-MORNING, with matching metadata files.
- Landmark summary passed all 20 clips at the 80% review threshold. GOOD-MORNING
  coverage ranged from 83.5% to 90.2%; HELLO ranged from 83.7% to 100.0%.
- This batch is suitable for the next training/candidate-model step.

## 2026-12-13 (Asia/Manila) - Windows HOW-ARE-YOU quality check

- Verified 10 clips in `windows_session_013/HOW-ARE-YOU`.
- All 10 passed the 80% landmark review threshold, ranging from 80.4% to
  100.0% coverage.

## 2026-12-14 (Asia/Manila) - IM-GOOD removed from active vocabulary

- User approved removing IM-GOOD from the demo vocabulary.
- Updated Windows/Pi capture labels, prediction mapping, project memory, and
  command-book guidance from 11 classes to 10 classes (100 clips per signer).
- Added the four-line `--scenario-demo` overlay to the Windows live camera app
  for the planned P1/P2 demonstration conversation.
- Added `--sentence-mode` to accumulate recognized labels in order, display
  bilingual sentence text, and clear the sentence with `C`; syntax/help checks
  passed.
- Built `data/landmarks/windows_training_manifest.json` from all Windows
  landmark sessions: 308 clips passed the 80% gate. Trained
  `models/windows_temporal_candidate.joblib` across the recorded classes with
  100% training-set accuracy; this is a candidate only until held-out replay
  and regression checks pass.
- Added live-camera `--auto-advance` and `--advance-delay` so sentence mode can
  move to the next sign after hands leave the frame, without pressing `R`.
- Changed sentence mode speech to explicit `T` confirmation; pauses now only
  advance to the next sign, preventing speech after the first sign.

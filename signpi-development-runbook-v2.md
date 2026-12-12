# SignPi Development Runbook

This is the short, resume-friendly guide for the FSL sign-recognition project.
Open one section at a time. The source of truth is [`docs/PROJECT_MEMORY.md`](docs/PROJECT_MEMORY.md); history is [`docs/WORKLOG.md`](docs/WORKLOG.md).

## Current status

| Item | Status |
|---|---|
| Pi connection | Working: `signuser@signpi.local` |
| Hardware | Raspberry Pi Zero W + IMX219 camera |
| Camera validation | Complete: 1280×720, nominal 30 FPS; full upper-body framing verified |
| Project scope | FSL, 10 isolated signs, unseen signers, bilingual text/speech |
| Speech | Windows computer first; Pi Bluetooth speaker optional later |
| Current phase | Phase 4 — Windows preprocessing |
| Training computer | Windows i5-12500H, 15.7 GiB RAM, RTX 3050 Laptop GPU |

<details>
<summary><strong>Phase 0 — Scope and hardware ✅</strong></summary>

Completed. Confirmed:

- Filipino Sign Language (FSL).
- Ten classes: `HELLO`, `THANK-YOU`, `YES`, `NO`, `HELP`, `EAT`, `WATER`,
  `TOILET`, `GOOD`, `BAD`.
- English and Filipino displayed output.
- Default speech: Filipino followed by English; single-language and speech-off
  modes are planned.
- Evaluation must include unseen signers.
- No Pi upgrade is planned.
- Pi captures; Windows performs inference, text display, and offline TTS.

Before participant collection, a qualified Deaf FSL signer, teacher, interpreter,
or Deaf-led organization must validate the exact sign variants. Until then, the
Benilde FSL Signbank is the documentary reference, not final linguistic
validation.
</details>

<details>
<summary><strong>Phase 1 — Camera validation ✅</strong></summary>

Completed on 2026-12-02. The second test clip decoded successfully and showed
the face, torso, and both hands inside the 1280×720 frame. For real collection,
use bright, even front lighting, a stable camera, a plain background, and
neutral clothing. Low light creates noise and a green cast.
</details>

<details>
<summary><strong>Phase 2 — Build labeled capture application ✅</strong></summary>

Goal: record clips that are consistently labeled and never overwrite earlier
data.

The application must provide:

- Sign selection from the ten approved labels.
- Anonymous signer ID, session ID, and repetition number.
- Three-second countdown and fixed recording duration.
- Live preview and clear start/stop controls.
- Automatic unique filenames.
- JSON metadata beside every clip.
- Retake/rejected status without deleting the original.
- Optional HDMI preview when run locally on the Pi with `--preview`.

Recommended output:

```text
data/raw/signer_001/session_001/HELLO/clip_001.mp4
data/raw/signer_001/session_001/HELLO/clip_001.json
```

Required metadata:

```json
{
  "sign": "HELLO",
  "signer_id": "signer_001",
  "session_id": "session_001",
  "repetition": 1,
  "fps": 30,
  "resolution": [1280, 720],
  "status": "accepted"
}
```

Exit gate: capture at least 20 test clips, restart the application, capture
again, and verify that no existing file is overwritten.

For framing before a recording, run `rpicam-hello --timeout 0` on the Pi's HDMI
desktop and stop it with `Ctrl+C`. The capture script's `--preview` mode shows
the same camera view during a recording.
</details>

<details>
<summary><strong>Phase 3 — Audit and prepare the dataset ▶ current</strong></summary>

Goal: verify the 20 test clips before landmark extraction or participant data
collection.

Audit checks:

- Every `.h264` clip has one matching `.json` file.
- Metadata `sign` matches the parent directory.
- Every file is non-empty and signer/session IDs are anonymous.
- All ten labels are represented.
- Training, validation, and test signer groups will be kept separate.
- These software-test clips are not treated as final linguistically validated
  FSL data.

The next implementation is a Windows dataset-audit script. Do not begin final
participant collection until a qualified Deaf/FSL source validates the selected
sign variants.
</details>

<details open>
<summary><strong>Phase 4 — Windows preprocessing ▶ current</strong></summary>

Goal: extract hand/pose landmarks from the audited test clips on Windows and
produce a model-ready manifest. This is a pipeline test, not final FSL model
training: the current data contains one signer.

The extractor now decodes the raw H.264 clips, extracts temporal hand landmarks,
and writes per-clip JSON plus a manifest. The latest `NO`, `HELP`, and `YES`
replacement clips each reached 100% detection. Older low-coverage clips remain
for history but must be excluded from modeling. The current clips contain one
signer and are pipeline-test data.
</details>

<details>
<summary><strong>Phase 3 — Pilot dataset</strong></summary>

Goal: collect balanced, consented recordings from multiple signers.

Provisional target: 10 signs × 3–5 signers × 20–30 clips per sign. Keep signer
groups separate between training and testing. Record lighting, background,
distance, handedness, and session when practical.

Do not begin final participant collection until the selected FSL variants have
been checked by a qualified Deaf/FSL source. Never store participant names in
filenames or metadata.

Exit gate: dataset audit passes for valid video, complete metadata, class
balance, and signer separation.
</details>

<details>
<summary><strong>Phase 4 — Windows preprocessing</strong></summary>

Goal: convert videos into normalized temporal hand/pose features.

Work happens on Windows, not the Pi Zero W. Extract landmarks, preserve motion
across frames, normalize relative to body/hand scale, and report missing
detections and rejected clips.

Exit gate: a model-ready manifest and preprocessing quality report exist.
</details>

<details>
<summary><strong>Phase 5 — Model baseline</strong></summary>

Goal: train a reproducible signer-independent classifier.

Report accuracy, macro precision/recall/F1, per-class results, and a confusion
matrix. Dynamic signs require temporal features; training and test sets must not
share signers.

Exit gate: metrics and an exported model are produced by a repeatable command.
</details>

<details>
<summary><strong>Phase 6 — Live recognition, text, and speech</strong></summary>

Goal: receive Pi camera data on Windows, predict a sign, show bilingual text,
and speak it offline.

```text
Pi camera → local-network video → Windows landmarks/model →
English + Filipino text → offline TTS on Windows
```

Include temporal smoothing, confidence thresholds, a no-sign state, repeated
label suppression, FPS/latency measurement, and speech in a separate queue so
audio does not block recognition.

Pi Bluetooth audio is possible later because the Pi has Bluetooth support, but
it is not a blocker. Windows audio remains the baseline.

### Constrained speech vocabulary and intent matching

Speech-to-text is not treated as unrestricted conversation. The application
normalizes the transcript and maps it to a small approved phrase/intent list.
For example, “And help”, “Can you help me?”, and “I need help” may map to the
canonical intent `REQUEST_HELP`, displayed as “I need help”. If confidence is
too low or no intent matches, the application displays `PLEASE_REPEAT` rather
than inventing a response.

Initial canonical phrases are: Hello; Good morning; Good afternoon; Good
evening; Yes; No; How are you?; Nice to meet you; I’m fine; Thank you; I need
help; Please wait; Please repeat; I do not understand; What is your name?; My
name is ___; Where are you going?; I need water; I am hungry; and Goodbye.

This improves reliability, makes errors measurable, reduces unintended speech,
and gives the thesis a reproducible vocabulary for comparison with speech-
interface and AAC-style studies. It does not claim natural language is limited
to these phrases.
</details>

<details>
<summary><strong>Phase 7 — Evaluation</strong></summary>

Test unseen signers, lighting, backgrounds, camera distance, handedness, FPS,
latency, false predictions, and no-sign behavior. Produce thesis-ready tables,
plots, confusion matrices, and limitations.
</details>

<details>
<summary><strong>Phase 8 — Packaging</strong></summary>

Prepare the setup guide, capture command, preprocessing command, training
command, evaluation report, live demo procedure, and clean-install test.
</details>

## Every time we resume

1. Read `docs/PROJECT_MEMORY.md`.
2. Read the newest `docs/WORKLOG.md` entry.
3. Check `git status` before changing files.
4. Run only the next command for the active phase.
5. Record observed results, errors, and the next action in the worklog.

## Connect from Windows PowerShell

```powershell
& "$env:WINDIR\System32\OpenSSH\ssh.exe" signuser@signpi.local
```

If PowerShell says `ssh` is not recognized, use the full path above. To copy a
file from the Pi to Windows:

```powershell
& "$env:WINDIR\System32\OpenSSH\scp.exe" `
  "signuser@signpi.local:~/UCTHESIS/<file>" `
  "C:\Users\ROMEL\Documents\ChatGPT\UCTHESIS\"
```

Inside the Pi shell, the prompt looks like `signuser@signpi:~ $`. Use `exit` to
return to PowerShell. Do not run PowerShell `$env:...` commands inside Bash.

## Safety rules

- Never store passwords, private keys, participant names, or raw participant
  data in Git.
- Do not delete recordings to fix a labeling mistake; mark them rejected.
- Do not advance a phase without its exit evidence.
- Shut down the Pi safely with `sudo shutdown -h now` before unplugging it.


# Raspberry Pi Command Book

## Table of Contents

| Command name | What it does |
|---|---|
| [Live HDMI Camera Preview (Viewfinder/Framing Preview)](#live-hdmi-camera-preview-viewfinderframing-preview) | Shows the live 1280x720 camera view on the Raspberry Pi monitor so you can adjust the camera angle and framing before recording. |
| [Live Full-Sensor Camera Preview](#live-full-sensor-camera-preview) | Shows the wider 4:3 1640x1232 IMX219 view to reduce the cropped or zoomed appearance. |
| [Update the Raspberry Pi Capture App](#update-the-raspberry-pi-capture-app) | Copies the latest capture app and revised 10-class FSL menu from Windows to the Raspberry Pi. |
| [Record Labeled FSL Clips](#record-labeled-fsl-clips) | Opens the full 10-class FSL menu and records labeled six-second clips with HDMI preview. |
| [Register a New Recording Batch](#register-a-new-recording-batch) | Copies any completed Pi session to Windows, audits its metadata, extracts landmarks, and reports hand-detection coverage. |
| [Set Recording Session ID](#set-recording-session-id) | Selects the session folder for a new recording batch. |
| [Create Windows Batch Folder](#create-windows-batch-folder) | Creates the local destination for transferred Pi files. |
| [Transfer a Recording Batch](#transfer-a-recording-batch) | Copies videos and metadata from the Raspberry Pi to Windows. |
| [Audit a Recording Batch](#audit-a-recording-batch) | Checks video and metadata structure, labels, and statuses. |
| [Extract Landmarks](#extract-landmarks) | Converts recorded video frames into hand-landmark data. |
| [Report Landmark Coverage](#report-landmark-coverage) | Shows which clips meet the 80% hand-detection quality gate. |
| [Retake a Failed Sign Batch](#retake-a-failed-sign-batch) | Records the same sign again in a fresh session when its clips fail the 80% quality gate. |
| [Record a New Signer](#record-a-new-signer) | Records all 10 FSL signs, with 10 clips per sign, for a new anonymous signer. |
| [Capture Clips with the Windows Webcam](#capture-clips-with-the-windows-webcam) | Records six-second MP4 clips locally when the Raspberry Pi camera has poor landmark coverage. |
| [Check Windows Camera Framing](#check-windows-camera-framing) | Opens a live UI that reports whether detected hands stay inside the camera frame. |

## Live HDMI Camera Preview (Viewfinder/Framing Preview)

```powershell
& "$env:WINDIR\System32\OpenSSH\ssh.exe" -t signuser@signpi.local 'XDG_RUNTIME_DIR=/run/user/$(id -u) WAYLAND_DISPLAY=wayland-0 QT_QPA_PLATFORM=wayland rpicam-hello -t 0 --width 1280 --height 720 --qt-preview --fullscreen'
```

## Live Full-Sensor Camera Preview

```powershell
& "$env:WINDIR\System32\OpenSSH\ssh.exe" -t signuser@signpi.local 'XDG_RUNTIME_DIR=/run/user/$(id -u) WAYLAND_DISPLAY=wayland-0 QT_QPA_PLATFORM=wayland rpicam-hello -t 0 --mode 1640:1232:10 --width 1640 --height 1232 --qt-preview --fullscreen'
```

Use this wider 4:3 preview to position the camera. Keep both hands and your
upper body inside the frame. The current recording pipeline remains 1280x720,
so use the preview to leave comfortable space around the hands.

## Update the Raspberry Pi Capture App

```powershell
& "$env:WINDIR\System32\OpenSSH\scp.exe" "C:\Users\ROMEL\Documents\ChatGPT\UCTHESIS\scripts\capture_dataset.py" "signuser@signpi.local:/home/signuser/UCTHESIS/scripts/capture_dataset.py"
```

## Record Labeled FSL Clips

### Set Recording Session ID

Set a new session ID for each recording batch:

```powershell
$signerId = "signer_001"
$sessionId = "session_013"
```

```powershell
& "$env:WINDIR\System32\OpenSSH\ssh.exe" -t signuser@signpi.local "cd /home/signuser/UCTHESIS && XDG_RUNTIME_DIR=/run/user/`$(id -u) WAYLAND_DISPLAY=wayland-0 QT_QPA_PLATFORM=wayland python3 scripts/capture_dataset.py --signer-id $signerId --session-id $sessionId --duration 6 --count 10 --width 1640 --height 1232 --preview"
```

Choose the appropriate sign number from the menu for each clip. Press Enter for the repetition number, perform the complete sign during the six-second recording, then press Enter to accept or type `n` to reject. Use a new session ID for each separate recording batch.

Perform the sign once, then hold the final hand position until the recording
ends. Do not lower or move the hands after completing the sign.

## Register a New Recording Batch

Set the session ID once, then run the commands below for any completed recording batch.

```powershell
$signerId = "signer_001"
$sessionId = "session_012"
```

### Create Windows Batch Folder

Create the Windows destination:

```powershell
New-Item -ItemType Directory -Force "C:\Users\ROMEL\Documents\ChatGPT\UCTHESIS\data\raw\$signerId\$sessionId"
```

### Transfer a Recording Batch

Copy the videos and metadata from the Pi:

```powershell
& "$env:WINDIR\System32\OpenSSH\scp.exe" -r "signuser@signpi.local:/home/signuser/UCTHESIS/data/raw/$signerId/$sessionId" "C:\Users\ROMEL\Documents\ChatGPT\UCTHESIS\data\raw"
```

### Audit a Recording Batch

Audit the new batch:

```powershell
Set-Location "C:\Users\ROMEL\Documents\ChatGPT\UCTHESIS"
& ".\.venv-windows\Scripts\python.exe" ".\scripts\audit_dataset.py" ".\data\raw\$signerId\$sessionId" --allow-missing-labels
```

For a partial batch containing only selected signs, add `--allow-missing-labels`. Use the command without this option when auditing the complete `data/raw` dataset.

### Extract Landmarks

Extract landmarks:

```powershell
wsl /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/.venv-wsl/bin/python /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/scripts/extract_landmarks.py "/mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/data/raw/$signerId/$sessionId" --model /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/hand_landmarker.task --output "/mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/data/landmarks/$signerId/$sessionId" --width 1640 --height 1232
```

### Report Landmark Coverage

Report landmark coverage:

```powershell
wsl /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/.venv-wsl/bin/python /mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/scripts/summarize_landmarks.py "/mnt/c/Users/ROMEL/Documents/ChatGPT/UCTHESIS/data/landmarks/$signerId/$sessionId/manifest.json"
```

The batch passes structural checks when the audit reports `AUDIT PASSED` and
the video and metadata counts match. A clip passes landmark quality when its
coverage is `OK` at 80% or higher. Only `OK` clips should enter training.

## Retake a Failed Sign Batch

When a sign has clips below 80% coverage, keep the original files and record
the same sign again in a fresh session. Use 10 new clips. Set the signer and
session values, then run the general recording command:

```powershell
$signerId = "signer_001"
$sessionId = "session_014"
```

Choose the failed sign from the menu for every clip. Keep both hands visible
throughout the six-second recording. Perform it once, then hold the final hand
position until recording ends. Register and review the new session.

## Record a New Signer

Use a new anonymous signer ID and a fresh session. Record all 10 FSL signs,
with 10 clips per sign, for 100 clips total:

```powershell
$signerId = "signer_002"
$sessionId = "session_001"
```

Run the recording command with `--count 100`. Record 10 clips for each menu
sign before moving to the next sign. Use repetition numbers 1 through 10 for
each sign. Register the session and keep this signer separate when creating
training, validation, and test sets.

```powershell
& "$env:WINDIR\System32\OpenSSH\ssh.exe" -t signuser@signpi.local "cd /home/signuser/UCTHESIS && XDG_RUNTIME_DIR=/run/user/`$(id -u) WAYLAND_DISPLAY=wayland-0 QT_QPA_PLATFORM=wayland python3 scripts/capture_dataset.py --signer-id $signerId --session-id $sessionId --duration 6 --count 100 --preview"
```

## Capture Clips with the Windows Webcam

Use a fresh Windows session ID. The menu contains all 10 FSL signs. For 10
clips of one sign, set `--count 10`, choose that sign each time, and use
repetition numbers 1 through 10.

```powershell
Set-Location "C:\Users\ROMEL\Documents\ChatGPT\UCTHESIS"
& ".\.venv-windows\Scripts\python.exe" ".\scripts\capture_windows.py" --output ".\data\raw_windows" --signer-id signer_001 --session-id windows_session_004 --count 10 --camera 0 --duration 6
```

Keep both hands visible in the Windows camera window. Press `Q` only when you
need to stop the capture. Perform the sign once, then hold the final hand
position until recording ends.

## Check Windows Camera Framing

```powershell
Set-Location "C:\Users\ROMEL\Documents\ChatGPT\UCTHESIS"
& ".\.venv-windows\Scripts\python.exe" ".\scripts\framing_check.py" --camera 0 --task-model ".\hand_landmarker.task"
```

The UI shows `FRAMING GOOD` after 30 recent frames meet the hand-visibility
check. It shows `ADJUST CAMERA` while hands are missing or too close to an
edge. Press `Q` to close the framing window.

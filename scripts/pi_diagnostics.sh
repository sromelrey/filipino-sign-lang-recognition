#!/usr/bin/env bash

# Read-only Raspberry Pi environment report. This script deliberately avoids
# serial numbers, MAC addresses, IP addresses, credentials, and user files.

set -u

section() {
    printf '\n=== %s ===\n' "$1"
}

has_command() {
    command -v "$1" >/dev/null 2>&1
}

print_command_version() {
    local command_name="$1"
    shift

    if has_command "$command_name"; then
        printf '%s: ' "$command_name"
        "$command_name" "$@" 2>&1 | head -n 3
    else
        printf '%s: not installed\n' "$command_name"
    fi
}

section "Report"
printf 'Generated: %s\n' "$(date --iso-8601=seconds 2>/dev/null || date)"
printf 'Script: pi_diagnostics.sh v1\n'

section "Board and operating system"
if [[ -r /proc/device-tree/model ]]; then
    printf 'Board: '
    tr -d '\0' </proc/device-tree/model
    printf '\n'
else
    printf 'Board: unavailable (not running on a device-tree Linux system)\n'
fi
printf 'Kernel: %s\n' "$(uname -sr)"
printf 'Architecture: %s\n' "$(uname -m)"
printf 'CPU cores: %s\n' "$(getconf _NPROCESSORS_ONLN 2>/dev/null || nproc 2>/dev/null || printf 'unknown')"

if [[ -r /etc/os-release ]]; then
    # Only report human-readable OS fields; do not execute the file as shell.
    grep -E '^(PRETTY_NAME|VERSION_CODENAME)=' /etc/os-release || true
else
    printf 'OS release: unavailable\n'
fi

section "Memory, storage, and temperature"
if has_command free; then
    free -h
else
    printf 'free: not installed\n'
fi
df -h . 2>/dev/null || true

if [[ -r /sys/class/thermal/thermal_zone0/temp ]]; then
    awk '{printf "CPU temperature: %.1f C\n", $1 / 1000}' /sys/class/thermal/thermal_zone0/temp
else
    printf 'CPU temperature: unavailable\n'
fi

if has_command vcgencmd; then
    vcgencmd get_throttled 2>&1 || true
else
    printf 'vcgencmd: not installed\n'
fi

section "Camera devices"
camera_devices="$(find /dev -maxdepth 1 -type c -name 'video*' -print 2>/dev/null | sort || true)"
if [[ -n "$camera_devices" ]]; then
    printf '%s\n' "$camera_devices"
else
    printf 'No /dev/video* character devices found.\n'
fi

if has_command rpicam-hello; then
    print_command_version rpicam-hello --version
    printf '\nDetected rpicam cameras:\n'
    rpicam-hello --list-cameras 2>&1 || true
elif has_command libcamera-hello; then
    print_command_version libcamera-hello --version
    printf '\nDetected libcamera cameras:\n'
    libcamera-hello --list-cameras 2>&1 || true
else
    printf 'Neither rpicam-hello nor libcamera-hello is installed.\n'
fi

if has_command v4l2-ctl; then
    printf '\nV4L2 device summary:\n'
    v4l2-ctl --list-devices 2>&1 || true
else
    printf 'v4l2-ctl: not installed\n'
fi

section "Python and vision libraries"
print_command_version python3 --version

if has_command python3; then
    python3 - <<'PY'
from importlib import import_module
from importlib.metadata import PackageNotFoundError, version

packages = ("numpy", "opencv-python", "mediapipe", "picamera2", "tflite-runtime")
for package in packages:
    try:
        print(f"{package}: {version(package)}")
    except PackageNotFoundError:
        print(f"{package}: not installed as a Python distribution")

for module_name in ("cv2", "picamera2"):
    try:
        module = import_module(module_name)
        module_version = getattr(module, "__version__", "import successful")
        print(f"import {module_name}: {module_version}")
    except Exception as error:
        print(f"import {module_name}: failed ({type(error).__name__}: {error})")
PY
fi

section "Relevant Debian packages"
if has_command dpkg-query; then
    dpkg-query -W -f='${binary:Package}\t${Version}\n' \
        'python3-picamera2' 'python3-opencv' 'rpicam-apps*' 'libcamera*' \
        2>/dev/null || true
else
    printf 'dpkg-query: not installed\n'
fi

section "Optional accelerators"
if has_command lspci; then
    accelerator_lines="$(lspci 2>/dev/null | grep -Ei 'hailo|coral|neural|accelerator' || true)"
    if [[ -n "$accelerator_lines" ]]; then
        printf '%s\n' "$accelerator_lines"
    else
        printf 'No recognized PCIe AI accelerator found.\n'
    fi
else
    printf 'lspci: not installed\n'
fi

section "Diagnostic complete"
printf 'Return this complete output to the developer.\n'


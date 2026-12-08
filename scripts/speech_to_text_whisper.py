#!/usr/bin/env python3
"""Record a short microphone sample and transcribe it locally with Whisper."""

from __future__ import annotations

import argparse
import tempfile
import wave
from pathlib import Path

import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=int, default=5)
    parser.add_argument("--model", default="tiny.en", help="tiny.en, base.en, or small.en")
    parser.add_argument("--language", default="en")
    args = parser.parse_args()
    rate = 16_000
    print(f"Loading Whisper model {args.model}...")
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    print(f"Speak now. Recording for {args.seconds} seconds...")
    audio = sd.rec(args.seconds * rate, samplerate=rate, channels=1, dtype="int16")
    sd.wait()
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp:
        wav_path = Path(temp.name)
    with wave.open(str(wav_path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(rate)
        output.writeframes(np.asarray(audio, dtype=np.int16).tobytes())
    segments, info = model.transcribe(str(wav_path), language=args.language,
                                      vad_filter=True, beam_size=5)
    results = list(segments)
    wav_path.unlink(missing_ok=True)
    text = " ".join(segment.text.strip() for segment in results).strip()
    if not text:
        print("NO_SPEECH_DETECTED")
        return 0
    print(f"TEXT: {text}")
    print(f"LANGUAGE: {info.language}")
    print(f"AVERAGE_LOGPROB: {sum(s.avg_logprob for s in results) / len(results):.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

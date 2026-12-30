"""Soft synthesized end-of-break chime using Windows built-in winsound."""

from __future__ import annotations

import io
import math
import struct
import sys
import wave
from functools import lru_cache


@lru_cache(maxsize=1)
def build_soft_chime_wav() -> bytes:
    """Synthesize a calm, low-volume two-tone chime as in-memory 16-bit WAV."""
    sample_rate = 44100
    notes = [
        (523.25, 0.00, 0.45, 0.16),  # C5 gentle chime
        (659.25, 0.16, 0.55, 0.14),  # E5 warm resolution
    ]
    total_duration = 0.78
    total_samples = int(sample_rate * total_duration)
    buffer = [0.0] * total_samples

    for freq, start_s, dur_s, amp in notes:
        start_idx = int(start_s * sample_rate)
        note_samples = int(dur_s * sample_rate)
        attack_samples = max(1, int(0.025 * sample_rate))
        for i in range(note_samples):
            idx = start_idx + i
            if idx >= total_samples:
                break
            t = i / sample_rate
            attack = min(1.0, i / attack_samples)
            decay = math.exp(-5.5 * (t / dur_s))
            # Pure fundamental + subtle octave overtone for a soft bell feel
            sample = (
                0.85 * math.sin(2.0 * math.pi * freq * t)
                + 0.15 * math.sin(2.0 * math.pi * (freq * 2.0) * t)
            )
            buffer[idx] += amp * attack * decay * sample

    pcm = bytearray()
    for value in buffer:
        clamped = max(-1.0, min(1.0, value))
        pcm.extend(struct.pack("<h", int(clamped * 32767)))

    out = io.BytesIO()
    with wave.open(out, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(pcm))
    return out.getvalue()


def play_end_chime(enabled: bool = True) -> bool:
    """Play the soft end-of-break chime asynchronously on Windows."""
    if not enabled:
        return False
    if sys.platform != "win32":
        return False
    try:
        import winsound

        winsound.PlaySound(
            build_soft_chime_wav(),
            winsound.SND_MEMORY | winsound.SND_ASYNC,
        )
        return True
    except RuntimeError:
        return False

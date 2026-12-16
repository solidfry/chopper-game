"""
Makes the AA truck's engine loop: a slow eight-cylinder diesel with a rattle, an exhaust note and a little turbo whine.
No recording in the sound library fits (16 Dec 2026), so it is made from pulses and noise. The loop has no seam: every part
repeats a whole number of times in it. The game raises the pitch with the speed (GroundVehicleLookSystem).
    python Tools/Audio/truck_engine.py
"""
import os
import wave

import numpy as np

RATE = 44100
SECONDS = 4.0
CYCLES = 22             # engine cycles in the loop; 8 shots each = 44 shots a second
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Chopper", "Audio", "SFX", "Ground",
                   "TruckEngine_Loop.wav")

rng = np.random.default_rng(7)
n = int(RATE * SECONDS)
freqs = np.fft.rfftfreq(n, 1 / RATE)


def shape(signal, curve):
    """Filters round the end of the loop, so the loop has no seam."""
    return np.fft.irfft(np.fft.rfft(signal) * curve, n)


def band(low, high, order=2):
    f = np.maximum(freqs, 1e-3)
    return 1 / (1 + (low / f) ** (2 * order)) / (1 + (f / high) ** (2 * order))


def resonance(centre, width):
    return 1 / (1 + ((freqs - centre) / width) ** 2)


def level(signal, rms):
    return signal * rms / np.sqrt(np.mean(signal ** 2))


# Each cylinder has its own strength and timing: that uneven beat is what makes it a diesel and not a tone.
strength = rng.uniform(0.6, 1.0, 8)
timing = rng.uniform(-0.04, 0.04, 8)
shots = np.zeros(n)
gate = np.zeros(n)
for k in range(CYCLES * 8):
    at = (k + timing[k % 8]) / (CYCLES * 8) * n + rng.normal(0, 12)
    power = strength[k % 8] * rng.uniform(0.85, 1.1)
    shots[int(at) % n] += power
    span = (np.arange(900) + int(at)) % n
    gate[span] = np.maximum(gate[span], power * np.exp(-np.arange(900) / 220))

noise = rng.normal(size=n)
exhaust = shape(shots, band(35, 260) * (1 + 3 * resonance(88, 18) + 2 * resonance(176, 30)))
knock = shape(noise * gate, band(700, 3200) * (1 + 2 * resonance(1400, 250)))
breath = shape(noise, band(120, 900, 1))
t = np.arange(n) / RATE
whine = np.sin(2 * np.pi * 1180 * t + 0.6 * np.sin(2 * np.pi * 1.5 * t))

mix = level(exhaust, 0.2) + level(knock, 0.045) + level(breath, 0.04) + level(whine, 0.005)
mix = np.tanh(mix * 1.6)
mix *= 0.8 / np.max(np.abs(mix))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with wave.open(OUT, "wb") as out:
    out.setnchannels(1)
    out.setsampwidth(2)
    out.setframerate(RATE)
    out.writeframes((mix * 32767).astype("<i2").tobytes())
print(f"{os.path.normpath(OUT)}: rms {np.sqrt(np.mean(mix ** 2)):.3f}, seam step {abs(mix[0] - mix[-1]):.3f}")

"""Generate the Murmuration voice: granular hiss / flutter, seamless mono loop (offline tool, NOT used at runtime).

Hundreds of short "grains" (bursts of high, noise-like partial clusters on the 1/16 Hz grid) at random times with
wrap-around placement, density swelling twice per loop, over a faint airy bed. Sounds like wings / a flock rushing past.

Usage: python Tools/gen_murmur.py [out.wav]
"""
import sys
import wave

import numpy as np

SR = 48000
LOOP_SEC = 16.0
GRID = 1.0 / LOOP_SEC
GRAINS = 900
GRAIN_SEC = (0.015, 0.06)
F_LO, F_HI = 1800.0, 9000.0
SEED = 13


def main(out_path):
    n = int(SR * LOOP_SEC)
    rng = np.random.default_rng(SEED)
    sig = np.zeros(n)
    # density envelope (2 swells per loop) used to bias grain start times
    times = []
    while len(times) < GRAINS:
        t0 = rng.uniform(0, LOOP_SEC)
        if rng.random() < 0.35 + 0.65 * (0.5 - 0.5 * np.cos(2 * np.pi * 2 * t0 / LOOP_SEC)):
            times.append(t0)
    for t0 in times:
        L = int(SR * rng.uniform(*GRAIN_SEC))
        et = np.arange(L) / SR
        win = np.sin(np.pi * np.arange(L) / L) ** 2
        g = np.zeros(L)
        for _ in range(6):
            f = round(np.exp(rng.uniform(np.log(F_LO), np.log(F_HI))) / GRID) * GRID
            g += np.sin(2 * np.pi * f * et + rng.uniform(0, 2 * np.pi))
        idx = (int(t0 * SR) + np.arange(L)) % n
        sig[idx] += g * win * rng.uniform(0.3, 1.0)
    t = np.arange(n) / SR
    bed = np.zeros(n)
    for _ in range(60):
        f = round(np.exp(rng.uniform(np.log(2500), np.log(7000))) / GRID) * GRID
        bed += np.sin(2 * np.pi * f * t + rng.uniform(0, 2 * np.pi))
    sig = sig / np.max(np.abs(sig)) + 0.08 * bed / np.max(np.abs(bed))
    sig = sig / np.max(np.abs(sig)) * 10 ** (-6 / 20)
    pcm = (sig * 32767).astype(np.int16)
    with wave.open(out_path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(out_path, 'grains', len(times))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'SW_MurmurHiss.wav')

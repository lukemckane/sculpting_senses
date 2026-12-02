"""Generate the Tendril voice: a sweeping filtered texture, seamless mono loop (offline tool, NOT used at runtime).

A dense bed of sine partials (on a 1/16 Hz grid, random phases, so it sounds noise-like but is exactly periodic) passes
through a "moving band-pass": each partial's gain follows a Gaussian window (in log-frequency) whose centre sweeps up and
down with an LFO that completes whole cycles in the loop. Result: a breathy filter sweep, light bass.

Usage: python Tools/gen_tendril.py [out.wav]
"""
import sys
import wave

import numpy as np

SR = 48000
LOOP_SEC = 16.0
GRID = 1.0 / LOOP_SEC
PARTIALS = 220
F_LO, F_HI = 180.0, 5200.0
SWEEP_LO, SWEEP_HI = 320.0, 2600.0
SWEEP_CYCLES = 2            # full up/down sweeps per loop
BAND_OCT = 0.45             # band width in octaves (std dev)
SEED = 11


def main(out_path):
    n = int(SR * LOOP_SEC)
    t = np.arange(n) / SR
    rng = np.random.default_rng(SEED)
    freqs = np.exp(rng.uniform(np.log(F_LO), np.log(F_HI), PARTIALS))
    freqs = np.round(freqs / GRID) * GRID                # snap to loop grid -> periodic
    phases = rng.uniform(0, 2 * np.pi, PARTIALS)
    lfo = 0.5 - 0.5 * np.cos(2 * np.pi * SWEEP_CYCLES * t / LOOP_SEC)
    centre = np.exp(np.log(SWEEP_LO) + (np.log(SWEEP_HI) - np.log(SWEEP_LO)) * lfo)
    sig = np.zeros(n)
    for f, ph in zip(freqs, phases):
        octs = np.log2(f / centre)
        gain = np.exp(-0.5 * (octs / BAND_OCT) ** 2)
        sig += gain * np.sin(2 * np.pi * f * t + ph) / np.sqrt(f / F_LO)
    sig = sig / np.max(np.abs(sig)) * 10 ** (-5 / 20)
    pcm = (sig * 32767).astype(np.int16)
    with wave.open(out_path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    d = np.abs(np.diff(pcm.astype(int)))
    print(out_path, 'samples', n, 'seam', abs(int(pcm[0]) - int(pcm[-1])), 'p99 step', int(np.percentile(d, 99)))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'SW_TendrilSweep.wav')

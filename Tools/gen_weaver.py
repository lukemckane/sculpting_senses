"""Generate the Weaver voice: sparse plucked notes, seamless mono loop (offline tool, NOT used at runtime).

Plucked-string tones (harmonics with brightness that decays faster in the upper partials) on a D minor pentatonic
(snapped to the 1/16 Hz loop grid), placed sparsely with wrap-around indexing so the loop is seamless. Mostly silence:
"the sparse, plucked part of the score".

Usage: python Tools/gen_weaver.py [out.wav]
"""
import sys
import wave

import numpy as np

SR = 48000
LOOP_SEC = 16.0
GRID = 1.0 / LOOP_SEC
NOTES = [293.66, 349.23, 392.0, 440.0, 523.25, 587.33]   # D4 F4 G4 A4 C5 D5
PLUCKS = 8
DECAY = 1.6
SEED = 9


def main(out_path):
    n = int(SR * LOOP_SEC)
    rng = np.random.default_rng(SEED)
    sig = np.zeros(n)
    length = int(SR * DECAY * 4)
    et = np.arange(length) / SR
    attack = 1 - np.exp(-et / 0.002)
    for _ in range(PLUCKS):
        f = round(rng.choice(NOTES) / GRID) * GRID
        tone = np.zeros(length)
        for k in range(1, 9):
            tone += np.sin(2 * np.pi * f * k * et) * np.exp(-et * (1.0 / DECAY) * (1 + 0.8 * (k - 1))) / k
        tone *= attack * rng.uniform(0.5, 1.0)
        idx = (int(rng.uniform(0, n)) + np.arange(length)) % n
        sig[idx] += tone
    sig = sig / np.max(np.abs(sig)) * 10 ** (-4 / 20)
    pcm = (sig * 32767).astype(np.int16)
    with wave.open(out_path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    d = np.abs(np.diff(pcm.astype(int)))
    print(out_path, 'seam', abs(int(pcm[0]) - int(pcm[-1])), 'p99 step', int(np.percentile(d, 99)))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'SW_WeaverPlucks.wav')

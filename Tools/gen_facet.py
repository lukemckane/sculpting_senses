"""Generate the Facet voice: glassy tones, seamless mono loop (offline tool, NOT used at runtime).

Struck-glass partial ratios (1, 2.32, 4.25, 6.63) on a bright open chord (E5, B5, F#6, snapped to the 1/16 Hz loop grid),
re-struck softly at loop-periodic times (wrap-around placement) over a quiet sustained bed of the same chord with a slow
shimmer. At runtime the entity detunes it via the AudioComponent pitch when the viewer is off the sweet spot, and it resolves
when aligned.

Usage: python Tools/gen_facet.py [out.wav]
"""
import sys
import wave

import numpy as np

SR = 48000
LOOP_SEC = 16.0
GRID = 1.0 / LOOP_SEC
CHORD = [659.25, 987.75, 1479.98]
RATIOS = [(1.0, 1.0), (2.32, 0.45), (4.25, 0.22), (6.63, 0.1)]
STRIKES = 7
DECAY = 2.2
SHIMMER_HZ = 0.25
SEED = 5


def snap(f):
    return round(f / GRID) * GRID


def main(out_path):
    n = int(SR * LOOP_SEC)
    t = np.arange(n) / SR
    tau = 2 * np.pi
    bed = np.zeros(n)
    for f in CHORD:
        bed += np.sin(tau * snap(f) * t) + 0.3 * np.sin(tau * snap(f * 2.0) * t)
    bed *= 0.25 * (0.8 + 0.2 * np.sin(tau * SHIMMER_HZ * t))
    rng = np.random.default_rng(SEED)
    hits = np.zeros(n)
    length = int(SR * DECAY * 4)
    et = np.arange(length) / SR
    env = np.exp(-et / DECAY) * (1 - np.exp(-et / 0.003))
    for _ in range(STRIKES):
        f = snap(rng.choice(CHORD))
        tone = sum(a * np.sin(tau * f * r * et) * np.exp(-et * (r - 1) * 0.6) for r, a in RATIOS) * env * rng.uniform(0.4, 0.8)
        idx = (int(rng.uniform(0, n)) + np.arange(length)) % n
        hits[idx] += tone
    sig = bed + hits
    sig = sig / np.max(np.abs(sig)) * 10 ** (-5 / 20)
    pcm = (sig * 32767).astype(np.int16)
    with wave.open(out_path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    d = np.abs(np.diff(pcm.astype(int)))
    print(out_path, 'seam', abs(int(pcm[0]) - int(pcm[-1])), 'p99 step', int(np.percentile(d, 99)))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'SW_FacetGlass.wav')

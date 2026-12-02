"""Generate the Choir voice as a seamless mono loop (offline tool, NOT used at runtime).

Soft vocal-ish pad: a detuned chord (A3, C4+, E4+, B4+ - frequencies on a 1/16 Hz grid so every partial completes an integer
number of cycles in LOOP_SEC) whose harmonics are shaped by two "ah" formant bumps, slow breathing swell, plus sparse
bell-like plinks placed with circular (wrap-around) indexing so the loop point stays seamless. Lighter bass than the Monolith.

Usage: python Tools/gen_choir.py [out.wav]
"""
import sys
import wave

import numpy as np

SR = 48000
LOOP_SEC = 16.0
CHORD = [220.0, 261.625, 329.625, 493.875]   # all multiples of 1/16 Hz
DETUNE = 0.25                                 # second voice per note -> slow chorus beating
FORMANTS = [(730.0, 160.0), (1090.0, 200.0)]  # "ah" (centre Hz, width Hz)
HARMONICS = 10
BREATH_HZ = 0.125                             # 2 swells per loop
PLINK_NOTES = [880.0, 1046.5, 1318.5, 1760.0]
PLINK_COUNT = 9
PLINK_DECAY = 0.9                             # seconds (e-folding)
SEED = 7


def formant_gain(f):
    g = 0.15
    for c, w in FORMANTS:
        g += np.exp(-0.5 * ((f - c) / w) ** 2)
    return g


def main(out_path):
    n = int(SR * LOOP_SEC)
    t = np.arange(n) / SR
    tau = 2 * np.pi
    pad = np.zeros(n)
    for f0 in CHORD:
        for f in (f0, f0 + DETUNE):
            for k in range(1, HARMONICS + 1):
                fk = f * k
                if fk > 4000:
                    break
                pad += formant_gain(fk) * np.sin(tau * fk * t) / k
    breath = 0.75 + 0.25 * np.sin(tau * BREATH_HZ * t)
    pad *= breath
    pad /= np.max(np.abs(pad))

    rng = np.random.default_rng(SEED)
    plinks = np.zeros(n)
    length = int(SR * PLINK_DECAY * 5)
    env_t = np.arange(length) / SR
    env = np.exp(-env_t / PLINK_DECAY) * (1 - np.exp(-env_t / 0.004))
    for _ in range(PLINK_COUNT):
        start = int(rng.uniform(0, n))
        f = rng.choice(PLINK_NOTES)
        tone = (np.sin(tau * f * env_t) + 0.3 * np.sin(tau * f * 2.76 * env_t)) * env * rng.uniform(0.25, 0.5)
        idx = (start + np.arange(length)) % n          # wrap around -> seamless loop
        plinks[idx] += tone
    sig = 0.8 * pad + 0.35 * plinks
    sig = sig / np.max(np.abs(sig)) * 10 ** (-4 / 20)
    pcm = (sig * 32767).astype(np.int16)
    with wave.open(out_path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(out_path, 'samples', n, 'seam delta', int(pcm[0]) - int(pcm[-1]))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'SW_ChoirPad.wav')

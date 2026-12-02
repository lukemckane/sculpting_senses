"""Generate the Monolith drone as a seamless mono loop (offline tool, NOT used at runtime).

Low fundamental (~50 Hz, slightly detuned pair for slow beating) + a band-limited saw an octave+fifth up
(3x, 150 Hz) with a soft roll-off, under slow amplitude pulses. Every frequency completes an integer number
of cycles in LOOP_SEC, so the loop point is seamless. Strong low end on purpose (SubPack).

Usage: python Tools/gen_drone.py [out.wav]
"""
import sys
import wave

import numpy as np

SR = 48000
LOOP_SEC = 16.0
F0 = 50.0            # fundamental (50*16 = 800 cycles)
F0_DETUNE = 50.25    # beating partner (804 cycles) -> 0.25 Hz beat
SAW_F = 150.0        # octave + fifth
SAW_HARMONICS = 7    # band-limited, gentle roll-off acts as a low-pass
PULSE_HZ = 0.25      # slow amplitude pulse (4 per loop)
PULSE_DEPTH = 0.35


def main(out_path: str) -> None:
    n = int(SR * LOOP_SEC)
    t = np.arange(n) / SR
    tau = 2 * np.pi
    sub = 0.6 * np.sin(tau * F0 * t) + 0.4 * np.sin(tau * F0_DETUNE * t)
    saw = np.zeros(n)
    for k in range(1, SAW_HARMONICS + 1):
        saw += ((-1) ** (k + 1)) * np.sin(tau * SAW_F * k * t) / (k ** 1.6)
    pulse = 1.0 - PULSE_DEPTH * (0.5 + 0.5 * np.cos(tau * PULSE_HZ * t))
    sig = (0.8 * sub + 0.22 * saw) * pulse
    sig = sig / np.max(np.abs(sig)) * 10 ** (-3 / 20)   # -3 dBFS peak
    pcm = (sig * 32767).astype(np.int16)
    with wave.open(out_path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    # seam check: first and last samples continue smoothly
    print(out_path, 'samples', n, 'seam delta', int(pcm[0]) - int(pcm[-1]))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'SW_MonolithDrone.wav')

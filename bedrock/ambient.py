"""Generate the seamless Elisar ambience loop (dev tool, run once).

The loop is built only from periodic components (frequencies quantised to whole
cycles over the clip length, FFT-noise, integer-cycle LFOs), so it loops without
a click. Regenerate with: .venv-tools/bin/python bedrock/ambient.py
"""
import numpy as np
import soundfile as sf
from pathlib import Path

SR = 44100
DUR = 32.0
N = int(SR * DUR)
t = np.arange(N) / SR


def periodic(freq):
    """Snap a frequency to the nearest whole number of cycles in the loop."""
    return round(freq * DUR) / DUR


def lfo(cycles, phase=0.0):
    return 0.5 + 0.5 * np.sin(2 * np.pi * cycles * t / DUR + phase)


def voice(freq, amp, phase):
    f = periodic(freq)
    drift = 1.0 + 0.0009 * np.sin(2 * np.pi * 2 * t / DUR + phase)
    return amp * np.sin(2 * np.pi * f * drift * t + phase)


def main():
    # Warm D-add9 choir: D3, A3, D4, F#4, E5.
    layers = [(146.83, 0.30, 0.0), (220.0, 0.24, 1.1), (293.66, 0.20, 2.2),
              (369.99, 0.13, 0.7), (659.25, 0.05, 1.9)]
    left = sum(voice(f, a, p) for f, a, p in layers)
    right = sum(voice(f, a, p + 0.35) for f, a, p in layers)
    # Slow breathing of the whole pad.
    breath = 0.72 + 0.28 * lfo(3)
    left *= breath
    right *= breath
    # Periodic 1/f wind, decorrelated between channels.
    rng = np.random.default_rng(11)
    for channel in (left, right):
        spec = (rng.normal(size=N) + 1j * rng.normal(size=N)) / np.maximum(np.arange(N), 1) ** 0.85
        noise = np.fft.irfft(spec, n=N)
        noise /= max(np.max(np.abs(noise)), 1e-9)
        channel += 0.055 * noise * (0.55 + 0.45 * lfo(1, 0.4))
    # Four distant bell strikes, one per 8 s, fully inside the loop.
    for strike in range(4):
        start = int(strike * 8.0 * SR)
        length = int(6.0 * SR)
        env = np.exp(-np.linspace(0, 5.5, length))
        bell_t = np.arange(length) / SR
        bell = (0.10 * np.sin(2 * np.pi * 880 * bell_t) + 0.05 * np.sin(2 * np.pi * 1320 * bell_t)) * env
        left[start:start + length] += bell
        right[start:start + length] += bell * 0.7
    # Gentle saturation, then normalise to a quiet bed.
    mix = np.tanh(np.stack([left, right], axis=1) * 0.8)
    mix /= max(np.max(np.abs(mix)), 1e-9)
    mix *= 0.16
    out = Path(__file__).parent / 'assets/elisar_ambient.ogg'
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out), mix.astype(np.float32), SR, format='OGG', subtype='VORBIS')
    print(out, out.stat().st_size, 'bytes', DUR, 's')


if __name__ == '__main__':
    main()

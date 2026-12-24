"""Signal sources used across the lectures.

Synthetic generators are deterministic (seeded) so every visitor sees the same
picture, and each docstring says whether the data is simulated or measured.
"""

from __future__ import annotations

import io
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA = ROOT / "data"

ECG_FS = 360.0  # Hz, the sampling rate of the classic MIT-BIH recordings


# --------------------------------------------------------------------------
# 1-D signals
# --------------------------------------------------------------------------
# (amplitude [mV], centre relative to the R peak [s], width sigma [s])
_ECG_WAVES = {
    "P": (0.12, -0.180, 0.022),
    "Q": (-0.12, -0.035, 0.008),
    "R": (1.00, 0.000, 0.009),
    "S": (-0.22, 0.032, 0.010),
    "T": (0.28, 0.240, 0.042),
}


def ecg(duration: float = 6.0, fs: float = ECG_FS, bpm: float = 70.0, first_beat: float = 0.45):
    """Synthetic ECG [mV]: each beat is a sum of five Gaussian bumps (P, Q, R, S, T).

    Simulated, not a recording.  Returns (t, s, beat_times).
    """
    t = np.arange(int(round(duration * fs))) / fs
    rr = 60.0 / bpm
    beats = np.arange(first_beat, duration + rr, rr)
    s = np.zeros_like(t)
    for tb in beats:
        for amp, centre, width in _ECG_WAVES.values():
            s += amp * np.exp(-0.5 * ((t - tb - centre) / width) ** 2)
    return t, s, beats[beats < duration]


def river_temperature(days: float = 5.0, per_day: int = 96, seed: int = 7):
    """Synthetic river temperature [deg C], sampled every 15 minutes.

    A daily cycle that peaks mid-afternoon, a slow weather trend and a little
    measurement noise.  Simulated.  Returns (t_days, temperature).
    """
    rng = np.random.default_rng(seed)
    t = np.arange(int(round(days * per_day))) / per_day
    daily = 2.4 * np.sin(2.0 * np.pi * (t - 0.375))  # maximum at 15:00
    weather = 1.3 * np.sin(2.0 * np.pi * t / 6.5 + 0.8)
    noise = 0.12 * rng.standard_normal(t.size)
    return t, 14.0 + daily + weather + noise


def note(freq: float = 220.0, duration: float = 1.2, fs: int = 8000):
    """A plucked-string-like tone: a fundamental plus decaying harmonics.

    Returns (t, x) with |x| <= 1.  Simulated.
    """
    t = np.arange(int(round(duration * fs))) / fs
    x = np.zeros_like(t)
    for k, amp in enumerate((1.0, 0.55, 0.30, 0.18, 0.08), start=1):
        if k * freq < fs / 2:
            x += amp * np.exp(-1.6 * k * t) * np.sin(2.0 * np.pi * k * freq * t)
    attack = np.minimum(t / 0.008, 1.0)
    x *= attack
    return t, x / np.max(np.abs(x))


def melody(fs: int = 8000, note_len: float = 0.32):
    """Four plucked notes (C4 E4 G4 C5) followed by silence, for the echo demo."""
    freqs = (261.63, 329.63, 392.00, 523.25)
    parts = [note(f, note_len, fs)[1] for f in freqs]
    x = np.concatenate(parts + [np.zeros(int(0.9 * fs))])
    return np.arange(x.size) / fs, x


def test_pattern(n: int = 120):
    """A short test input with a flat step, a ramp and a single spike."""
    x = np.zeros(n)
    x[15:40] = 1.0
    x[55:80] = np.linspace(0.0, 1.5, 25)
    x[80:90] = 1.5
    x[100] = 2.0
    return np.arange(n), x


def wav_bytes(x, fs: int, peak: float = 0.35) -> bytes:
    """Encode a mono signal as 16-bit PCM WAV with a fixed loudness scale.

    ``x`` is expected in [-1, 1]; it is multiplied by ``peak`` and clipped, so
    two clips made with the same ``peak`` keep their relative loudness.
    """
    data = np.clip(np.asarray(x, dtype=float) * peak, -1.0, 1.0)
    pcm = (data * 32767.0).astype("<i2")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(int(fs))
        w.writeframes(pcm.tobytes())
    return buf.getvalue()


@lru_cache(maxsize=1)
def sunspots():
    """Yearly mean sunspot numbers 1700-2008 (measured; NOAA NGDC, public domain).

    Returns (years, counts).
    """
    arr = np.loadtxt(DATA / "sunspots_yearly.csv", delimiter=",", comments="#", skiprows=3)
    return arr[:, 0].astype(int), arr[:, 1].astype(float)


# --------------------------------------------------------------------------
# 2-D and 3-D signals
# --------------------------------------------------------------------------
@lru_cache(maxsize=1)
def eyechart() -> np.ndarray:
    """Synthetic eye-chart test image as a float array in [0, 1] (rows x cols)."""
    from PIL import Image

    with Image.open(ASSETS / "eyechart.png") as im:
        return np.asarray(im.convert("L"), dtype=float) / 255.0


@lru_cache(maxsize=1)
def movie(frames: int = 48, h: int = 48, w: int = 64) -> np.ndarray:
    """A tiny synthetic video f[k, m, n] in [0, 1]: a bright blob circling a static scene."""
    yy, xx = np.meshgrid(np.arange(h), np.arange(w), indexing="ij")
    background = 0.18 + 0.22 * (xx / (w - 1)) + 0.10 * np.sin(2.0 * np.pi * yy / h)
    out = np.empty((frames, h, w))
    for k in range(frames):
        ang = 2.0 * np.pi * k / frames
        cy = h / 2 + 0.28 * h * np.sin(ang)
        cx = w / 2 + 0.32 * w * np.cos(ang)
        blob = 0.75 * np.exp(-((yy - cy) ** 2 + (xx - cx) ** 2) / (2.0 * 4.2**2))
        out[k] = np.clip(background + blob, 0.0, 1.0)
    return out

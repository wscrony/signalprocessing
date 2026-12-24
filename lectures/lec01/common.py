"""Scenarios shared by several sections of lecture 1.

Each function fixes the numbers of one running example (ECG, blurred image,
radar) so the overview, the simulators and the worked examples all agree.
"""

from __future__ import annotations

import numpy as np
import streamlit as st

from sp import dsp, signals

KEY = "lec01"  # session/query key of this lecture's section tabs

# Section labels (also the values of ?lec01=... in the URL)
OVERVIEW = "큰 그림"
SIGNAL = "Signal"
PROCESSING = "Signal processing"
NOISE = "① Noise 제거"
DISTORTION = "② Distortion 보정"
EXTRACTION = "③ 정보 추출"
MODEL = "Model"
MATH = "수학"
SUMMARY = "정리"
QUIZ = "Quiz"

# ---- ECG -------------------------------------------------------------------
ECG_FS = signals.ECG_FS
ECG_MARGIN = 20  # samples ignored at each end when scoring (largest half-window)
MA_SIZES = np.arange(1, 42, 2)


def ecg_case(sigma: float, seed: int, duration: float = 6.0, bpm: float = 70.0):
    """Clean synthetic ECG s, and the measurement x = s + white noise."""
    t, s, beats = signals.ecg(duration=duration, bpm=bpm)
    rng = np.random.default_rng(seed)
    x = s + sigma * rng.standard_normal(t.size)
    return t, s, x, beats


# ---- Blurred image -----------------------------------------------------------
def make_psf(kind: str, size: float):
    """Point spread function for ``kind`` in {"gaussian", "motion"}."""
    shape = signals.eyechart().shape
    if kind == "motion":
        return dsp.motion_psf(shape, int(round(size)))
    return dsp.gaussian_psf(shape, float(size))


@st.cache_data(show_spinner=False)
def blur_case(kind: str, size: float, noise: float, seed: int):
    """Original image f and the observation g = blur(f) + noise."""
    f = signals.eyechart()
    rng = np.random.default_rng(seed)
    g = dsp.blur(f, make_psf(kind, size)) + noise * rng.standard_normal(f.shape)
    return f, g


@st.cache_data(show_spinner=False)
def restore_case(kind: str, size: float, noise: float, seed: int, assumed_size: float, lam: float):
    """Restoration of blur_case(...) assuming a blur of ``assumed_size``."""
    _, g = blur_case(kind, size, noise, seed)
    return dsp.restore(g, make_psf(kind, assumed_size), lam)


# ---- Radar -----------------------------------------------------------------------
RADAR_FS = 2.0e6  # sampling rate [Hz]
RADAR_N = 1600  # samples per record (800 microseconds)
PULSE_WIDTH = 100e-6  # [s]
PULSE_F0, PULSE_F1 = 50e3, 350e3  # chirp start / end frequency [Hz]
RADAR_FC = 10e9  # carrier [Hz] -> wavelength 3 cm
DOPPLER_FS = 200e3  # sampling rate of the Doppler record [Hz]
DOPPLER_IF = 50e3  # intermediate frequency [Hz]


def radar_template():
    """Samples of the transmitted pulse p[n]."""
    n = int(round(PULSE_WIDTH * RADAR_FS))
    return dsp.chirp_pulse(np.arange(n) / RADAR_FS, PULSE_WIDTH, PULSE_F0, PULSE_F1)


def radar_case(range_m: float, sigma: float, seed: int, amplitude: float = 1.0):
    """Simulate one echo and estimate the range from the correlation peak.

    Returns a dict with time axis t [s], received r, template p, correlation c,
    lag axis [s], and the estimates tau_hat [s] and range_hat [m].
    """
    t = np.arange(RADAR_N) / RADAR_FS
    tau = dsp.delay_from_range(range_m)
    rng = np.random.default_rng(seed)
    echo = amplitude * dsp.chirp_pulse(t - tau, PULSE_WIDTH, PULSE_F0, PULSE_F1)
    r = echo + sigma * rng.standard_normal(t.size)
    p = radar_template()
    c = dsp.matched_filter(r, p)
    k = int(np.argmax(c))
    tau_hat = dsp.parabolic_peak(c, k) / RADAR_FS
    return {
        "t": t,
        "r": r,
        "echo": echo,
        "p": p,
        "c": c,
        "lag": np.arange(c.size) / RADAR_FS,
        "tau": tau,
        "tau_hat": tau_hat,
        "range_hat": dsp.range_from_delay(tau_hat),
    }


def doppler_case(velocity: float, sigma: float, seed: int, duration: float):
    """Simulate a Doppler-shifted tone and estimate the radial velocity.

    Returns a dict with the record r, candidate velocities v, their match
    scores, and the estimate v_hat [m/s].
    """
    lam = dsp.C_LIGHT / RADAR_FC
    n = np.arange(int(round(duration * DOPPLER_FS)))
    fd = dsp.doppler_from_velocity(velocity, RADAR_FC)
    rng = np.random.default_rng(seed)
    phase0 = rng.uniform(0.0, 2.0 * np.pi)
    r = np.cos(2.0 * np.pi * (DOPPLER_IF + fd) * n / DOPPLER_FS + phase0) + sigma * rng.standard_normal(n.size)
    v = np.arange(-400.0, 400.5, 1.0)
    score = dsp.tone_match(r, DOPPLER_FS, DOPPLER_IF + 2.0 * v / lam)
    k = int(np.argmax(score))
    v_hat = float(np.interp(dsp.parabolic_peak(score, k), np.arange(v.size), v))
    return {
        "n": n,
        "r": r,
        "v": v,
        "score": score,
        "v_hat": v_hat,
        "fd": fd,
        "lam": lam,
        "resolution": lam / (2.0 * duration),
    }


def lab_diagram(markup: str) -> None:
    """Like sp.diagram.render, keep our generated SVG and its labels in one HTML block."""
    st.markdown(markup.strip().replace("\n", " "), unsafe_allow_html=True)

"""Numerical building blocks for the simulators.

Everything here is plain NumPy and free of Streamlit, so each function can be
unit-tested and reused by later lectures.
"""

from __future__ import annotations

import numpy as np

# The worked examples use the rounded value, so the simulators do too.
C_LIGHT = 3.0e8  # speed of light [m/s]


# --------------------------------------------------------------------------
# Basic measures
# --------------------------------------------------------------------------
def rmse(a, b) -> float:
    """Root-mean-square error between two arrays of the same shape."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    return float(np.sqrt(np.mean((a - b) ** 2)))


def snr_db(clean, observed) -> float:
    """SNR in dB: power of the clean signal over power of (observed - clean)."""
    clean = np.asarray(clean, dtype=float)
    err = np.asarray(observed, dtype=float) - clean
    p_err = float(np.sum(err**2))
    p_sig = float(np.sum(clean**2))
    if p_err == 0.0:
        return float("inf")
    if p_sig == 0.0:
        return float("-inf")
    return 10.0 * np.log10(p_sig / p_err)


def psnr_db(reference, estimate, peak: float = 1.0) -> float:
    """Peak SNR in dB for images scaled to [0, peak]."""
    mse = float(np.mean((np.asarray(reference, float) - np.asarray(estimate, float)) ** 2))
    if mse == 0.0:
        return float("inf")
    return 10.0 * np.log10(peak**2 / mse)


def parabolic_peak(values, k: int) -> float:
    """Sub-sample position of a peak near index k (3-point parabola fit)."""
    values = np.asarray(values, dtype=float)
    if k <= 0 or k >= len(values) - 1:
        return float(k)
    a, b, c = values[k - 1], values[k], values[k + 1]
    denom = a - 2.0 * b + c
    if denom == 0.0:
        return float(k)
    return float(k + 0.5 * (a - c) / denom)


# --------------------------------------------------------------------------
# Simple systems
# --------------------------------------------------------------------------
def moving_average(x, M: int) -> np.ndarray:
    """Centered M-point moving average (M odd). Edges use mirror padding."""
    x = np.asarray(x, dtype=float)
    M = int(M)
    if M <= 1:
        return x.copy()
    if M % 2 == 0:
        raise ValueError("M must be odd for a centered moving average")
    L = M // 2
    xp = np.pad(x, L, mode="reflect")
    c = np.cumsum(np.concatenate(([0.0], xp)))
    return (c[M:] - c[:-M]) / M


def causal_moving_average(x, M: int) -> np.ndarray:
    """y[n] = (1/M) * sum_{k=0}^{M-1} x[n-k], with x[n] = 0 for n < 0."""
    x = np.asarray(x, dtype=float)
    M = max(int(M), 1)
    c = np.cumsum(np.concatenate((np.zeros(M), x)))
    return (c[M:] - c[:-M]) / M


def delay(x, n0: int) -> np.ndarray:
    """y[n] = x[n - n0] (zeros shifted in)."""
    x = np.asarray(x, dtype=float)
    n0 = int(n0)
    y = np.zeros_like(x)
    if n0 == 0:
        return x.copy()
    if 0 < n0 < len(x):
        y[n0:] = x[:-n0]
    elif -len(x) < n0 < 0:
        y[:n0] = x[-n0:]
    return y


def first_difference(x) -> np.ndarray:
    """y[n] = x[n] - x[n-1], with x[-1] = 0."""
    x = np.asarray(x, dtype=float)
    return x - delay(x, 1)


def add_echo(x, a: float, D: int) -> np.ndarray:
    """y[n] = x[n] + a * x[n - D]."""
    x = np.asarray(x, dtype=float)
    return x + a * delay(x, D)


def remove_echo(y, a: float, D: int) -> np.ndarray:
    """Inverse of add_echo: xhat[n] = y[n] - a * xhat[n - D]."""
    y = np.asarray(y, dtype=float)
    D = int(D)
    xh = y.copy()
    if D <= 0:
        return xh / (1.0 + a)
    for start in range(D, len(y), D):
        stop = min(start + D, len(y))
        xh[start:stop] = y[start:stop] - a * xh[start - D : stop - D]
    return xh


def ma_tradeoff(clean, sigma: float, Ms, margin: int):
    """Expected mean-square error of an M-point moving average, split in two.

    Returns (distortion, residual_noise, total), each an array over ``Ms``:
      distortion      = mean((MA(s) - s)^2)   -- the signal itself gets smeared
      residual_noise  = sigma^2 / M           -- white noise left after averaging
    Both are evaluated on the interior ``[margin, N - margin)`` so every M is
    judged on the same samples.
    """
    clean = np.asarray(clean, dtype=float)
    sl = slice(margin, len(clean) - margin)
    Ms = np.asarray(list(Ms), dtype=int)
    distortion = np.array([np.mean((moving_average(clean, int(M))[sl] - clean[sl]) ** 2) for M in Ms])
    residual = sigma**2 / Ms.astype(float)
    return distortion, residual, distortion + residual


# --------------------------------------------------------------------------
# Blur and restoration (2-D, FFT based, periodic boundary)
# --------------------------------------------------------------------------
def _wrap_coords(n: int) -> np.ndarray:
    """0, 1, 2, ..., -2, -1 : pixel offsets with the origin at index 0."""
    return np.fft.fftfreq(n) * n


def gaussian_psf(shape, sigma: float) -> np.ndarray:
    """Gaussian point spread function centred on pixel (0, 0), sum = 1."""
    h, w = shape
    psf = np.zeros((h, w))
    if sigma <= 0:
        psf[0, 0] = 1.0
        return psf
    yy, xx = np.meshgrid(_wrap_coords(h), _wrap_coords(w), indexing="ij")
    psf = np.exp(-(xx**2 + yy**2) / (2.0 * sigma**2))
    return psf / psf.sum()


def motion_psf(shape, length: int) -> np.ndarray:
    """Horizontal motion blur: a 1 x length box centred on pixel (0, 0)."""
    h, w = shape
    length = max(int(length), 1)
    psf = np.zeros((h, w))
    for k in range(length):
        psf[0, (k - length // 2) % w] = 1.0 / length
    return psf


def blur(image, psf) -> np.ndarray:
    """Circular 2-D convolution of image and psf."""
    return np.real(np.fft.ifft2(np.fft.fft2(image) * np.fft.fft2(psf)))


def restore(observed, psf, lam: float = 0.0, floor: float = 1e-20) -> np.ndarray:
    """Undo a blur whose PSF is assumed known.

    lam = 0  -> plain inverse filter  F = G / H   (|H|^2 is floored to avoid 0/0)
    lam > 0  -> regularized inverse   F = conj(H) G / (|H|^2 + lam)
    """
    H = np.fft.fft2(psf)
    power = np.abs(H) ** 2
    if lam > 0:
        W = np.conj(H) / (power + lam)
    else:
        W = np.conj(H) / np.maximum(power, floor)
    return np.real(np.fft.ifft2(np.fft.fft2(observed) * W))


def psf_preview(psf, half: int = 12) -> np.ndarray:
    """Centre crop of a wrap-around PSF, for display."""
    shifted = np.fft.fftshift(psf)
    cy, cx = shifted.shape[0] // 2, shifted.shape[1] // 2
    return shifted[cy - half : cy + half + 1, cx - half : cx + half + 1]


# --------------------------------------------------------------------------
# Radar: delay -> range, Doppler -> velocity
# --------------------------------------------------------------------------
def chirp_pulse(t, width: float, f0: float, f1: float) -> np.ndarray:
    """Hann-windowed linear chirp p(t), non-zero only for 0 <= t < width."""
    t = np.asarray(t, dtype=float)
    inside = (t >= 0) & (t < width)
    tt = np.where(inside, t, 0.0)
    k = (f1 - f0) / width
    window = 0.5 - 0.5 * np.cos(2.0 * np.pi * tt / width)
    p = window * np.sin(2.0 * np.pi * (f0 * tt + 0.5 * k * tt**2))
    return np.where(inside, p, 0.0)


def matched_filter(received, template) -> np.ndarray:
    """c[l] = sum_n received[n + l] * template[n]  (inner product at each lag)."""
    return np.correlate(np.asarray(received, float), np.asarray(template, float), mode="valid")


def range_from_delay(tau: float) -> float:
    """R = c * tau / 2."""
    return C_LIGHT * tau / 2.0


def delay_from_range(R: float) -> float:
    """tau = 2R / c."""
    return 2.0 * R / C_LIGHT


def doppler_from_velocity(v: float, fc: float) -> float:
    """f_d = 2 v f_c / c  (v > 0: approaching)."""
    return 2.0 * v * fc / C_LIGHT


def velocity_from_doppler(fd: float, fc: float) -> float:
    """v = c f_d / (2 f_c)."""
    return C_LIGHT * fd / (2.0 * fc)


def tone_match(received, fs: float, freqs) -> np.ndarray:
    """Squared amplitude of the best-fitting sinusoid at each candidate frequency.

    For every f the signal is projected on cos(2 pi f t) and sin(2 pi f t) (two
    inner products, so the unknown phase does not matter).  A noise-free unit
    sinusoid at exactly f returns 1.
    """
    r = np.asarray(received, dtype=float)
    n = np.arange(len(r))
    phase = 2.0 * np.pi * np.asarray(freqs, dtype=float)[:, None] * n[None, :] / fs
    c = np.cos(phase) @ r
    s = np.sin(phase) @ r
    return (c**2 + s**2) * (2.0 / len(r)) ** 2


# --------------------------------------------------------------------------
# Models: least-squares polynomial fits
# --------------------------------------------------------------------------
def legendre_design(t01, order: int) -> np.ndarray:
    """Design matrix of Legendre polynomials P_0..P_order on t in [0, 1]."""
    x = 2.0 * np.asarray(t01, dtype=float) - 1.0
    return np.polynomial.legendre.legvander(x, int(order))


def ls_fit(design, y) -> np.ndarray:
    """Least-squares coefficients minimising ||y - design @ a||^2."""
    coef, *_ = np.linalg.lstsq(design, np.asarray(y, dtype=float), rcond=None)
    return coef


def expected_fit_errors(t01, clean, sigma: float, max_order: int):
    """Expected errors of an order-p polynomial fit to clean + white noise.

    Returns (orders, bias2, variance, err_true, err_data) where, per sample,
      bias2[p]    = mean(((I - P_p) s)^2)
      variance[p] = sigma^2 (p + 1) / N
      err_true    = bias2 + variance          (distance to the clean signal)
      err_data    = bias2 + sigma^2 (N - p - 1) / N   (distance to the noisy data)
    P_p is the projection onto polynomials of order p.
    """
    clean = np.asarray(clean, dtype=float)
    N = len(clean)
    orders = np.arange(0, max_order + 1)
    bias2 = np.empty(len(orders))
    for i, p in enumerate(orders):
        Q, _ = np.linalg.qr(legendre_design(t01, int(p)))
        resid = clean - Q @ (Q.T @ clean)
        bias2[i] = np.mean(resid**2)
    variance = sigma**2 * (orders + 1) / N
    err_data = bias2 + sigma**2 * np.maximum(N - orders - 1, 0) / N
    return orders, bias2, variance, bias2 + variance, err_data


# --------------------------------------------------------------------------
# Vectors and statistics
# --------------------------------------------------------------------------
def inner(x, y) -> float:
    """<x, y> = sum_n x[n] y[n]."""
    return float(np.dot(np.asarray(x, dtype=float), np.asarray(y, dtype=float)))


def cos_angle(x, y) -> float:
    """cos(theta) = <x, y> / (||x|| ||y||); 0 if either vector is zero."""
    nx = float(np.linalg.norm(x))
    ny = float(np.linalg.norm(y))
    if nx == 0.0 or ny == 0.0:
        return 0.0
    return float(np.clip(inner(x, y) / (nx * ny), -1.0, 1.0))


def autocorrelation(x, max_lag: int) -> np.ndarray:
    """Normalised autocorrelation of the mean-removed signal for lags 0..max_lag."""
    x = np.asarray(x, dtype=float)
    x0 = x - x.mean()
    denom = float(np.dot(x0, x0))
    return np.array([np.dot(x0[: len(x0) - lag], x0[lag:]) / denom for lag in range(max_lag + 1)])


def running_sum(x, dt: float = 1.0, initial: float = 0.0) -> np.ndarray:
    """v[n] = v[n-1] + x[n] * dt  (rectangle rule), v[-1] = initial."""
    return initial + np.cumsum(np.asarray(x, dtype=float)) * dt

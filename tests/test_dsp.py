"""Numerical checks for sp.dsp and sp.signals."""

import numpy as np
import pytest

from sp import dsp, signals


def test_moving_average_matches_definition():
    rng = np.random.default_rng(0)
    x = rng.standard_normal(200)
    for M in (3, 5, 21):
        L = M // 2
        y = dsp.moving_average(x, M)
        assert y.shape == x.shape
        for n in (L, 50, 199 - L):
            assert y[n] == pytest.approx(np.mean(x[n - L : n + L + 1]))
    assert np.allclose(dsp.moving_average(x, 1), x)
    with pytest.raises(ValueError):
        dsp.moving_average(x, 4)


def test_causal_moving_average_hand_example():
    x = np.array([1.0, 3.0, 2.0, 5.0, 4.0])
    assert np.allclose(dsp.causal_moving_average(x, 3), [1 / 3, 4 / 3, 2.0, 10 / 3, 11 / 3])
    assert np.allclose(dsp.delay(x, 1), [0, 1, 3, 2, 5])
    assert np.allclose(dsp.first_difference(x), [1, 2, -1, 3, -1])


def test_averaging_noise_reduces_variance_by_M():
    rng = np.random.default_rng(1)
    w = 0.3 * rng.standard_normal(400_000)
    for M in (5, 9, 25):
        y = dsp.moving_average(w, M)
        assert np.var(y) == pytest.approx(0.09 / M, rel=0.03)


def test_snr_and_rmse():
    s = np.array([2.0, 2.0, 2.0])
    x = s + np.array([1.0, -1.0, 2.0])
    assert dsp.snr_db(s, x) == pytest.approx(10 * np.log10(12 / 6))
    assert dsp.rmse(s, x) == pytest.approx(np.sqrt(2.0))
    assert dsp.snr_db(s, s) == float("inf")


def test_tradeoff_has_interior_minimum():
    _, s, _ = signals.ecg()
    Ms = np.arange(1, 42, 2)
    dist, resid, total = dsp.ma_tradeoff(s, 0.1, Ms, margin=20)
    assert dist[0] == 0.0 and np.all(np.diff(dist) > 0)
    assert np.allclose(resid, 0.01 / Ms)
    k = int(np.argmin(total))
    assert 0 < k < len(Ms) - 1


def test_echo_roundtrip_and_hand_example():
    x = np.array([1.0, 2.0, 0.0, -1.0, 0.0, 0.0])
    y = dsp.add_echo(x, 0.5, 2)
    assert np.allclose(y, [1, 2, 0.5, 0, 0, -0.5])
    assert np.allclose(dsp.remove_echo(y, 0.5, 2), x)
    rng = np.random.default_rng(2)
    z = rng.standard_normal(1000)
    assert np.allclose(dsp.remove_echo(dsp.add_echo(z, 0.7, 37), 0.7, 37), z)


def test_blur_and_restore():
    img = signals.eyechart()
    psf = dsp.gaussian_psf(img.shape, 1.5)
    assert psf.sum() == pytest.approx(1.0)
    g = dsp.blur(img, psf)
    assert g.mean() == pytest.approx(img.mean())
    assert dsp.psnr_db(img, g) < 25
    # no noise + known blur: the inverse filter recovers the image
    assert dsp.psnr_db(img, dsp.restore(g, psf, 0.0)) > 60
    # a little noise ruins the plain inverse but not the regularized one
    rng = np.random.default_rng(3)
    gn = g + 0.01 * rng.standard_normal(img.shape)
    naive = np.clip(dsp.restore(gn, psf, 0.0), 0, 1)
    reg = np.clip(dsp.restore(gn, psf, 1e-3), 0, 1)
    assert dsp.psnr_db(img, naive) < dsp.psnr_db(img, gn)
    assert dsp.psnr_db(img, reg) > dsp.psnr_db(img, gn)
    m = dsp.motion_psf(img.shape, 9)
    assert m.sum() == pytest.approx(1.0) and np.count_nonzero(m) == 9


def test_radar_range_estimate():
    fs, width = 2.0e6, 60e-6
    t = np.arange(1600) / fs
    template = dsp.chirp_pulse(np.arange(int(width * fs)) / fs, width, 50e3, 350e3)
    for R in (12_300.0, 60_000.0, 97_750.0):
        tau = dsp.delay_from_range(R)
        r = dsp.chirp_pulse(t - tau, width, 50e3, 350e3)
        c = dsp.matched_filter(r, template)
        k = int(np.argmax(c))
        tau_hat = dsp.parabolic_peak(c, k) / fs
        assert dsp.range_from_delay(tau_hat) == pytest.approx(R, abs=15.0)
    assert dsp.range_from_delay(400e-6) == pytest.approx(60_000.0)


def test_doppler_estimate():
    fc, fs, f_if = 10e9, 200e3, 50e3
    n = np.arange(400)
    lam = dsp.C_LIGHT / fc
    assert lam == pytest.approx(0.03)
    for v in (-240.0, 0.0, 120.0):
        fd = dsp.doppler_from_velocity(v, fc)
        assert dsp.velocity_from_doppler(fd, fc) == pytest.approx(v)
        r = np.cos(2 * np.pi * (f_if + fd) * n / fs + 0.7)
        cand_v = np.arange(-400.0, 401.0, 1.0)
        power = dsp.tone_match(r, fs, f_if + 2 * cand_v / lam)
        k = int(np.argmax(power))
        assert cand_v[k] == pytest.approx(v, abs=2.0)
        assert power[k] == pytest.approx(1.0, rel=0.05)
    assert dsp.doppler_from_velocity(120.0, 10e9) == pytest.approx(8000.0)


def test_expected_fit_errors_against_monte_carlo():
    t = np.linspace(0, 1, 30)
    s = np.exp(-2 * t) * np.sin(2 * np.pi * 1.5 * t)
    sigma = 0.2
    orders, bias2, var, e_true, e_data = dsp.expected_fit_errors(t, s, sigma, 8)
    assert np.all(np.diff(bias2) <= 1e-12)
    assert np.allclose(var, sigma**2 * (orders + 1) / 30)
    rng = np.random.default_rng(4)
    p = 5
    Phi = dsp.legendre_design(t, p)
    errs_true, errs_data = [], []
    for _ in range(4000):
        y = s + sigma * rng.standard_normal(t.size)
        fit = Phi @ dsp.ls_fit(Phi, y)
        errs_true.append(np.mean((fit - s) ** 2))
        errs_data.append(np.mean((fit - y) ** 2))
    assert np.mean(errs_true) == pytest.approx(e_true[p], rel=0.05)
    assert np.mean(errs_data) == pytest.approx(e_data[p], rel=0.05)


def test_ls_line_hand_example():
    t = np.array([0.0, 1.0, 2.0])
    y = np.array([1.0, 2.0, 4.0])
    a = dsp.ls_fit(np.column_stack([np.ones(3), t]), y)
    assert np.allclose(a, [5 / 6, 1.5])


def test_inner_products():
    assert dsp.inner([1, 2, 3], [3, 0, -1]) == 0.0
    assert dsp.inner([1, 2, 2], [2, 1, 2]) == 8.0
    assert dsp.cos_angle([1, 2, 2], [2, 1, 2]) == pytest.approx(8 / 9)
    n = np.arange(64)
    x = np.cos(2 * np.pi * 3 * n / 64)
    assert dsp.inner(x, np.cos(2 * np.pi * 5 * n / 64)) == pytest.approx(0.0, abs=1e-9)
    assert dsp.inner(x, x) == pytest.approx(32.0)
    assert dsp.inner(x, np.sin(2 * np.pi * 3 * n / 64)) == pytest.approx(0.0, abs=1e-9)


def test_sunspot_cycle_is_about_eleven_years():
    years, counts = signals.sunspots()
    assert years[0] == 1700 and years[-1] == 2008 and len(counts) == 309
    r = dsp.autocorrelation(counts, 30)
    k = 5 + int(np.argmax(r[5:20]))
    assert 10.0 <= dsp.parabolic_peak(r, k) <= 11.5


def test_running_sum_approaches_integral():
    dt = 0.01
    t = np.arange(0, 10, dt)
    a = np.sin(t)
    v = dsp.running_sum(a, dt)
    assert v[-1] == pytest.approx(1 - np.cos(10), abs=0.02)


def test_generators_are_well_formed():
    t, s, beats = signals.ecg(bpm=70)
    assert s.max() == pytest.approx(1.0, abs=0.02)
    assert np.allclose(np.diff(beats), 60 / 70)
    img = signals.eyechart()
    assert img.shape == (224, 320) and 0.0 <= img.min() and img.max() <= 1.0
    mv = signals.movie()
    assert mv.shape == (48, 48, 64)
    wav = signals.wav_bytes(np.zeros(100), 8000)
    assert wav[:4] == b"RIFF"

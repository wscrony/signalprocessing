"""Guard the hand-solvable examples against drift across the print, lab and video versions."""

import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from lectures.lec01.guided import CHECKS, PAGES
from lectures.lec01.pixel_lab import images
from lectures.lec01.videos import SERIES
from sp import dsp, signals

ROOT = Path(__file__).resolve().parents[1]
LABELS = "01 02 03 04 05 06A 06B 06 07A 07 08 09 10 11 12 13 14 15 16 17 18".split()


def test_no_page_missing_and_every_choice_precedes_the_solution():
    assert [p for pages in PAGES for p in pages] == list(range(1, 13))
    for episode, pages in zip(SERIES, PAGES):
        captions = episode.subtitles.read_text()
        for page in pages:
            item = CHECKS[page]
            assert len(set(item.choices)) == len(item.choices)
            assert item.correct in range(len(item.choices))
            assert f"NOTE 먼저 고르기 · 노트 {page}쪽" in captions
            assert item.bank() in captions
            assert captions.index(item.bank()) < captions.rindex(" --> ")


def test_ecg_from_printed_window_sums_and_rounding():
    _, s, beats = signals.ecg()
    indices = np.rint(beats * signals.ECG_FS).astype(int)
    assert len(indices) == 7
    printed = {1: 6.963, 7: 40.748, 9: 47.109, 41: 36.996}
    result = {}
    for m, total in printed.items():
        raw_sum = sum(sum(s[n - m // 2 : n + m // 2 + 1]) for n in indices)
        assert raw_sum == pytest.approx(total, abs=0.0005)
        height = round(total / (7 * m), 3)
        result[m] = round(100 * height / 0.995)
        model = np.mean(dsp.moving_average(s, m)[indices]) / np.mean(s[indices])
        assert result[m] == round(100 * model)
    assert result == {1: 100, 7: 84, 9: 75, 41: 13}
    check = CHECKS[5]
    assert check.choices[check.correct] == f"{result[7]}%, {result[41]}%"
    subtitles = SERIES[3].subtitles.read_text()
    assert subtitles.index(check.bank()) < subtitles.index("40.748 ÷ 49")
    assert "36.996 ÷ 287" in subtitles


@pytest.fixture(scope="module")
def pages():
    if not shutil.which("pdftotext"):
        pytest.skip("Poppler required for print verification")
    path = ROOT / "output/pdf/lecture-01-notes.pdf"
    raw = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)
    physical = ["".join(page.split()) for page in raw.split("\f") if page.strip()]
    assert len(physical) == len(LABELS) == 21
    for label, page in zip(LABELS, physical):
        assert page.endswith(f"{label}/18")
    return dict(zip(LABELS, physical))


def test_handout_contains_unsolved_choices_and_sufficient_inputs(pages):
    for page, check in CHECKS.items():
        assert "".join(check.bank().split()) in pages[f"{page:02d}"]
    assert "x[120]=?°C" in pages["02"]
    assert "0.832" not in pages["05"] and "0.129" not in pages["05"]
    assert all(v in pages["05"] for v in ("6.963", "40.748", "36.996", "0.995", "6.40", "7×M"))
    assert all(v in pages["17"] for v in ("40.748", "47.109", "0.995", "7×M"))
    assert "84%" not in pages["17"]


def test_distortion_introductions_and_labs(pages):
    for label in ("06A", "06B", "07A"):
        assert "Watch05" in pages[label]
        assert not any(answer in pages[label] for answer in ("0.0727", "0.0182", "−0.36"))
    assert all(s in pages["06A"] for s in ("Convolution", "SpatialFrequency", "InverseFilter", "Regularization"))
    assert all(s in pages["06"] for s in ("H>0", "Output=Gain×G", "Noise=Gain×W"))
    assert "H*" not in pages["06"]
    assert all(s in pages["07A"] for s in ("Echo", "D=1", "a=0.5", "Recursive", "InverseSystem"))
    assert all(s in pages["07"] for s in ("τ", "250ms=0.25초", "표본(Sample)", "D=2", "a=0.6"))


def test_same_photo_from_pixels_and_the_printed_patterns(pages):
    text = pages["06B"]
    f, blurred, noise, measured = images()
    assert f[4, 4] == pytest.approx(1)
    assert f"g[4,4]={blurred[4, 4]:.3f}+{noise[4, 4]:.2f}={measured[4, 4]:.3f}" in text
    m, n = np.indices(f.shape)
    reconstructed = np.full(f.shape, 0.5)
    for u, v, original, gain, added in ((2, 0, 0.60, 0.50, 0.02), (0, 2, 0.20, 0.50, 0), (2, 2, 0.20, 0.25, 0)):
        observed = gain * original + added
        assert f"{gain:.2f}×{original:.2f}+{added:.2f}={observed:.2f}" in text
        reconstructed += 0.5 * observed * np.cos(2 * np.pi * (u * n + v * m) / 8)
    np.testing.assert_allclose(reconstructed, measured)

"""Guard the hand-solvable examples against drift across the print, lab and video versions."""

import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from lectures.lec01.guided import CHECKS, PAGES
from lectures.lec01.videos import SERIES
from sp import dsp, signals

ROOT = Path(__file__).resolve().parents[1]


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


@pytest.mark.skipif(not shutil.which("pdftotext"), reason="Poppler required for print verification")
def test_handout_contains_unsolved_choices_and_sufficient_inputs():
    path = ROOT / "output/pdf/lecture-01-notes.pdf"
    raw = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)
    pages = ["".join(page.split()) for page in raw.split("\f") if page.strip()]
    assert len(pages) == 18
    for page, check in CHECKS.items():
        assert "".join(check.bank().split()) in pages[page - 1]
    assert "x[120]=?°C" in pages[1]
    assert "0.832" not in pages[4] and "0.129" not in pages[4]
    assert all(v in pages[4] for v in ("6.963", "40.748", "36.996", "0.995", "6.40", "7×M"))
    assert all(v in pages[16] for v in ("40.748", "47.109", "0.995", "7×M"))
    assert "84%" not in pages[16]

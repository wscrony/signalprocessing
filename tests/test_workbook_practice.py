"""Recalculate practice results against the published PDFs and episode captions.

Run with pytest and Poppler (pdftotext). The web app does not need a PDF reader.
"""

import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
LIGHT = 3e8


def numbers(text):
    return [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", text.replace("−", "-"))]


def sections(text, heading):
    fields = re.split(heading, text, flags=re.MULTILINE)
    assert list(map(int, fields[1::2])) == list(range(1, 17))
    return {int(n): body.strip() for n, body in zip(fields[1::2], fields[2::2])}


@pytest.fixture(scope="module")
def practice():
    reader = shutil.which("pdftotext")
    if not reader:
        pytest.skip("Install Poppler to check the rendered workbooks")

    def extract(kind, start):
        path = ROOT / "output" / "pdf" / f"lecture-01-{kind}.pdf"
        text = subprocess.check_output([reader, "-f", str(start), "-layout", str(path), "-"], encoding="utf-8")
        return sections(text, r"^[ \t]*(\d{2})[ \t]+(?=[A-Z][A-Za-z])")

    topics = ROOT / "assets" / "lecture01" / "topics"
    vtt = "\n".join((topics / f"{i}.ko.vtt").read_text(encoding="utf-8").removeprefix("WEBVTT") for i in (11, 12, 13))
    captions = sections(re.sub(r"^.*-->.*$", "", vtt, flags=re.MULTILINE), r"^NOTE (\d{2})[^\n]*")
    # pdftotext counts physical sheets. Notes label 13 follows three supplementary sheets.
    return extract("notes", 16), extract("solutions", 4), captions


def vectors(text):
    return [np.array(numbers(v)) for v in re.findall(r"\[([^\[\]]*,[^\[\]]*)\]", text)]


def test_multiple_choice_has_one_correct_option(practice):
    questions, solutions, captions = practice

    # Check sampled equality on the whole closed interval, including both ends.
    time = np.arange(0, 0.5 + 0.05, 1 / 10)
    aliases = [f for f in range(6) if np.allclose(np.cos(2 * np.pi * f * time), np.cos(2 * np.pi * 7 * time))]
    (alias,) = aliases
    covariance = 4 * np.ones((9, 9)) + 9 * np.eye(9)
    gains = 0.02 / (0.02**2 + np.array([0, 0.0004]))
    models = [(p, bias2 + 0.20**2 * (p + 1) / 20) for p, bias2 in [(2, 0.006), (7, 0.001)]]
    pulse, received = vectors(questions[6])
    lag = np.argmax(np.correlate(received, pulse, "valid"))
    expected = {
        1: [4 * (4 - 2.5) - 1],
        2: [alias, len(time)],
        3: [covariance.sum() / 9**2],
        4: gains * 0.010,
        5: min(models, key=lambda pair: pair[1]),
        6: [lag, LIGHT * lag / (2 * 1e6)],
    }

    for n, result in expected.items():
        options = {}
        for left, a, right, b in re.findall(r"^\s*([AC]) +(.+?) +([BD]) +(.+)$", questions[n], re.MULTILINE):
            options.update({left: numbers(a), right: numbers(b)})
        assert set(options) == set("ABCD")
        if n == 3:  # One candidate is a fraction.
            for key, values in options.items():
                if len(values) == 2:
                    options[key] = [values[0] / values[1]]
        matches = [choice for choice, value in options.items() if value == pytest.approx(result)]
        assert len(matches) == 1, n
        heading = solutions[n].splitlines()[0]
        assert re.findall(r"\b([A-D])\s*/", heading) == matches
        assert numbers(heading) == pytest.approx(result)
        assert re.findall(r"\b([A-D])(?=입니다|[, .])", captions[n].splitlines()[-1]) == matches


def test_short_answers(practice):
    questions, solutions, captions = practice
    # Integer clock ticks avoid rounding errors at the open end of the interval.
    ticks = np.lcm(8, 12)
    a, b = (np.arange(0, 2 * ticks, ticks // rate) for rate in (8, 12))
    (index,) = np.flatnonzero(b == a[14])
    (received,) = vectors(questions[8])
    samples = np.linalg.solve(np.eye(5) + 0.5 * np.eye(5, k=-2), received)
    shortcut = received[4] - 0.5 * received[2]
    m = next(m for m in range(1, 100, 2) if 0.3 / np.sqrt(m) <= 0.08)
    expected = {
        7: [index, len(np.intersect1d(a, b))],
        8: [samples[4], shortcut - samples[4]],
        9: [m, m // 2],
        10: [LIGHT * (640 / 2e6) / 2 / 1000, LIGHT * (-6e3) / (2 * 10e9)],
    }
    for n, result in expected.items():
        assert numbers(solutions[n].splitlines()[0]) == pytest.approx(result)
        assert numbers(captions[n].splitlines()[-1])[-2:] == pytest.approx(result)

    x = np.array([2, -1, 2])
    unknown = -(x[0] - 2 * x[2]) / x[1]
    y = np.array([1, unknown, 0])
    cosine = np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y))
    value, numerator, factor, radicand = numbers(solutions[11].splitlines()[0])
    assert value == unknown
    assert numerator / (factor * np.sqrt(radicand)) == pytest.approx(cosine)
    assert numbers(captions[11].splitlines()[-1])[-2] == round(cosine, 3)

    velocity = np.array([2, 5, 5, 3])
    acceleration = np.diff(velocity) / 0.5
    distance = velocity[:-1].sum() * 0.5
    assert numbers(solutions[12].splitlines()[0]) == [*acceleration, distance]
    assert any(np.array_equal(v, acceleration) for v in vectors(captions[12]))
    assert numbers(captions[12].splitlines()[-1])[-1] == distance


def test_design_constraints_and_validation(practice):
    questions, solutions, captions = practice
    # Recompute from the rows actually printed in both comparison tables.
    rows = [numbers(line) for line in questions[13].splitlines() if re.fullmatch(r"\s*\d+\s+[.\d]+\s+[.\d]+\s*", line)]
    lengths, distortion, totals = np.array(rows).T
    retention = np.round(np.round(totals / (7 * lengths), 3) / 0.995 * 100)
    assert list(retention) == [84, 75]
    threshold = np.sqrt((distortion[1] - distortion[0]) / (1 / lengths[0] - 1 / lengths[1]))
    costs = distortion + np.square([[0.12], [0.20]]) / lengths
    assert list(lengths[costs.argmin(axis=1)]) == [7, 9]
    assert list(lengths[retention >= 80]) == [7]
    for source in (solutions, captions):
        assert round(threshold, 4) in numbers(source[13])
        assert [v for v in numbers(source[13]) if 0.001 <= v < 0.01] == list(costs.round(6).flat)

    h, limit, original = 0.01, 20, 0.8
    minimum = max(0, h / limit - h**2)
    estimate = h / (h**2 + minimum) * h * original
    for source in (solutions, captions):
        assert round(minimum, 6) in numbers(source[14])
        assert round(estimate, 4) in numbers(source[14])

    table = [numbers(line) for line in questions[15].splitlines() if re.fullmatch(r"\s*\d+\s+[.\d]+\s+[.\d]+", line)]
    degree, train, valid = np.array(table).T
    assert numbers(solutions[15].splitlines()[0]) == [degree[valid.argmin()]]
    for source in (solutions, captions):
        assert set((valid - train).round(2)) <= set(numbers(source[15]))


def test_separate_echoes_before_estimating_nearest_distance(practice):
    questions, solutions, captions = practice
    pulse, received = vectors(questions[16])
    score = np.correlate(received, pulse, "valid")
    strongest = score.argmax()
    remainder = received.copy()
    remainder[strongest : strongest + len(pulse)] -= pulse * score[strongest] / (pulse @ pulse)
    isolated = np.correlate(remainder, pulse, "valid")
    first = isolated.argmax()
    assert first < strongest and score[3] == score[first] and isolated[3] < isolated[first]
    for source in (solutions, captions):
        arrays = vectors(source[16])
        for expected in (score, remainder):
            assert any(np.array_equal(v, expected) for v in arrays)
        distances = {float(n) for n in re.findall(r"(\d+)\s*m(?![a-z])", source[16])}
        assert {lag * LIGHT / (2 * 2e6) for lag in (first, strongest)} <= distances

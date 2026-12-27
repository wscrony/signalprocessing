"""Caption accounting, hand checks and real navigation for all fourteen lessons."""

import csv
import json
from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from sp.source_filters import compare_filters

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/source-lab"
DATA = json.loads((OUT / "coverage.json").read_text())
INDEX = list(csv.DictReader((OUT / "cue-index.csv").open(encoding="utf-8-sig")))


def test_every_source_cue_has_a_unique_reference():
    assert len(DATA) == 14
    assert len(INDEX) == 4266
    for ch in DATA:
        cues = [r for r in INDEX if int(r["lecture"]) == ch["n"]]
        assert [int(r["cue"]) for r in cues] == list(range(1, ch["count"] + 1))
        assert sum(r["count"] for r in ch["rows"]) == len(cues)
        for cue in cues:
            r = ch["rows"][int(cue["exercise"]) - 1]
            assert r["start"] <= int(cue["start_ms"]) / 1000 < r["end"]
            assert r["name"] == cue["topic"]


@pytest.mark.parametrize("n", range(1, 15))
def test_source_links_workbook_media_and_code(n, monkeypatch):
    monkeypatch.chdir(ROOT)
    num = f"{n:02}"
    book = json.loads((OUT / f"{num}.ipynb").read_text())
    assert (OUT / f"{num}.pdf").read_bytes().startswith(b"%PDF")
    assert (OUT / f"{num}.mp4").stat().st_size > 100000
    vtt = (OUT / f"{num}.ko.vtt").read_text()
    assert vtt.count(" --> ") == 12
    ch = DATA[n - 1]
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=30).run()
    app.switch_page("lectures/source_lab.py")
    app.query_params["n"] = str(n)
    app.run()
    assert not app.exception
    assert app.title[0].value.startswith(num)
    for i, row in enumerate(ch["rows"]):
        assert all(t in vtt for t in row["voice"])
        assert len(set(row["choices"])) == 3 and row["shown"][1] in row["choices"]
        cell = next(c for c in book["cells"] if c["id"] == f"{num}-{i + 1}-run")
        for j, u in enumerate(row["values"]):
            lines = cell["source"].copy()
            lines[1] = f"u = {u}\n"
            scope = {}
            exec("".join(lines), scope)
            assert np.isclose(scope["answer"], row["vals"][j])
            assert np.isclose(float(row["shown"][j]), row["vals"][j], rtol=5e-5)
        app.radio(key=f"chapter-{n}").set_value(i).run()
        assert not app.exception and any(row["name"] in sub.value for sub in app.subheader)
    app.radio(key=f"source-{n}-5-guess").set_value(ch["rows"][5]["shown"][1]).run()
    app.button(key=f"source-{n}-5-check").click().run()
    assert not app.exception and app.success


def test_source_examples_have_the_expected_values():
    def middle(n, i):
        return DATA[n - 1]["rows"][i - 1]["vals"][1]

    assert middle(4, 6) == 288
    assert middle(10, 3) == 13 / 16
    assert middle(13, 5) == pytest.approx(0)
    assert middle(14, 6) == 3
    for label in ["Average", "Difference", "Recursive LP", "Recursive HP"]:
        h = compare_filters("Impulse")[label]
        for signal in ["Step at 20", "Low · π/8", "High · 7π/8"]:
            test = compare_filters(signal)
            np.testing.assert_allclose(test[label], np.convolve(h, test["Input"])[:96], atol=1e-12)

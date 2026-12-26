"""Cross-check what a learner can reach from every printed page and playback URL."""

import json

import pytest
from streamlit.testing.v1 import AppTest

from sp import course
from sp.captions import seconds, transcript
from sp.quick_checks import PYTHON_CHECKS
from sp.series import ROOT, TERMS, Episode, demo_book, module, trace


@pytest.mark.parametrize("n", range(2, 15))
def test_episode_materials(n):
    examples = module(n, "walk")
    extra = module(n, "extras")
    assert len(examples.LABS) == 3 and len(examples.STEPS) == 10
    assert len(TERMS[n].split("|")) == len(extra.GLOSSARY)
    for i in range(1, 14):
        ep = Episode(n, i)
        assert ep.url.endswith(f"/lecture-{n:02}?watch={i}")
        assert ep.page == [1, 2, 3, 1, 2, 3, 4, 4, 4, 5, 5, 5, 6][i - 1]
        assert ep.stem.with_suffix(".mp4").stat().st_size > 100000
        vtt = ep.stem.with_suffix(".ko.vtt").read_text(encoding="utf-8")
        assert vtt.startswith("WEBVTT\n\n")
        cues = [c for c in vtt.split("\n\n") if " --> " in c.split("\n")[0]]
        p = 0.0
        stops = []
        for c in cues:
            clock, body = c.split("\n", 1)
            start, end = map(seconds, clock.split(" --> "))
            assert start == p and end > start and body.strip()
            p = end
            if body.startswith(("빈칸에 적기 · ", "직접 계산 · ")):
                stops.append((start, end))
        assert len(stops) == 1
        a, b = stops[0]
        assert b - a == pytest.approx(8) and b < p
        html, _ = transcript(vtt)
        assert html.count('class="sentence"') == len(cues)
        if i <= 3:
            _, _, steps, code, blank = examples.LABS[i - 1]
            assert len(code) == len(trace(n, i))
            expr, prompt, detail = PYTHON_CHECKS[n][i - 1]
            assert "출력 예상 · " + prompt in vtt
            assert detail in vtt
            assert f"print({expr})" in demo_book(n).decode()
            assert len(blank[1].split()) == 3 and blank[0] in vtt
            assert all(explain in vtt for _, explain in code)
        else:
            steps = examples.STEPS[i - 4]
        assert len(steps) >= 4 and len(cues) > len(steps)


def test_combined_notebook():
    book = demo_book()
    assert (ROOT / "output/signal-processing-practice.ipynb").read_bytes() == book
    cells = json.loads(book)["cells"]
    assert len({c["id"] for c in cells}) == len(cells)
    demos = [c for c in cells if c["cell_type"] == "code" and c["id"].startswith("demo-")]
    assert len(demos) == 39
    for c in demos:
        exec("".join(c["source"]), {})


@pytest.mark.parametrize(("n", "i"), [(2, 1), (3, 6), (10, 7), (14, 13)])
def test_player_has_one_video_and_four_downloads(monkeypatch, n, i):
    monkeypatch.chdir(ROOT)
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=25).run()
    app.switch_page(course.lecture(n).page)
    app.query_params["watch"] = str(i)
    app.run()
    assert not app.exception
    assert len(app.get("video")) == 1
    assert len(app.get("download_button")) == 4


@pytest.mark.parametrize("n", range(2, 15))
def test_lab_recording_matches_paper_and_code(n):
    from sp.series import board

    for i, (_, _, _, code, blank) in enumerate(module(n, "walk").LABS, 1):
        plan = board(n, i)
        vtt = Episode(n, i).stem.with_suffix(".ko.vtt").read_text(encoding="utf-8")
        assert "NOTE Simulator · 직접 조작" in vtt
        assert len(plan["steps"]) >= 3
        for step in plan["steps"]:
            assert step["label"] in vtt
            assert step["values"].keys() == plan["steps"][0]["values"].keys()
        assert plan["model"] in vtt
        for j, ((line, _), formula) in enumerate(zip(code, plan["formulas"], strict=True), 1):
            assert f"NOTE {j}행 · " in vtt
            assert f"{line}  →  {formula}" in vtt
        choice = plan["answer"]
        after = vtt.split("NOTE 빈칸 풀이와 검산")[1]
        assert all(calc in after for calc in plan["working"])
        assert f"{'ABC'[choice]}  {blank[1].split()[choice]}" in after

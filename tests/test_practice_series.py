"""Exercise the downloaded notebooks as a learner would, with just NumPy."""

import json

import numpy as np
import pytest

from sp.practice import notebook


def run(cells, **changes):
    namespace = {}
    for cell in cells:
        if cell["cell_type"] == "code":
            assert cell["execution_count"] is None and cell["outputs"] == []
            exec(compile("".join(cell["source"]), cell["id"], "exec"), namespace)
            if cell["metadata"]["name"] == "inputs":
                assert changes.keys() <= namespace.keys()
                namespace.update(changes)
    return namespace


@pytest.mark.parametrize(
    "number, changes, result, before, after",
    [
        (2, {"fs": 8}, lambda s: s["different"].size, 0, 4),
        (3, {"bits": 8}, lambda s: s["out"].max(), 0.875, 255 / 256),
        (4, {"shift": 4}, lambda s: np.count_nonzero(s["gap"]), 10, 0),
        (5, {"degrees": 180}, lambda s: abs(s["vector"]), 1, 0),
        (6, {"start": -2, "length": 1}, lambda s: s["n"][s["window"] == 1], [1, 2, 3, 4], [-2]),
        (7, {"a": 0.25, "b": 0.25}, lambda s: s["second"][2] - s["first"][2], 0.5, 0),
        (8, {"size": 6}, lambda s: s["circular"], [0, 3, 0, 5], [1, 1, 0, 5, -1, 2]),
        (9, {"delay": 2}, lambda s: s["alternating"].size, 0, 13),
        (10, {"a": -0.5}, lambda s: s["effect"][2], 1.024, -0.25),
        (11, {"n": 5}, lambda s: s["terms"].sum(), -1, -3),
        (12, {"m": 3}, lambda s: abs(s["response"][1]), 0, 1 / 3),
        (13, {"center": 60, "radius": 0.95}, lambda s: s["gain"][1], 0.81400805, 1.00013840),
        (14, {"u": np.array([1, 1, -1, -1])}, lambda s: s["c"], 2, 1),
    ],
)
def test_downloaded_practice(number, changes, result, before, after, monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    book = json.loads(notebook(number).decode("utf-8"))
    assert (book["nbformat"], book["nbformat_minor"]) == (4, 5)
    assert book["metadata"]["kernelspec"]["name"] == "python3"
    cells = book["cells"]
    assert len({cell["id"] for cell in cells}) == len(cells)
    assert [cell["metadata"]["name"] for cell in cells] == [
        "question",
        "inputs",
        "experiment",
        "check",
        "transfer",
        "reasoning",
    ]
    assert f"{number}강" in cells[0]["source"][0]
    for inputs, expected in [({}, before), (changes, after)]:
        np.testing.assert_allclose(result(run(cells, **inputs)), expected, atol=1e-12)
        assert "검산을 통과했습니다." in capsys.readouterr().out
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("number", [1, 15])
def test_unknown_lesson(number):
    with pytest.raises(ValueError):
        notebook(number)


def test_all_practice_in_a_clean_kernel(capsys):
    from sp.practice import all_practice

    cells = json.loads(all_practice())["cells"]
    assert len(cells) == len({cell["id"] for cell in cells}) == 1 + 13 * 6
    run(cells)
    assert capsys.readouterr().out.count("검산을 통과했습니다.") == 13

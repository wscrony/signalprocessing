"""Run the downloaded notebook from a clean namespace, without a notebook server."""

import json
from importlib.util import find_spec
from pathlib import Path

import numpy as np

BOOK = Path(__file__).resolve().parents[1] / "assets/lecture01/fourier.ipynb"


def test_fourier_notebook(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MPLBACKEND", "Agg")
    monkeypatch.setenv("MPLCONFIGDIR", str(tmp_path))
    # The deployed site serves the notebook but does not need its plotting dependency.
    can_plot = find_spec("matplotlib") is not None
    if can_plot:
        import matplotlib.pyplot as plt

        def draw_figure():
            figure = plt.gcf()
            figure.canvas.draw()
            plt.close(figure)

        monkeypatch.setattr(plt, "show", draw_figure)

    notebook = json.loads(BOOK.read_text(encoding="utf-8"))
    cells = notebook["cells"]
    assert len({cell["id"] for cell in cells}) == len(cells)
    namespace = {}
    for cell in cells:
        if cell["cell_type"] != "code":
            continue
        assert cell["execution_count"] is None and cell["outputs"] == []
        script = compile("".join(cell["source"]), cell["id"], "exec")
        if "figure" in cell["metadata"].get("tags", []) and not can_plot:
            continue
        exec(script, namespace)

    np.testing.assert_allclose([namespace["a"], namespace["b"]], [0, -1], atol=1e-12)
    np.testing.assert_allclose(namespace["z2"].mean(), 0, atol=1e-12)
    np.testing.assert_allclose(namespace["z3"].mean(), 0.5, atol=1e-12)
    np.testing.assert_allclose(namespace["only_three"], namespace["s3"], atol=1e-12)
    np.testing.assert_allclose(namespace["contrast"], [0.32, 0.10, 0.05])
    np.testing.assert_allclose(namespace["image_again"][4, [4, 6]], [0.735, 0.365])

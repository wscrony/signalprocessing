"""Build the displayed values by running only the repository's own teaching examples offline."""

import ast
import contextlib
import io
import json

import numpy as np

from sp.series import ROOT, demo_book, module


def run(lines):
    namespace = {"np": np}
    rows = []
    for line, _ in lines:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(line, namespace)
        output = out.getvalue().strip()
        if not output:
            variable = (
                ",".join(
                    dict.fromkeys(
                        obj.id
                        for obj in ast.walk(ast.parse(line))
                        if isinstance(obj, ast.Name) and isinstance(obj.ctx, ast.Store)
                    )
                )
                or line.split("[")[0].strip()
            )
            parts = []
            for name in variable.split(","):
                name = name.strip()
                if name not in namespace:
                    continue
                value = namespace[name]
                rendered = np.array2string(
                    np.asarray(value), precision=5, suppress_small=True, threshold=12, edgeitems=3
                )
                parts.append(f"{name} = {rendered}")
            output = "   ".join(parts)
        if not output:
            raise ValueError(line)
        rows.append(output)
    return rows


def main():
    for number in range(2, 15):
        rows = [run(item[3]) for item in module(number, "walk").LABS]
        path = ROOT / "lectures" / f"lec{number:02}" / "trace.json"
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    (ROOT / "output/signal-processing-practice.ipynb").write_bytes(demo_book())


if __name__ == "__main__":
    main()

"""Build Korean A4 notes and worked solutions for the interactive series."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

import numpy as np
from streamlit.testing.v1 import AppTest

from sp import quiz, theme
from sp.quick_checks import PYTHON_CHECKS
from sp.series import Episode
from sp.transfer import ITEMS

ROOT = Path(__file__).resolve().parents[2]
PLOTTER = Path(__file__).with_name("course_plots.py")

# Store the value, not the letter, so reordering a set of choices preserves the key.
BLANK_VALUES = {
    2: ("−4/(7π)", "1.5", "52"),
    3: ("0.3", "0.875", "1"),
    4: ("0.125", "36", "3"),
    5: ("−1.5", "3", "0.25"),
    6: ("−0.512", "−4.5", "0"),
    7: ("0.75", "6", "9"),
    8: ("−π", "2", "3"),
    9: ("1", "5", "0.5"),
    10: ("0.4375", "1.28", "1/256"),
    11: ("0.25", "−3", "1.75"),
    12: ("−180°", "0", "0.5"),
    13: ("0.75", "2.5", "135°"),
    14: ("0.2", "1", "0"),
}


def capture(number, idx, dest):
    charts = []
    with patch.object(theme, "show", lambda fig, *args, **kwargs: charts.append(fig)):
        app = AppTest.from_string(
            f"from lectures.lec{number:02}.lesson import LESSON\nLESSON.topics[{idx}].lab()",
            default_timeout=30,
        ).run()
    if app.exception or not charts:
        raise ValueError(number, idx, app.exception)
    # The continuous-time limit in 06 is a separate optional experiment.
    if (number, idx) == (6, 2):
        charts = charts[:1]
    dest.write_text(json.dumps([plot_data(fig) for fig in charts]))


def plot_data(fig):
    traces = []
    for tr in fig.data:
        if tr.type == "heatmap":
            traces.append(dict(row=1, mode="image", z=np.asarray(tr.z).tolist(), zmax=tr.zmax))
            continue
        traces.append(
            dict(
                row=int((tr.yaxis or "y")[1:] or 1),
                name=tr.name if tr.showlegend is not False else None,
                mode=tr.mode or "lines",
                x=np.asarray(tr.x).tolist(),
                y=np.asarray(tr.y).tolist(),
                color=tr.line.color or tr.marker.color or theme.SIG,
                step=tr.line.shape == "hv",
                dash=bool(tr.line.dash),
                symbol=tr.marker.symbol,
                size=tr.marker.size or 7,
            )
        )
    rows = max(tr["row"] for tr in traces)
    labels = [fig.layout["yaxis" + str(i)].title.text or "" for i in range(1, rows + 1)]
    return dict(
        traces=traces,
        labels=labels,
        xlabel=fig.layout["xaxis" + str(rows)].title.text or "",
        equal=bool(fig.layout.yaxis.scaleanchor),
        log=fig.layout.yaxis.type == "log",
        shapes=[shape.to_plotly_json() for shape in fig.layout.shapes],
        xlim=fig.layout.xaxis.range,
        hide_y=fig.layout.yaxis.visible is False,
    )


def plain(text):
    text = re.sub(r"([#%&_{}])", r"\\\1", text)
    text = text.replace("~", r"\textasciitilde{}").replace("^", r"\textasciicircum{}")
    return text.translate(
        str.maketrans(
            {
                "−": r"$-$",
                "π": r"$\pi$",
                "ω": r"$\omega$",
                "φ": r"$\phi$",
                "²": r"$^2$",
                "□": r"\mbox{\underline{\hspace{18mm}}}",
            }
        )
    )


def md(text):
    parts = text.replace("**", "").replace("`", "").split("$")
    if len(parts) % 2 == 0:
        raise ValueError(text)
    return "$".join(piece if i % 2 else plain(piece) for i, piece in enumerate(parts))


def question(q):
    out = md(q.prompt)
    if isinstance(q, quiz.Choice):
        out += (
            r"\par\smallskip {\small "
            + "  ".join(
                r"{\color{blue}\bfseries " + ch + r"}\ " + md(s) + r"\quad " for ch, s in zip("ABCDEF", q.options)
            )
            + "}"
        )
    elif q.unit:
        out += r"\quad {\small (" + md(q.unit) + ")}"
    return out


def solution(q):
    if isinstance(q, quiz.Choice):
        label = "ABCDEF"[q.answer]
        answer = label + r"\quad " + md(q.options[q.answer])
    else:
        answer = md(quiz._answer_text(q))
    return r"{\bfseries\color{teal}" + answer + r"}\par\smallskip " + md(q.explain)


HEAD = r"""
\documentclass[10pt,a4paper]{article}
\usepackage[margin=19mm,top=21mm,bottom=21mm,headheight=16pt,headsep=14pt,footskip=25pt]{geometry}
\usepackage{fontspec,amsmath,amssymb,xcolor,graphicx,fancyhdr}
\usepackage[hidelinks,pageanchor=false]{hyperref}
\setmainfont{NanumGothic-Regular.ttf}[Path=FONTS/,BoldFont=NanumGothic-Bold.ttf]
\XeTeXlinebreaklocale "ko"
\XeTeXlinebreakskip=0pt plus .1pt
\definecolor{ink}{HTML}{172B48}
\definecolor{blue}{HTML}{174FB7}
\definecolor{teal}{HTML}{00685C}
\definecolor{line}{HTML}{B8C6D8}
\definecolor{tint}{HTML}{EDF4FF}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\color{blue}\bfseries SIGNAL PROCESSING\quad /\quad NUMBER}
\fancyhead[R]{\small\color{ink}SHORT}
\fancyfoot[L]{\small\color{ink}KIND}
\fancyfoot[R]{\bfseries\color{blue}\thepage}
\renewcommand{\headrulewidth}{0.35pt}
\setlength{\parindent}{0pt}
\setlength{\parskip}{2pt}
\setlength{\emergencystretch}{3em}
\newcommand{\tagline}[1]{\par\vspace{7pt}{\small\color{blue}\bfseries #1}\par\nobreak}
\newcommand{\watchlink}[2]{\hfill\href{#1}{{\color{teal}\bfseries\underline{\strut #2}}}}
\newcommand{\titleline}[1]{{\fontsize{18pt}{23pt}\selectfont\bfseries #1}\par\vspace{5pt}}
\newcommand{\writeline}{\par\vspace{12pt}{\color{line}\hrule}\par}
\newcommand{\callout}[1]{\par\smallskip{\setlength{\fboxsep}{8pt}\colorbox{tint}{\parbox{\dimexpr\linewidth-16pt}{\color{ink}#1}}}\par}
\newcommand{\block}[2]{\par\noindent\begin{minipage}[t]{.055\textwidth}\color{blue}\bfseries #1\end{minipage}\begin{minipage}[t]{.94\textwidth}#2\end{minipage}\par}
\begin{document}\color{ink}
\fontsize{10.3pt}{15pt}\selectfont
"""


def heading(n, i, title):
    return rf"\tagline{{{title}\watchlink{{{Episode(n, i).url}}}{{영상 {i:02}}}}}"


def workshop(n, labs, *, answers):
    title = "필기와 서술형 풀이" if answers else "손으로 풀고 Python으로 확인하기"
    body = [r"\titleline{" + title + "}"]
    if not answers:
        body.append(
            r"\callout{후보 중에서 빈칸에 맞는 값을 고르고 계산 과정을 쓰세요. "
            r"이어서 Python 한 줄의 출력을 예상한 뒤 실행해 비교하세요. "
            r"\texttt{*}는 곱하기, \texttt{/}는 나누기입니다. \texttt{print}는 결과를 보여 줍니다.}"
        )
    for i, (lab, check) in enumerate(zip(labs, PYTHON_CHECKS[n], strict=True), 1):
        prompt, options, explanation = lab[-1]
        expression, change, result = check
        body.append(heading(n, i, rf"필기 {i}\quad " + plain(lab[0])))
        before, after = prompt.split("□")
        if answers:
            value = BLANK_VALUES[n][i - 1]
            letter = "ABC"[options.split().index(value)]
            filled = r"{\color{teal}\bfseries\underline{\ " + plain(value) + r"\ }}"
            body.append(plain(before) + r"\mbox{" + filled + plain(after) + "}")
            body.append(r"\callout{{\bfseries\color{teal}" + letter + r"}\quad " + plain(explanation) + "}")
        else:
            body.append(plain(before) + r"\mbox{" + plain("□" + after) + "}")
            candidates = [
                r"{\bfseries\color{blue}" + letter + r"}\ " + plain(opt)
                for letter, opt in zip("ABC", options.split(), strict=True)
            ]
            body.append(r"{\small 후보\qquad " + r"\qquad ".join(candidates) + "}")
            body.append(r"\writeline" * 2 + r"\smallskip")
        body.append(
            r"{\small\color{teal}\bfseries Python}\quad "
            + plain(change)
            + r"\quad\mbox{\texttt{print("
            + plain(expression)
            + r")}}"
        )
        body.extend([plain(result) if answers else r"\writeline" * 2, r"\vfill"])
    question, reasoning = ITEMS[n]
    body.extend(
        [
            heading(n, 13, "서술형 응용"),
            md(question),
            r"\callout{" + md(reasoning) + "}" if answers else r"\writeline" * 6,
        ]
    )
    return "\n\n".join(body)


def notes(lesson, labs):
    n = lesson.number
    pages = []
    for i, t in enumerate(lesson.topics, 1):
        body = [
            r"\titleline{" + md(t.title) + r"\hfill{\small\color{blue}" + plain(labs[i - 1][0]) + "}}",
            r"\callout{" + md(t.idea) + "}",
            md(t.theory),
            heading(n, i, rf"실험 {i}\quad " + md(t.lab_title)),
            r"{\centering\includegraphics[width=.95\linewidth,height=40mm,keepaspectratio]{fig-"
            + str(i)
            + r".png}\par}",
        ]
        body.extend(r"\block{" + letter + "}{" + md(task) + "}" for letter, task in zip("ABC", t.tasks))
        body.append(r"\tagline{식으로 확인하기}")
        body.extend(r"\block{" + str(j) + "}{" + md(s) + "}" for j, s in enumerate(t.steps, 1))
        body.append(r"\[ " + t.formula + r" \]")
        body.append(r"{\small " + r"\quad ".join("$" + sym + r"$\ " + md(s) for sym, s in t.symbols.items()) + "}")
        body.append(r"\tagline{계산 예제}" + md(t.example))
        body.append(r"\vfill" + heading(n, i + 3, f"확인 {i}") + question(t.check) + r"\writeline")
        pages.append("\n\n".join(body))
    for start in (0, 3):
        body = [r"\titleline{종합 문제 " + str(start + 1) + "–" + str(start + 3) + "}"]
        for i, q in enumerate(lesson.questions[start : start + 3], start + 1):
            body.extend(
                [
                    heading(n, i + 6, rf"문제 {i}\quad /\quad 난이도 " + q.level),
                    question(q),
                    r"\writeline" * 5,
                    r"\vfill",
                ]
            )
        pages.append("\n\n".join(body))
    return [*pages, workshop(n, labs, answers=False)]


def solutions(lesson, labs):
    n = lesson.number
    first = [r"\titleline{실험별 확인 문제}"]
    for i, t in enumerate(lesson.topics, 1):
        first += [
            heading(n, i + 3, rf"확인 {i}\quad " + md(t.title)),
            md(t.check.prompt),
            r"\callout{" + solution(t.check) + "}",
            r"\vfill",
        ]
    first.append(r"\tagline{다시 설명해 보세요}")
    first.extend(md(s) for s in lesson.summary)
    second = [r"\titleline{종합 문제 풀이}"]
    for i, q in enumerate(lesson.questions, 1):
        second.extend([heading(n, i + 6, f"문제 {i}"), md(q.prompt), solution(q), r"\vfill"])
    return ["\n\n".join(first), "\n\n".join(second), workshop(n, labs, answers=True)]


def compile_pdf(job):
    dest, kind, pages, header, out = job
    tex = header + r"\newpage".join(pages) + r"\end{document}"
    (dest / f"{kind}.tex").write_text(tex)
    proc = subprocess.run(
        ["xelatex", "-no-shell-escape", "-halt-on-error", "-interaction=nonstopmode", f"{kind}.tex"],
        cwd=dest,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if proc.returncode:
        return f"{out.name} failed: {proc.stdout[-700:]}"
    issues = [l for l in (dest / f"{kind}.log").read_text().splitlines() if "Overfull" in l or "Missing character" in l]
    if f"({len(pages)} pages)" not in proc.stdout or issues:
        return f"{out.name} check pagination/fonts: {proc.stdout[-90:]} {list(dict.fromkeys(issues))[:6]}"
    out.write_bytes((dest / f"{kind}.pdf").read_bytes())


def build(args, work):
    from sp.course import lecture

    jobs, figures = [], []
    for n in args.lectures:
        lsn = import_module(f"lectures.lec{n:02}.lesson").LESSON
        labs = import_module(f"lectures.lec{n:02}.walk").LABS
        dest = work / f"lec{n:02}"
        dest.mkdir(parents=True, exist_ok=True)
        for idx in range(3):
            file = dest / f"fig-{idx + 1}.json"
            if not args.text_only or not file.with_suffix(".png").is_file():
                capture(n, idx, file)
                figures.append(file)
        for kind, caption, pages in [
            ("notes", "강의 노트", notes(lsn, labs)),
            ("solutions", "정답과 풀이", solutions(lsn, labs)),
        ]:
            header = (
                HEAD.replace("FONTS", str(args.fonts.resolve()))
                .replace("NUMBER", f"{n:02}")
                .replace("SHORT", lecture(n).short)
                .replace("KIND", caption)
            )
            jobs.append((dest, kind, pages, header, args.output / f"lecture-{n:02}-{kind}.pdf"))
    if figures:
        subprocess.run([args.plot_python, PLOTTER, args.fonts / "NanumGothic-Regular.ttf", *figures], check=True)
    args.output.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        issues = [s for s in pool.map(compile_pdf, jobs) if s]
    if issues:
        raise SystemExit("\n".join(issues))
    print(f"Validated {len(jobs)} PDFs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fonts", type=Path, default=ROOT / "tmp/pdfs")
    parser.add_argument("--work", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "output/pdf")
    parser.add_argument("--plot-python", default=sys.executable)
    parser.add_argument("--text-only", action="store_true", help="Reuse existing plots in the work directory")
    parser.add_argument("lectures", type=int, nargs="*", default=list(range(2, 15)))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        build(args, args.work or Path(tmp))

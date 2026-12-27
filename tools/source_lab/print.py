"""Build A4 writing sheets. Pass the folder with NanumGothic TTF files."""

import json
import sys
from pathlib import Path

import pymupdf
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from sp.course import lecture
from tools.notes.layout import BLUE, GRID, INK, PAPER, SUB, TEAL, H, W, register_fonts, runs, width
from tools.source_lab.build import OUT, clock

register_fonts(Path(sys.argv[1]))


def text(x, y, s, size=10, col=INK, bold=False, limit=510):
    while width(s, size, bold) > limit:
        size -= 0.25
    cv.setFillColor(HexColor(col))
    for font, word in runs(s, bold):
        cv.setFont(font, size)
        cv.drawString(x, H - y, word)
        x += cv.stringWidth(word, font, size)


def para(x, y, s, size=10, limit=502):
    lines = [""]
    for word in s.split():
        joined = (lines[-1] + " " + word).strip()
        if width(joined, size) > limit:
            lines.append(word)
        else:
            lines[-1] = joined
    for j, fragment in enumerate(lines):
        text(x, y + j * 15, fragment, size, limit=limit)
    return len(lines)


def box(x, y, w, h, col):
    cv.setFillColor(HexColor(col))
    cv.roundRect(x, H - y - h, w, h, 6, fill=1, stroke=0)


def rule(y):
    cv.setStrokeColor(HexColor(GRID))
    cv.line(44, H - y, 551, H - y)


def header(p, title):
    text(43, 42, f"SIGNAL PROCESSING     /     SOURCE LAB     +     {num}", 10, TEAL, True)
    text(511, 42, f"{p}  /  3", 10, SUB)
    text(43, 73, title, 18, INK, True)
    url = f"https://sigprocessing.streamlit.app/source-lab?n={n}"
    text(43, 816, url, 9, BLUE)
    cv.linkURL(url, (40, 18, 410, 39))
    text(429, 816, "AI narration   •   KO", 9, SUB)


def sheet(p):
    header(p, lecture(n).title)
    text(
        43,
        95,
        "가운데 입력 u로 계산해 후보에 표시하세요. 값은 유효 숫자 다섯 자리까지 표시합니다. 풀이와 해설은 3쪽에 있습니다.",
        9.5,
        SUB,
    )
    for j in range(3):
        i = (p - 1) * 3 + j
        r = ch["rows"][i]
        top = 122 + 227 * j
        text(43, top, f"{i + 1:02}   {r['name']}", 13, BLUE, True, 380)
        text(442, top, "YouTube   " + clock(r["start"]), 9, TEAL, True)
        cv.linkURL(lecture(n).video_url + "&t=" + str(r["start"]) + "s", (430, H - top - 6, 555, H - top + 13))
        assert para(43, top + 21, r["body"]) <= 4
        box(42, top + 76, 511, 31, PAPER)
        text(52, top + 96, r["formula"], 11, BLUE, True, 485)
        text(
            43,
            top + 126,
            f"{r['param']}   →   u = {r['values'][1]}      /      {r['label']} =  _______________",
            10,
            INK,
            True,
        )
        text(
            43,
            top + 145,
            "A     "
            + r["choices"][0]
            + "             B     "
            + r["choices"][1]
            + "             C     "
            + r["choices"][2],
            10,
            TEAL,
            True,
        )
        rule(top + 173)
        rule(top + 199)
    cv.showPage()


def answers():
    header(3, "Worked Examples   /   손계산과 Python 검산")
    text(
        43,
        96,
        "u는 각 문제의 가운데 입력입니다. 원본에서 읽은 근삿값과 학습용으로 단순화한 수치를 함께 사용합니다.",
        9,
        SUB,
    )
    for i, r in enumerate(ch["rows"]):
        top = 126 + i * 112
        answer = r["shown"][1]
        letter = "ABC"[r["choices"].index(answer)]
        text(43, top, f"{i + 1:02}   {r['name']}", 12, TEAL, True, 350)
        text(423, top, letter + "     " + answer, 12, BLUE, True, 120)
        assert para(43, top + 20, r["voice"][1]) <= 3
        prefix = "z = np.exp(1j*np.pi*u)   |   " if "polyval" in r["expr"] else ""
        text(43, top + 62, f"u = {r['values'][1]}    /    " + prefix + "answer = " + r["expr"], 9, BLUE)
        text(43, top + 80, "    •    ".join(f"u = {u}   →   {v}" for u, v in zip(r["values"], r["shown"])), 9, SUB)
        rule(top + 95)
    cv.showPage()


allnotes = pymupdf.open()
for ch in json.loads((OUT / "coverage.json").read_text()):
    n = ch["n"]
    num = f"{n:02}"
    path = OUT / (num + ".pdf")
    cv = Canvas(str(path), pagesize=(W, H), invariant=1)
    cv.setTitle("Source Lab " + num + " | " + lecture(n).title)
    sheet(1)
    sheet(2)
    answers()
    cv.save()
    with pymupdf.open(path) as child:
        allnotes.insert_pdf(child)
allnotes.set_toc([[1, f"{n:02}  {lecture(n).title}", n * 3 - 2] for n in range(1, 15)])
allnotes.save(OUT / "all.pdf", garbage=4, deflate=True)

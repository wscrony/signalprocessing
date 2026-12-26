"""Build Fourier Lab A4 PDFs with the per-episode scripts next to the figures.

Run python -m tools.notes.fourier after the offline video export. The PDF
dependencies and Nanum Gothic font files are the same as for lecture01.py.
Place the two NanumGothic TTF files under tmp/pdfs or tmp/pdfs/fourier.
"""

import math
from pathlib import Path

import matplotlib as mpl
import numpy as np
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from .fourier_captions import READING
from .fourier_practice import PRACTICE, QUIZ
from .fourier_topics import TOPICS
from .layout import BLUE, GRID, INK, ORANGE, PAPER, ROOT, SUB, TEAL, WHITE, Book, C, D, H, L, R, register_fonts, width

SITE = "https://sigprocessing.streamlit.app/"
FINAL = ROOT / "assets" / "fourier" / "lab"
BUILD = ROOT / "tmp" / "pdfs" / "fourier"
MONO = "Mono"
MINT = "#eaf7f6"
PALE = "#f7f9fc"
SLATE = "#aabdd3"
TOTAL = 28

# Values are listed in the exact order of the handwriting boxes.
ANSWERS = [
    ("0", "1"),
    ("1", "0", "−1"),
    ("0", "6"),
    ("0", "0.5"),
    ("1/4", "0", "−1"),
    ("−i", "2", "1/2", "1/6"),
    ("0", "1/2"),
    ("1", "0", "0.5"),
    ("0", "0.5", "0.5"),
    ("10", "10/9", "28", "28/54"),
    ("1.5", "3"),
    ("(0.5, 0)", "(0, 0.5)"),
    ("1", "2"),
    ("1.2732", "0.9216"),
    ("18", "300"),
    ("0.499", "0", "0.499"),
    ("2500", "2700", "(1, 0)"),
    ("0.32", "0.735"),
    ("18", "0.5", "3"),
]


def wrap(s, size, line_length, bold=False):
    words = s.split()
    result = []
    line = ""
    for word in words:
        cand = f"{line} {word}" if line else word
        if width(cand, size, bold) > line_length:
            result.append(line)
            line = word
        else:
            line = cand
    if line:
        result.append(line)
    return result


class Workbook(Book):
    def __init__(self, file, solutions):
        self.solutions = solutions
        self.key = TEAL if solutions else BLUE
        self.tint = MINT if solutions else PAPER
        self.total = TOTAL
        self.i = 0
        self.cv = Canvas(str(file), pagesize=A4, invariant=1, pageCompression=1, initialFontName="en0")
        self.cv.setTitle("Fourier Lab | " + ("정답과 풀이" if solutions else "강의 노트와 연습문제"))
        self.cv.setCreator("Signal Processing / Fourier Lab")
        self.cv.setAuthor("Signal Processing")
        self.cv.setSubject("Fourier Transform / Python / 19개 주제")
        self.cv.showOutline()

    def paragraph(self, y, s, *, size=10.8, x=L, length=D, lines=2, dy=17.5, color=INK, bold=False):
        arranged = wrap(s, size, length, bold)
        if len(arranged) > lines:
            raise ValueError(f"p{self.i} need {len(arranged)} rows, got {lines}, {s}")
        for i, line in enumerate(arranged):
            self.text(x, y + i * dy, line, size, color, bold, limit=length)
        return y + dy * len(arranged)

    def fit(self, x, y, s, size, length, color=INK, bold=False, align="left", smallest=8.9):
        size = min(size, size * length / max(width(s, size, bold), 1))
        if size < smallest:
            raise ValueError(f"p{self.i} text too small {size:.1f}: {s}")
        self.text(x, y, s, size, color, bold, align=align, limit=length + 0.1)

    def open_page(self, title, prompt, topic, *, label="", practice=False):
        if self.i:
            self.cv.showPage()
        self.i += 1
        i = self.i
        dest = f"page-{i}"
        self.cv.bookmarkPage(dest)
        self.cv.addOutlineEntry(f"{i:02d}   {title}", dest)
        self.line(L, 49, R, 49, INK, 0.9)
        for j in range(8):
            height = [3, 6, 4, 10, 7, 2, 5, 3][j]
            self.line(L + 1 + 3 * j, 36 - height / 2, L + 1 + 3 * j, 36 + height / 2, self.key, 1.8)
        self.text(L + 31, 39, "SIGNAL PROCESSING", 9, INK, True)
        self.text(L + 155, 39, "FOURIER LAB", 9, self.key, True)
        self.text(
            R,
            39,
            "정답과 풀이    /    SOLUTIONS" if self.solutions else "강의 노트    /    WORKBOOK",
            9,
            self.key,
            True,
            "right",
        )
        self.box(L, 61, 36, 27, self.key, r=4)
        self.text(L + 18, 79.6, label or f"{i:02d}", 13.5, WHITE, True, "center")
        self.fit(L + 47, 81, title, 21, D - 48, INK, True)
        self.fit(L, 109, prompt, 12.8, D, self.key, True)
        self.line(L, 786, R, 786, GRID, 0.9)
        self.text(L, 806, "실습 열기  ↗", 9.2, self.key, True)
        self.text(L + 76, 806, "영상 보기  ↗", 9.2, self.key, True)
        self.link(L - 3, 792, L + 65, 813, SITE + "lecture-01-fourier?lab=" + topic.slug)
        self.link(L + 73, 792, L + 140, 813, SITE + "fourier-videos?lab=" + topic.slug)
        if practice:
            self.text(C + 20, 806, "sigprocessing.streamlit.app", 8.9, SUB, False, "center")
        else:
            target = 20 + (i - 1) // 3
            self.text(C + 20, 806, f"추가 연습문제 {i:02d}번    /    {target}쪽  →", 9.1, SUB, True, "center")
            self.cv.linkRect("", f"page-{target}", (C - 56, H - 817, C + 100, H - 792), relative=0, thickness=0)
        self.text(R, 806, f"{i:02d}   /   {TOTAL}", 9.2, INK, True, "right")

    def block(self, y, s, other=""):
        self.text(L, y, s, 12.2, self.key, True)
        if other:
            self.text(R, y, other, 9, SUB, True, "right")

    def code_block(self, x, y, w, h, lines, label):
        self.box(x, y, w, h, PALE, GRID, r=5)
        self.text(x + 12, y + 17, label, 9.2, self.key, True)
        self.line(x + 11, y + 24, x + w - 11, y + 24)
        rows = lines.strip().splitlines()
        cell = pdfmetrics.stringWidth("0", MONO, 1)
        spacing = min(14.0, (h - 36) / len(rows))
        sz = min(10.0, (w - 43) / max(map(len, rows)) / cell, spacing * 0.9)
        if sz < 8.1:
            raise ValueError(f"p{self.i} code tiny {sz:.2f} : {rows}")
        offset = (h - 36 - len(rows) * spacing) / 2
        for k, row in enumerate(rows, 1):
            ty = y + 28 + offset + spacing * k
            self.text(x + 21, ty, str(k), 7.8, SUB, False, "right")
            self.cv.setFillColor(HexColor(self.key if row.startswith(("print", "out")) else INK))
            self.cv.setFont(MONO, sz)
            self.cv.drawString(x + 29, H - ty, row)

    def example(self, topic):
        i = self.i
        self.paragraph(134, topic.intro, size=10.8, lines=2, dy=17)
        self.box(L, 166, D, 51, self.tint, r=5)
        self.math(C, 191, topic.equation, size=15.6, limit=D - 25)
        self.box(L, 229, 213, 169, WHITE, GRID)
        self.fit(L + 11, 246, topic.graph, 9.2, 191, SUB, True, smallest=8.5)
        self.line(L + 11, 253, L + 202, 253)
        graph(self, i, L + 106.5, 324)
        main = FINAL / f"{i:02d}.py.txt"
        if self.solutions:
            script = "import numpy as np\n" + topic.code + "\nprint(np.round(out, 6))"
            label = "NumPy   /   식으로 다시 계산하기"
        else:
            script = main.read_text().strip()
            label = f"Python   /   영상 예제 {i:02d}"
        self.code_block(L + 225, 229, D - 225, 169, script, label)
        self.paragraph(420, topic.meaning if self.solutions else READING[i - 1], size=10.35, lines=2, dy=16.2)
        self.line(L, 451, R, 451, GRID, 0.75)

    def fields(self, topic, y):
        labels = topic.fields.split(" | ")
        count = len(labels)
        assert count == len(ANSWERS[self.i - 1])
        if self.solutions:
            for j, (key, answer) in enumerate(zip(labels, ANSWERS[self.i - 1], strict=True)):
                x = L + j * D / count
                w = D / count - 4
                self.box(x, y, w, 46, self.tint, r=4)
                self.fit(x + w / 2, y + 14, key, 9, w - 10, SUB, True, align="center")
                self.fit(x + w / 2, y + 34, answer, 13.7, w - 10, self.key, True, align="center")
        else:
            for j, key in enumerate(labels):
                x = L + j * D / count
                w = D / count - 4
                self.fit(x + 6, y + 9, key, 9.6, w - 10, SUB, True)
                self.line(x + 5, y + 39, x + w - 5, y + 39, BLUE, 0.85)

    def topic_page(self, topic):
        self.open_page(topic.title, topic.question, topic)
        self.example(topic)
        if self.solutions:
            self.block(475, "필기란 정답", "같은 번호의 강의 노트와 대조하세요.")
            self.fields(topic, 487)
            for j, line in enumerate(topic.steps, 1):
                y = 555 + (j - 1) * 44
                self.dot(L + 9, y - 3, self.key, 8)
                self.text(L + 9, y, str(j), 8.5, WHITE, True, "center")
                self.paragraph(y, line, x=L + 25, length=D - 25, size=10.2, lines=2, dy=16.2)
            self.box(L, 681, D, 87, PALE, GRID)
            self.text(L + 13, 701, "한 걸음 더  /  해설", 10.6, TEAL, True)
            self.paragraph(721, topic.check, x=L + 13, length=D - 26, lines=3, size=10.25, dy=16)
        else:
            self.block(475, "영상 연습문제", "먼저 계산하고 아래 후보에서 골라 쓰세요.")
            self.paragraph(496, topic.given, lines=3, size=10.4, dy=16.5)
            self.text(L, 551, "후보", 9.8, TEAL, True)
            self.fit(L + 34, 551, topic.choices, 10.0, D - 34, INK, True)
            self.fields(topic, 567)
            self.write(635, 1)
            self.block(664, "한 걸음 더")
            start = self.paragraph(685, topic.why, size=10.5, lines=2, dy=16)
            self.write(724 if start > 710 else 718, 3, 23)

    def problems(self, items, start, quiz=False):
        top = TOPICS[18 if quiz else start - 1]
        title = "Quiz" if quiz else "Practice"
        title += f"    /    {start:02d} - {start + len(items) - 1:02d}"
        prompt = "선택한 이유도 한 줄로 적어 보세요." if quiz else "계산 과정을 쓰고 수치가 무엇을 뜻하는지 설명하세요."
        if self.solutions:
            prompt = "정답을 확인한 뒤, 계산에 사용한 가정과 단위를 대조하세요."
        self.open_page(title, prompt, top, label="Q" if quiz else "P", practice=True)
        block = 161 if quiz else 215
        for j, item in enumerate(items):
            q = start + j
            y = 129 + j * block
            self.line(L, y, R, y, GRID, 0.8)
            self.text(L, y + 21, f"{q:02d}", 12, self.key, True)
            p = 19 if quiz else {20: 18, 21: 9}.get(q, q)
            section = "q" if quiz else "p"
            self.fit(L + 29, y + 21, item.title, 11.6, D - 205, INK, True)
            self.text(R - 103, y + 20, "풀이 영상  ↗", 9.2, self.key, True, "right")
            self.link(R - 169, y + 6, R - 102, y + 26, SITE + f"fourier-videos?solve={section}{q:02d}")
            self.text(R, y + 20, f"{item.kind}   /   실습 {p:02d}  ↗", 9, SUB, True, "right")
            self.link(R - 101, y + 6, R, y + 26, SITE + "lecture-01-fourier?lab=" + TOPICS[p - 1].slug)
            if self.solutions:
                self.box(L, y + 34, D, 29, self.tint, r=3)
                self.fit(L + 11, y + 53, item.answer, 10.9, D - 22, self.key, True)
                self.paragraph(y + 83, item.working, lines=4 if quiz else 6, size=10.55, dy=17.2)
                if not quiz:
                    self.text(L, y + 192, f"다시 보기   /   {p:02d}   {TOPICS[p - 1].title}  ↗", 9.1, TEAL, True)
                    self.cv.linkRect("", f"page-{p}", (L, H - y - 200, L + 280, H - y - 176), relative=0, thickness=0)
            else:
                pos = self.paragraph(y + 43, item.prompt, lines=3, size=10.6, dy=16.5)
                if item.kind == "객관식":
                    self.fit(L, pos + 6, item.data, 10.5, D, self.key, True, smallest=8.9)
                    pos += 24
                else:
                    pos = self.paragraph(pos + 4, item.data, lines=2, size=9.9, color=SUB, dy=15)
                limit = y + block - 16
                count = max(1, 1 + int((limit - pos - 7) / 23))
                if pos + 6 > limit:
                    raise ValueError(f"No workspace p{self.i} q{q}")
                self.write(limit - (count - 1) * 23, count, 23)


def graph(b, i, cx, cy):
    """A small vector figure per problem. Axis values are never needed for exact answers."""
    x0 = cx - 76
    x1 = cx + 87
    y0 = cy - 48
    y1 = cy + 39

    def label(dx, dy, s, color=SUB, size=8.6, bold=False):
        b.text(cx + dx, cy + dy, s, size, color, bold, "center")

    if i == 1:
        pts = np.arange(6) * 24 + 7
        for p in range(6):
            x = cx - 81 + p * 32.4
            b.line(x, cy - 7, x, cy + 15, GRID, 0.8)
            b.dot(x, cy - 7, BLUE, 3.5)
            label(x - cx, 28, str(pts[p]))
            if p < 5:
                b.line(x + 4, cy - 7, x + 28.4, cy - 7, SLATE, 1)
                b.arrow(x + 1, cy - 30, x + 31, cy - 30, TEAL, 0.8)
        label(0, -42, "+24 h", TEAL, 9.5, True)
        label(0, 47, "Time (h)")
        return
    if i == 5:
        rad = 42
        theta = np.linspace(0, 2 * math.pi, 101)
        b.line(cx - 63, cy, cx + 63, cy, SLATE)
        b.line(cx, cy - 56, cx, cy + 54, SLATE)
        b.path(zip(cx + rad * np.cos(theta), cy - rad * np.sin(theta)), BLUE, 1.4)
        b.arrow(cx, cy, cx + rad, cy, TEAL, 1.9)
        a = np.linspace(0, 1.0, 21)
        b.path(zip(cx + 23 * np.cos(a), cy + 23 * np.sin(a)), ORANGE, 1.2)
        b.arrow(
            cx + 23 * np.cos(a[-3]),
            cy + 23 * np.sin(a[-3]),
            cx + 23 * np.cos(a[-1]),
            cy + 23 * np.sin(a[-1]),
            ORANGE,
            1.1,
        )
        label(56, -9, "(1, 0)", TEAL)
        label(-10, -47, "y")
        label(70, 3, "x")
        label(-35, 55, "Clockwise", ORANGE, 8.5, True)
        return
    if i == 15:
        for n in range(13):
            pos = cx - 84 + 14 * n
            b.line(pos, cy - 20, pos, cy - 13, INK, 0.8)
            b.line(pos, cy + 7, pos, cy + 14, SLATE, 0.8)
            if n % 3 == 0:
                label(pos - cx, -27, str(n), BLUE, 9, True)
                label(pos - cx, 28, f"{n / 6:g}", TEAL, 9, True)
                b.line(pos, cy - 12, pos, cy + 6, GRID, 0.7, True)
        b.line(cx - 84, cy - 14, cx + 84, cy - 14, BLUE, 1.4)
        b.line(cx - 84, cy + 8, cx + 84, cy + 8, TEAL, 1.4)
        label(0, -45, "Bin k", BLUE, 9.2, True)
        label(0, 48, "Frequency (Hz)", TEAL, 9.2, True)
        return
    if i == 17:
        b.box(cx - 42, cy - 26, 84, 58, "#ffe6e2", r=1)
        b.line(cx - 81, cy + 24, cx + 81, cy + 24, SUB)
        a = cx - 42
        b.arrow(cx, cy - 36, a, cy - 36, TEAL, 1.1)
        b.arrow(cx, cy - 36, cx + 42, cy - 36, TEAL, 1.1)
        label(0, -45, "B = 200 Hz", TEAL, 9, True)
        for d, edge in ((-42, "2500"), (42, "2700")):
            b.line(cx + d, cy - 28, cx + d, cy + 26, TEAL, 0.8, True)
            label(d, 41, edge if b.solutions else "?", TEAL, 9, True)
        b.line(cx, cy - 22, cx, cy + 24, ORANGE, 2)
        b.dot(cx, cy - 22, ORANGE, 3)
        label(0, 41, "2600", INK, 9, True)
        return
    if i == 18:
        for r in range(8):
            for c in range(8):
                v = round(255 * (0.5 + 0.3 * math.cos(2 * math.pi * c / 4)))
                b.box(cx - 79 + 13 * c, cy - 51 + 13 * r, 12.5, 12.5, "#" + ("%02x" % v) * 3, r=0)
        b.line(cx - 79, cy - 54, cx + 24, cy - 54, SUB, 0.6)
        label(61, -32, "(u, v)", SUB, 9.1)
        label(61, -16, "(2, 0)", BLUE, 10.4, True)
        label(61, 8, "u = 2", TEAL, 9, True)
        label(61, 23, "v = 0", TEAL, 9, True)
        return
    if i == 19:
        b.box(cx - 43, cy - 51, 86, 29, PAPER, GRID)
        label(0, -33, "X[k]", BLUE, 11, True)
        for d, t, name in [(-49, "÷ N", "Mean"), (49, "× Δt", "Integral")]:
            b.arrow(cx + 0.5 * d, cy - 18, cx + d, cy + 13, TEAL, 1)
            label(1.42 * d, 0, t, TEAL, 9.0, True)
            b.box(cx + d - 44, cy + 19, 88, 29, MINT, r=3)
            label(d, 37, name, TEAL, 10, True)
        return

    axes = {
        2: ((0, 1), (0, 2.2), [0, 1 / 3, 2 / 3, 1], [0, 1, 2]),
        3: ((0, 1), (0, 2.2), [0, 1 / 3, 2 / 3, 1], [0, 1, 2]),
        4: ((0, 4), (0, 1.2), list(range(5)), [0, 0.5, 1]),
        6: ((0, 4), (0, 2.2), list(range(5)), [0, 1, 2]),
        7: ((0, 1), (-1.1, 1.1), [0, 0.5, 1], [-1, 0, 1]),
        8: ((0, 1), (-1.1, 2.2), [0, 0.5, 1], [-1, 0, 1, 2]),
        9: ((0, 1), (-2.1, 2.1), [0, 0.5, 1], [-2, 0, 2]),
        10: ((0, 4.5), (0, 2.2), [0, 1, 2, 3, 4.5], [0, 1, 2]),
        11: ((0, 6), (-1.2, 1.2), [0, 3, 6], [-1, 0, 1]),
        12: ((0, 1), (-1.1, 1.1), [0, 0.5, 1], [-1, 0, 1]),
        13: ((0, 6), (0, 1.1), [0, 3, 6], [0, 0.5, 1]),
        14: ((0, 2.4), (-1.5, 1.5), [0, 0.6, 1.2, 1.8, 2.4], [-1, 0, 1]),
        16: ((0, 3), (-1.2, 1.2), [0, 1, 2, 3], [-1, 0, 1]),
    }
    bounds, vertical, ticks, values = axes[i]
    X, Y = b.axes(x0, y0, x1 - x0, y1 - y0, bounds, vertical, (), values)
    if vertical[0] < 0:
        b.line(x0, Y(0), x1, Y(0), SLATE)
    for j, tick in enumerate(ticks):
        b.line(X(tick), y1, X(tick), y1 + 3, SUB, 0.7)
        text = ["0", "1/3", "2/3", "1"][j] if i in (2, 3) else f"{tick:g}"
        b.text(X(tick), y1 + 14, text, 8.4, SUB, False, "center")
    axis = {4: "f (Hz)", 6: "k", 13: "f (Hz)", 16: "t (ms)"}.get(i, "t (s)")
    b.text(x1, cy + 65, axis, 7.8, SUB, False, "right")

    def path(fn, color=BLUE, dash=False, w=1.4):
        t = np.linspace(bounds[0], bounds[1], 501)
        b.path(zip(X(t), Y(fn(t))), color, w, dash)

    def co(t, f=3, p=0):
        return np.cos(2 * np.pi * f * t + p)

    def unit(t):
        return 1 + co(t)

    if i in (2, 3, 10):
        path(unit)
        ticks = {2: np.arange(12) / 12, 3: np.arange(3) / 3, 10: np.arange(9) / 2}[i]
        for j, x in enumerate(ticks):
            b.dot(X(x), Y(unit(x)), ORANGE if i == 3 or (i == 2 and j == 1) else TEAL, 2.6)
    elif i == 4:
        for x, y in [(2, 0), (3, 0.5)]:
            b.line(X(x), Y(0), X(x), Y(0.95), TEAL, 1.1, True)
            if b.solutions:
                b.dot(X(x), Y(y), BLUE, 3.4)
            b.text(X(x), Y(1.06), f"{y:g}" if b.solutions else "?", 9, TEAL, True, "center")
        b.text(x0 + 5, y0 + 9, "Mean x", 8.0, SUB)
    elif i == 6:
        path(lambda t: unit(t / 12))
        for j, y in enumerate((2, 1, 0, 1)):
            b.line(X(j), Y(y), X(j + 1), Y(y), TEAL, 1.3)
            b.line(X(j + 1), Y(0), X(j + 1), Y(y), SLATE, 0.6, True)
            b.dot(X(j), Y(y), ORANGE, 2.6)
    elif i == 7:
        path(lambda t: co(t) * co(t, 2))
    elif i == 8:
        path(unit)
        path(co, TEAL, True)
    elif i == 9:
        path(lambda t: co(t) + co(t, 2))
    elif i == 11:
        path(lambda t: co(t, 2), BLUE, False, 1.1)
        b.line(X(3), y0, X(3), y1, ORANGE, 1.2, True)
    elif i == 12:
        path(co)
        path(lambda t: co(t, p=np.pi / 2), TEAL, True)
    elif i == 13:
        path(lambda t: np.exp(-np.pi * (t - 3) ** 2))
        path(lambda t: np.exp(-np.pi * (0.5 * (t - 3)) ** 2), TEAL, True)
    elif i == 14:
        path(lambda t: 4 / np.pi * np.sin(2 * np.pi * t / 2.4), TEAL, True)
        path(lambda t: sum(4 / np.pi / m * np.sin(2 * np.pi * t * m / 2.4) for m in (1, 3, 5, 7)))
    elif i == 16:
        path(lambda t: co(t, 293.66 / 1000))
        path(lambda t: co(t, 0.440), TEAL, True)
    legend = {
        8: ("c = 1", "c = 0"),
        12: ("0°", "90°"),
        13: ("s = 1", "s = 0.5"),
        14: ("4", "1"),
        16: ("D", "A"),
    }
    if i in legend:
        for j, t in enumerate(legend[i]):
            a = x0 + 54 * j
            color = BLUE if j == 0 else TEAL
            b.line(a, cy + 62, a + 12, cy + 62, color, 1.1, bool(j))
            b.text(a + 16, cy + 65, t, 7.4, color, True)


def build():
    register_fonts(BUILD if (BUILD / "NanumGothic-Regular.ttf").exists() else BUILD.parent)
    mono = Path(mpl.get_data_path()) / "fonts" / "ttf" / "DejaVuSansMono.ttf"
    pdfmetrics.registerFont(TTFont(MONO, str(mono)))
    assert len(TOPICS) == 19 and len(PRACTICE) == 21 and len(QUIZ) == 8
    for i, topic in enumerate(TOPICS):
        candidates = {s.strip().split("   (중복")[0] for s in topic.choices.split("    /    ")}
        assert set(ANSWERS[i]) <= candidates, (topic.slug, ANSWERS[i], candidates)
        scope = {"np": np}
        exec(topic.code, scope)
        np.testing.assert_allclose(scope["out"], topic.expected, atol=1e-11)
    FINAL.mkdir(parents=True, exist_ok=True)
    for suffix in ["notes", "solutions"]:
        pdf = Workbook(FINAL / f"{suffix}.pdf", suffix == "solutions")
        for topic in TOPICS:
            pdf.topic_page(topic)
        for j in range(0, len(PRACTICE), 3):
            pdf.problems(PRACTICE[j : j + 3], j + 1)
        for j in range(0, len(QUIZ), 4):
            pdf.problems(QUIZ[j : j + 4], j + 1, quiz=True)
        pdf.close()


if __name__ == "__main__":
    build()

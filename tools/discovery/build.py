"""Generate the assumptions sequence in the Streamlit player and PDF.

From the repository root run python -m tools.discovery.build FONT_FOLDER
using NanumGothic-Regular.ttf and NanumGothic-Bold.ttf. Original video
scene numbers are stable. Use the unchanged PNGs for the original scenes.
"""

import json
import math
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pymupdf
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from tools.notes.layout import register_fonts, runs, width

ROOT = Path(__file__).resolve().parents[2]
ASSET = ROOT / "assets/fourier/discovery"
INK, SUB, C, S, G, RULE = "#102945", "#496480", "#164add", "#c94204", "#00705d", "#d3dfed"
pi = math.pi
cos, sin = math.cos, math.sin


def text(x, y, s, size=18, color=INK, bold=False, anchor="left", limit=862):
    while width(s, size, bold) > limit:
        size -= 0.25
    assert size >= 13, (s, size)
    if anchor == "center":
        x -= width(s, size, bold) / 2
    if anchor == "right":
        x -= width(s, size, bold)
    assert x >= 12 and x + width(s, size, bold) <= 948, (x, s)
    cv.setFillColor(HexColor(color))
    for f, r in runs(s, bold):
        cv.setFont(f, size)
        cv.drawString(x, 540 - y, r)
        x += cv.stringWidth(r, f, size)


def line(x, y, xx, yy, color=RULE, w=1, dash=False):
    cv.setStrokeColor(HexColor(color))
    cv.setLineWidth(w)
    cv.setDash([5, 4] if dash else [])
    cv.line(x, 540 - y, xx, 540 - yy)


def dot(x, y, c=C, r=4):
    cv.setFillColor(HexColor(c))
    cv.circle(x, 540 - y, r, fill=1, stroke=0)


def plot(
    x,
    title,
    fn,
    *,
    ys=(-1, 0, 1),
    end=1,
    ticks=None,
    marks=(),
    extra=None,
    base=None,
    col=C,
    side=377,
    rectangles=None,
    stems=False,
):
    text(x, 181, title, 18, INK, True, limit=side + 26)
    x += 25

    def X(t):
        return x + t * side / end

    def Y(y):
        return 352 - 133 * (y - ys[0]) / (ys[-1] - ys[0])

    for y in ys:
        line(x, Y(y), X(end), Y(y), "#87a0b9" if y == 0 else RULE, 1.1 if y == 0 else 0.65)
        text(x - 9, Y(y) + 4, str(y).replace("-", "−"), 13, SUB, anchor="right")
    for t in ticks or (0, 0.25, 0.5, 0.75, 1):
        text(X(t), 375, f"{t:g}", 13, SUB, anchor="center")
    text(X(end), 396, "시간 (s)", 13, SUB, anchor="right")
    if base is not None:
        line(x, Y(base), X(end), Y(base), G, 1.5, True)
    for func, color in [(extra, SUB), (fn, col)]:
        if func is None:
            continue
        cv.setStrokeColor(HexColor(color))
        cv.setLineWidth(1.6 if func == extra else 2.7)
        cv.setDash([4, 4] if func == extra else [])
        p = cv.beginPath()
        for j in range(401):
            t = j * end / 400
            (p.lineTo if j else p.moveTo)(X(t), 540 - Y(func(t)))
        cv.drawPath(p)
    cv.setDash([])
    for a, b in rectangles or []:
        line(X(a), Y(0), X(a), Y(1), col, 2.6)
        line(X(a), Y(1), X(b), Y(1), col, 2.6)
        line(X(b), Y(1), X(b), Y(0), col, 2.6)
    for t, v in marks:
        if stems:
            line(X(t), Y(0), X(t), Y(v), S, 1.8)
        dot(X(t), Y(v), S, 4.6)


def pair(a, b):
    text(251, 432, a, 19, C, True, "center", 402)
    text(702, 432, b, 19, S, True, "center", 402)


def table(headers, rows, cols):
    gap = 211 / len(rows)
    for i, row in enumerate([headers] + rows):
        for j, val in enumerate(row):
            x = cols[j]
            lim = cols[j + 1] - x - 13
            text(
                x,
                185 if not i else 208 + (i - 0.43) * gap,
                val,
                16 if not i else 19,
                SUB if not i else C if j == 0 else INK,
                True if not i or j == 0 else False,
                limit=lim,
            )
        y = 199 + gap * i
        line(49, y, 911, y, RULE if i else INK, 1 if i else 1.6)


def diagram(step):
    i = [1, 2, 3, "phase", 4, "projection", "combine", "amplitude", *range(5, 17)][step - 1]
    a, b = 49, 507

    def c(t):
        return cos(2 * pi * t)

    def z(t):
        return 2 + 3 * c(t)

    def y(t):
        return z(t) + 4 * sin(2 * pi * t)

    raw = [(0, 5), (0.25, 6), (0.5, -1), (0.75, -2)]
    if i == 1:
        table(
            ["단계", "처음 정한 조건", "바꿔 볼 조건", "새로 필요한 방법"],
            [
                ("01", "꼭대기에서 출발", "중심선과 출발점을 모른다", "평균을 빼고 두 방향으로 잰다"),
                ("02", "1 Hz 진동 한 개", "여러 주파수가 섞여 있다", "후보마다 곱해서 더한다"),
                ("03", "1초마다 반복", "반복 간격이 다르다", "한 주기 T에 맞춰 기준을 바꾼다"),
                ("04", "주기적으로 반복", "딱 한 번만 켜진다", "복사 간격을 늘려 적분으로 바꾼다"),
                ("05", "연속 파형을 안다", "유한한 표본만 받는다", "DFT를 계산하고 한계를 확인한다"),
            ],
            [49, 128, 350, 616, 925],
        )
    if i == 2:
        plot(a, "기준 파동 C(t)   ·   1 Hz", c, ys=(-3, -1, 0, 1, 3), marks=[(0, 1), (0.5, -1)])
        plot(
            b,
            "진폭만 3배로 키운 신호   ·   1 Hz",
            lambda t: 3 * c(t),
            ys=(-3, -1, 0, 1, 3),
            marks=[(0, 3), (0.5, -3)],
            col=S,
        )
        pair("C(t) = cos(2πt)", "x(t) = 3 C(t)     →     x(0) = 3")
    if i == 3:
        plot(a, "이동 전   ·   중심선 0", lambda t: 3 * c(t), ys=(-3, 0, 2, 5), base=0, marks=[(0, 3), (0.5, -3)])
        plot(b, "이동 후   ·   중심선 +2", z, ys=(-3, 0, 2, 5), base=2, marks=[(0, 5), (0.5, -1)], col=S)
        pair("3 cos(2πt)     ·     최저 −3, 최고 3", "2 + 3 cos(2πt)     ·     최저 −1, 최고 5")
    if i == "phase":
        plot(a, "0초에 꼭대기에서 출발", z, ys=(-1, 0, 2, 5), base=2, marks=[(0, 5), (0.25, 2)])
        plot(
            b,
            "0.25초 뒤에 꼭대기에 도착",
            lambda t: z(t - 0.25),
            ys=(-1, 0, 2, 5),
            base=2,
            marks=[(0, 2), (0.25, 5)],
            col=S,
        )
        pair("2 + 3 cos(2πt)", "2 + 3 cos(2πt − π/2)")
    if i == "projection":
        table(
            ["시각 t", "높이 x", "y = x − 2", "C = cos(2πt)", "S = sin(2πt)", "y = aC + bS"],
            [
                ("0초", "5", "3", "1", "0", "a = 3"),
                ("0.25초", "6", "4", "0", "1", "b = 4"),
                ("0.5초", "−1", "−3", "−1", "0", "−a = −3"),
                ("0.75초", "−2", "−4", "0", "−1", "−b = −4"),
            ],
            [49, 181, 282, 416, 588, 754, 923],
        )
        text(480, 448, "신호와 두 기준이 모두 1초에 한 바퀴를 돈다.", 18, G, True, "center")
    if i == "combine":
        plot(
            a,
            "두 항   ·   실선 3 cos θ, 점선 4 sin θ",
            lambda t: 3 * c(t),
            extra=lambda t: 4 * sin(2 * pi * t),
            ys=(-5, 0, 3, 4, 5),
            marks=[(0, 3), (0.25, 4)],
        )
        peak = math.atan2(4, 3) / (2 * pi)
        plot(
            b,
            "같은 시각의 높이를 더한 파동",
            lambda t: y(t) - 2,
            ys=(-5, 0, 3, 4, 5),
            col=G,
            marks=[(0, 3), (0.25, 4)],
        )
        xx = b + 25 + 377 * peak
        line(xx, 219, xx, 285.5, INK, 1.6, True)
        dot(xx, 219, G, 5)
        text(xx + 10, 274, "A", 17, INK, True)
        pair("θ = 2πt     ·     3 cos θ + 4 sin θ", "A cos(θ − φ)     ·     A ≥ 0")
    if i == "amplitude":
        for j, (label, formula, color) in enumerate(
            [
                ("1    측정값으로 얻은 식", "y = 3 cos θ + 4 sin θ     (θ = 2πt)", C),
                ("2    하나의 파동으로 쓰기", "y = A cos(θ − φ)", G),
                ("3    덧셈정리로 펼치기", "y = (A cos φ) cos θ + (A sin φ) sin θ", G),
                ("4    같은 항의 계수 맞추기", "3 = A cos φ               4 = A sin φ", C),
                ("5    제곱해서 더하기", "3² + 4² = A² (cos²φ + sin²φ) = A²", INK),
                ("6    진폭 읽기", "A = √(9 + 16) = 5", S),
            ]
        ):
            row = 184 + 49 * j
            text(a, row, label, 17, SUB, True)
            text(358, row, formula, 21, color, True)
            if j < 5:
                line(49, row + 14, 911, row + 14)
    if i == 4:
        plot(a, "반 바퀴씩 떨어진 네 점", None, ys=(-2, 0, 2, 4, 6), base=2, marks=raw, stems=True)
        text(b, 181, "반 주기 뒤에는 진동의 부호가 바뀐다", 18, INK, True)
        for j, (h, m) in enumerate([("0초와 0.5초", "(5 − 1) / 2 = 2"), ("0.25초와 0.75초", "(6 − 2) / 2 = 2")]):
            text(b, 231 + 84 * j, h, 16, SUB)
            text(b, 265 + 84 * j, m, 23, C, True)
        text(480, 434, "x(t) = D + A cos(2πt − φ)      →      D = 2,   A와 φ는 아직 모른다", 20, G, True, "center")
    if i == 5:

        def f(t):
            return cos(4 * pi * t)

        plot(a, "실험 신호   ·   2 Hz", f)
        plot(b, "기준 후보   ·   1 Hz와 2 Hz", f, extra=c, col=S)
        pair("x(t) = cos(4πt)", "점선 1 Hz     /     실선 2 Hz")
    if i == 6:
        plot(a, "두 성분을 더한 기록 x = u + v", lambda t: 2 * cos(4 * pi * t) + sin(10 * pi * t), ys=(-3, 0, 3))
        plot(b, "한 번에 비교할 기준 C", lambda t: cos(4 * pi * t), col=S)
        pair("각 순간에 두 높이를 더한다", "x C = (u + v) C = u C + v C")
    if i == 7:
        plot(a, "한 주기 T = 1초", c, end=2, ticks=[0, 0.5, 1, 1.5, 2])
        plot(b, "한 주기 T = 2초", lambda t: cos(pi * t), end=2, ticks=[0, 0.5, 1, 1.5, 2], col=S)
        pair("한 주기에 한 바퀴     1/1 = 1 Hz", "한 주기에 한 바퀴     1/2 = 0.5 Hz")
    if i == 8:
        plot(a, "1 Hz 성분만 사용", lambda t: 4 * sin(2 * pi * t) / pi, ys=(-1.5, 0, 1.5))
        plot(
            b,
            "1, 3, 5 Hz 성분을 사용",
            lambda t: sum(4 * sin(2 * pi * k * t) / (pi * k) for k in (1, 3, 5)),
            ys=(-1.5, 0, 1.5),
            col=S,
        )
        for x in [a + 25, b + 25]:
            line(x, 241.17, x + 188.5, 241.17, SUB, 1.4, True)
            line(x + 188.5, 241.17, x + 188.5, 329.83, SUB, 1.4, True)
            line(x + 188.5, 329.83, x + 377, 329.83, SUB, 1.4, True)
        pair("점선은 목표 사각파", "세 성분을 더하면 모서리가 가팔라진다")
    if i == 9:
        text(a, 181, "처음에 찾은 두 계수", 18, INK, True)
        for j, (s, cl) in enumerate(
            [("코사인 방향     a = 3", C), ("사인 방향        b = 4", S), ("진폭   √(3² + 4²) = 5", INK)]
        ):
            text(a, 241 + 64 * j, s, 22, cl, True)
        line(550, 387, 866, 387)
        line(556, 403, 556, 161)
        line(556, 387, 712, 387, C, 4)
        line(712, 387, 712, 179, S, 4)
        line(556, 387, 712, 179, G, 3)
        dot(712, 179, G)
        for x, v, s, col in [(627, 413, "3", C), (725, 288, "4", S), (604, 279, "5", G), (735, 183, "(3, 4)", INK)]:
            text(x, v, s, 19, col, True)
    if i == 10:
        for x, T, col in [(a, 2, C), (b, 4, S)]:
            plot(
                x,
                f"복사 간격 T = {T}초",
                None,
                ys=(0, 1),
                end=10,
                ticks=[0, 2, 4, 6, 8, 10],
                col=col,
                rectangles=[
                    (center - 0.5, center + 0.5) for center in range(5 - 2 * T, 6 + 2 * T, T) if 0 < center < 10
                ],
            )
        pair("Δf = 1/2 = 0.5 Hz", "Δf = 1/4 = 0.25 Hz")
    if i == 11:
        table(
            ["복사 간격 T", "주파수 번호 k", "칸의 폭 Δf", "한 칸의 계수", "계수 / Δf"],
            [
                ("2초", "1", "1/2 Hz", "1/π", "2/π"),
                ("4초", "2", "1/4 Hz", "1/(2π)", "2/π"),
                ("8초", "4", "1/8 Hz", "1/(4π)", "2/π"),
            ],
            [49, 210, 397, 560, 758, 915],
        )
        text(480, 448, "f = k/T = 0.5 Hz     ·     X(0.5) = 2/π ≈ 0.637", 20, G, True, "center")
    if i == 12:
        plot(a, "세로로 +2   ·   DC Offset", lambda t: 2 + c(t), ys=(-1, 0, 1, 2, 3), base=2, extra=c)
        plot(b, "오른쪽으로 0.25초   ·   Time Shift", lambda t: c(t - 0.25), ys=(-1, 0, 1, 2, 3), extra=c, col=S)
        pair("2 + cos(2πt)", "cos(2π(t − 0.25))")
    if i == 13:
        plot(a, "연속 시간   ·   모든 시각에서의 높이", y, ys=(-4, 0, 4, 8), marks=raw)
        plot(b, "이산 시간   ·   네 시각의 높이만 저장", None, ys=(-4, 0, 4, 8), marks=raw, stems=True)
        pair("x(t) = 2 + 3 cos(2πt) + 4 sin(2πt)", "x[n] = x(n/4)     →     5, 6, −1, −2")
    if i == 14:
        for x, f, col, title in [
            (a, y, C, "1 Hz 후보"),
            (b, lambda t: 2 + 3 * cos(6 * pi * t) - 4 * sin(6 * pi * t), G, "3 Hz 후보"),
        ]:
            plot(x, title, f, ys=(-4, 0, 4, 8), marks=raw, col=col)
            xx = x + 25 + 377 / 8
            line(xx, 213, xx, 352, SUB, 1, True)
            dot(xx, 352 - 133 * (f(0.125) + 4) / 12, INK, 4.5)
        pair("0.125초에 약 6.95", "0.125초에 약 −2.95")
    if i == 15:
        plot(a, "1초 기록   ·   2.5바퀴", lambda t: sin(5 * pi * t))
        plot(b, "2초 기록   ·   5바퀴", lambda t: sin(5 * pi * t), end=2, ticks=[0, 0.5, 1, 1.5, 2], col=S)
        pair("Δf = 1 Hz     →     2와 3 사이", "Δf = 0.5 Hz     →     k = 5")
    if i == 16:

        def pulse(x, mid, w, col):
            l = x + 25 + 377 * (mid - w / 2)
            r = x + 25 + 377 * (mid + w / 2)
            line(l, 221, r, 221, col, 2.5)
            line(l, 221, l, 351, col, 2.5)
            line(r, 221, r, 351, col, 2.5)

        for x, title in [(a, "중심 고정   ·   폭만 절반으로"), (b, "폭 고정   ·   중심만 0.25초 뒤로")]:
            plot(x, title, None, ys=(0, 1))
            for t in [0.125, 0.625]:
                line(x + 25 + 377 * t, 219, x + 25 + 377 * t, 352, SUB, 1.6, True)
            line(x + 25 + 377 * 0.125, 219, x + 25 + 377 * 0.625, 219, SUB, 1.6, True)
        pulse(a, 0.375, 0.25, C)
        pulse(b, 0.625, 0.5, S)
        pair("폭   0.5초 → 0.25초", "중심   0.375초 → 0.625초")


def build(fonts):
    global cv
    register_fonts(fonts)
    data = []
    out = BytesIO()
    cv = Canvas(out, pagesize=(960, 540), invariant=True)
    for i, row in enumerate(Path(__file__).with_name("steps.txt").read_text().splitlines(), 1):
        scene, tag, title, desc, why, prompt, hint, notes = row.split("|")
        # Keep previously published browser notes tied to the same example.
        note_id = {7: "combine", 8: "amplitude"}.get(i, i if i < 7 else i - 2)
        data.append(
            dict(
                scene=int(scene),
                note_id=note_id,
                tag=tag,
                title=title,
                desc=desc,
                why=why,
                prompt=prompt,
                hint=hint,
                notes=notes,
            )
        )
        text(49, 34, f"가정 {i:02}     {tag}", 14, SUB, True)
        text(911, 34, f"영상 장면 {int(scene):02} 전", 14, SUB, anchor="right")
        text(48, 84, title, 31, INK, True)
        text(49, 125, desc, 18, SUB)
        diagram(i)
        line(49, 466, 911, 466)
        text(480, 504, why, 18, INK, True, "center")
        cv.showPage()
    cv.save()
    original = pymupdf.open()
    with ZipFile(ASSET / "slides.zip") as src:
        for j in range(1, 35):
            pg = original.new_page(width=960, height=540)
            pg.insert_image(pg.rect, stream=src.read(f"{j:02}.png"))
    additions = pymupdf.open(stream=out.getvalue(), filetype="pdf")
    deck = pymupdf.open()
    toc = []
    chapters = json.loads((ASSET / "chapters.json").read_text())
    with ZipFile(ASSET / "assumptions.zip", "w", ZIP_DEFLATED) as z:
        for j, ch in enumerate(chapters):
            for k, item in enumerate(data):
                if item["scene"] != j + 1:
                    continue
                deck.insert_pdf(additions, from_page=k, to_page=k)
                toc.append([1, f"가정 {k + 1:02}   {item['title']}", len(deck)])
                png = additions[k].get_pixmap(matrix=pymupdf.Matrix(1.75, 1.75)).tobytes()
                z.writestr(f"{k + 1:02}.png", png)
            deck.insert_pdf(original, from_page=j, to_page=j)
            toc.append([1, f"{j + 1:02}   {ch['title']}", len(deck)])
    deck.set_toc(toc)
    deck.set_metadata({"title": f"푸리에 변환을 처음부터 발견하기 · 가정을 하나씩 풀어 보는 {len(deck)}장"})
    deck.save(ASSET / "Fourier_Slides_KO.pdf", garbage=4, deflate=True)
    (ASSET / "assumptions.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    build(Path(sys.argv[1]))

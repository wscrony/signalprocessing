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

from tools.discovery import guided
from tools.discovery.area import draw as draw_area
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


def diagram(note_id):
    i = {1: 1, 2: 2, 3: 3, 4: "phase", 5: 4, 6: "projection"}.get(note_id, note_id)
    if isinstance(note_id, int) and note_id >= 7:
        i = note_id - 2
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
            ["쪽", "어디서 막힐까?", "무엇을 해 볼까?", "무엇을 얻을까?"],
            [
                ("04–15", "꼭대기를 놓쳤다", "같은 1 Hz의 두 기준과 비교", "진폭과 위상"),
                ("16–32", "네 점에 다른 진동이 숨는다", "더 자주 재고 합에 시간 폭 곱하기", "한 주기의 적분"),
                ("33–47", "여러 주파수가 섞였다", "주파수별로 나누고 다시 더하기", "Fourier Series"),
                ("48–52", "계수가 두 개씩 생긴다", "두 값을 복소수 하나로 기록", "크기와 각도"),
                ("53–66", "한 번만 나타나 주기가 없다", "복사 간격을 늘려 연속으로 비교", "Fourier Transform"),
                ("67–76", "컴퓨터에는 유한한 점만 있다", "주파수 후보별로 곱해서 더하기", "DFT와 그 한계"),
            ],
            [49, 142, 419, 718, 925],
        )
    if i == "shared":
        table(
            ["두 파동의 조건", "같은 항을 묶는 과정"],
            [
                ("같은 속도, 다른 출발점", "B cos(θ − α) + D cos(θ − β)"),
                ("각각 덧셈정리로 펼치기", "a = B cos α + D cos β       b = B sin α + D sin β"),
                ("두 계수 a, b는 상수", "a cos θ + b sin θ        A = √(a² + b²)"),
                ("A > 0이면 각도 φ를 정한다", "cos φ = a/A       sin φ = b/A"),
                ("하나의 파동으로 복원", "A cos(θ − φ)       A = 0이면 합은 항상 0"),
            ],
            [49, 365, 925],
        )

    def mixed(t):
        return 3 * c(t) + 4 * sin(4 * pi * t)

    if i == "inputs":
        for x, k in [(a, 1), (b, 2)]:
            plot(
                x,
                f"실선 1 Hz   +   점선 {k} Hz",
                lambda t: 3 * c(t),
                extra=lambda t, k=k: 4 * sin(2 * pi * k * t),
                ys=(-4, 0, 4),
                marks=[(0.25, 4 if k == 1 else 0)],
            )
        pair("점선   4 sin(2πt)      ·      0.25초에 4", "점선   4 sin(4πt)      ·      0.25초에 0")
    if i == "outputs":
        plot(a, "같은 주파수    1 Hz + 1 Hz", lambda t: y(t) - 2, ys=(-7, 0, 4, 7), marks=[(0, 3), (0.25, 4)])
        plot(b, "다른 주파수    1 Hz + 2 Hz", mixed, ys=(-7, 0, 4, 7), marks=[(0, 3), (0.25, 0)], col=G)
        pair("3 cos(2πt) + 4 sin(2πt)", "3 cos(2πt) + 4 sin(4πt)")
    if i == "proof":
        text(a, 179, "1초에 짝수 번 돌면 반 초 뒤에 같은 높이여야 한다", 18, INK, True)
        text(a, 219, "y(0) = 3          y(0.5) = −3        →        두 높이가 다르다", 20, C, True)
        line(49, 247, 910, 247)
        text(a, 284, "1초에 홀수 번 돌면 반 초 뒤에 부호가 바뀌어야 한다", 18, INK, True)
        text(a, 328, "y(0.125) = 3 cos(π/4) + 4 sin(π/2) = 3√2 / 2 + 4", 20, S, True)
        text(a, 373, "y(0.625) = 3 cos(5π/4) + 4 sin(5π/2) = −3√2 / 2 + 4", 20, S, True)
        text(a, 432, "y(0.125) + y(0.625) = 8", 23, G, True)
    if i == "miss":
        for x, n in [(a, 4), (b, 8)]:
            plot(
                x,
                f"{n}번 측정   ·   {1 / n}초 간격",
                mixed,
                ys=(-7, 0, 7),
                extra=lambda t: 3 * c(t),
                marks=[(j / n, mixed(j / n)) for j in range(n)],
            )
        pair("점선   3 cos(2πt)", "실선   3 cos(2πt) + 4 sin(4πt)")
    if i == "scale":
        table(
            ["측정 횟수 N", "곱의 합 ΣyC", "기준의 제곱합 ΣC²", "1 Hz 계수  ΣyC / ΣC²"],
            [("4", "6", "2", "6 / 2 = 3"), ("8", "12", "4", "12 / 4 = 3"), ("32", "48", "16", "48 / 16 = 3")],
            [49, 232, 430, 666, 925],
        )
        text(
            480, 445, "다음 장면에서는 측정할수록 커지는 분모 2, 4, 16을 같은 눈금으로 비교한다.", 17, G, True, "center"
        )
    if i == "area":
        table(
            ["계수의 두 부분", "4점에서 합 × 폭", "32점에서 합 × 폭", "한 주기 적분 (0~1초)"],
            [
                ("분자   yC", "6 × 1/4", "48 × 1/32", "∫ y(t) C(t) dt = 1.5"),
                ("분모   C²", "2 × 1/4", "16 × 1/32", "∫ C²(t) dt = 0.5"),
                ("1 Hz 계수", "1.5 / 0.5 = 3", "1.5 / 0.5 = 3", "1.5 / 0.5 = 3"),
            ],
            [49, 247, 452, 668, 925],
        )
        text(
            480,
            445,
            "이 예에서는 네 점으로도 비가 정확하다. 다른 파형에서는 측정 간격을 줄여 넓이를 근사한다.",
            17,
            G,
            True,
            "center",
        )
    if i == "recover":
        table(
            ["측정 횟수", "한 주기에서 읽은 S", "ΣyS", "ΣS²", "2 Hz 계수"],
            [
                ("4", "0, 0, 0, 0", "0", "0", "0 / 0   결정 불가"),
                ("8", "0, 1, 0, −1, 0, 1, 0, −1", "16", "4", "16 / 4 = 4"),
            ],
            [49, 189, 536, 636, 727, 925],
        )
        text(
            480,
            445,
            "0.125초 간격이면 S가 ±1인 순간이 네 번 생긴다. 4 × 1²이 네 번 남아 합은 16이다.",
            17,
            G,
            True,
            "center",
        )
    if i == "synthesis":
        table(
            ["네 점에서 출발한 방법", "한 주기 전체에 적용한 식"],
            [
                ("기준을 제곱해 더한 값", "∫ C² dt = ∫ S² dt = T/2"),
                ("곱의 넓이를 T/2로 나누기", "aₖ = (2/T) ∫ x(t) C dt       bₖ = (2/T) ∫ x(t) S dt"),
                ("0 Hz는 평균을 따로 계산", "m = (1/T) ∫ x(t) dt"),
            ],
            [49, 368, 925],
        )
        text(480, 445, "x(t) = m + Σ [aₖ cos(2πkt/T) + bₖ sin(2πkt/T)]       (k = 1, 2, 3, …)", 20, G, True, "center")
    if i == "series":
        table(
            ["주파수", "Cosine 계수", "Sine 계수", "복원에 쓰는 항"],
            [("2 Hz", "2", "0", "2 cos(4πt)"), ("5 Hz", "0", "1", "sin(10πt)"), ("1, 3, 4, 6 Hz", "0", "0", "0")],
            [49, 269, 458, 661, 925],
        )
        text(480, 445, "x(t) = 2 cos(4πt) + sin(10πt)", 22, G, True, "center")
    if i == "density":
        for x, T in [(a, 4), (b, 16)]:
            text(x, 177, f"T = {T}초      ·      Δf = 1/{T} Hz", 18, INK, True)

            def X(f, x=x):
                return x + 26 + (f + 2) * 94

            def Y(v):
                return 326 - 112 * v

            def sinc(f):
                return sin(pi * f) / (pi * f) if f else 1

            for v in (0, 1):
                line(X(-2), Y(v), X(2), Y(v))
                text(x + 9, Y(v) + 4, str(v), 13, SUB)
            for n in range(-2, 3):
                text(X(n), 378, str(n).replace("-", "−"), 14, SUB, anchor="center")
            text(X(2), 399, "주파수 (Hz)", 13, SUB, anchor="right")
            for j in range(-2 * T, 2 * T + 1):
                f = j / T
                v = sinc(f)
                col = S if f == 0.5 else C
                line(X(f), Y(0), X(f), Y(v), col, 1.4)
                dot(X(f), Y(v), col, 4.6 if f == 0.5 else 2.3)
            for j in range(-100, 100, 2):
                line(X(j / 50), Y(sinc(j / 50)), X((j + 1) / 50), Y(sinc((j + 1) / 50)), SUB, 1.35)
            text(X(0.5) + 12, 242, "0.5 Hz", 15, S, True)
        text(480, 435, "파란 점은 각 주파수의 계수 / Δf이고 점선은 펄스 하나의 X(f)다.", 18, G, True, "center")
    if i == "recap":
        table(
            ["풀어 가는 조건", "예제", "주파수 표현"],
            [
                ("한 주파수만 허용", "1 Hz + 1 Hz", "한 개의 Cosine"),
                ("다른 주파수도 허용", "1 Hz + 2 Hz, 주기 1초", "정수 Hz별로 계수를 구한다"),
                ("반복 간격도 자유롭게", "주기 T초인 파형", "Fourier Series    f = k/T"),
                ("반복 조건까지 제거", "한 번만 켜지는 펄스", "Fourier Transform    X(f)"),
            ],
            [49, 314, 590, 925],
        )
        text(
            480,
            444,
            "앞에서는 시간 간격 Δt를 줄였다. 여기서는 주파수 간격 Δf를 줄여 합을 적분으로 바꾼다.",
            17,
            G,
            True,
            "center",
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
        plot(a, "새 센서 x   ·   성분 개수는 모른다", lambda t: 2 * cos(4 * pi * t) + sin(10 * pi * t), ys=(-3, 0, 3))
        plot(b, "시험 중인 후보 C₂(t) = cos(4πt)", lambda t: cos(4 * pi * t), col=S)
        pair("x를 한 항 u와 나머지 v로 나누어 생각한다", "x C₂ = (u + v) C₂ = u C₂ + v C₂")
    if i == 7:
        plot(a, "한 주기 T = 1초    ·    0~1초에 한 바퀴", c, end=2, ticks=[0, 0.5, 1, 1.5, 2])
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
            (a, y, C, "1 Hz    2 + 3 cos(2πt) + 4 sin(2πt)"),
            (b, lambda t: 2 + 3 * cos(6 * pi * t) - 4 * sin(6 * pi * t), G, "3 Hz    2 + 3 cos(6πt) − 4 sin(6πt)"),
        ]:
            plot(x, title, f, ys=(-4, 0, 4, 8), marks=raw, col=col)
            xx = x + 25 + 377 / 8
            line(xx, 213, xx, 352, SUB, 1, True)
            dot(xx, 352 - 133 * (f(0.125) + 4) / 12, INK, 4.5)
        pair("2 + (3 + 4)√2/2 ≈ 6.95", "2 − (3 + 4)√2/2 ≈ −2.95")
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
        key, scene, tag, title, desc, why, prompt, hint, notes = row.split("|")
        # Keep browser notes attached to their original example after reordering.
        note_id = int(key) if key.isdigit() else key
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
        if key.startswith("area") and key[4:].isdigit():
            assert int(key[4:]) == int(scene) + i - 1
            draw_area(cv, data[-1], int(key[4:]))
            cv.showPage()
            continue
        text(49, 34, guided.context(int(scene) + i - 1, tag), 14, SUB, True)
        text(911, 34, f"{int(scene) + i - 1:02} / 76", 14, SUB, anchor="right")
        text(48, 84, title, 31, INK, True)
        text(49, 125, desc, 18, SUB)
        pg = int(scene) + i - 1
        if pg in (35, 53):
            guided.main_example(sys.modules[__name__], pg)
        else:
            diagram(note_id)
        line(49, 466, 911, 466)
        text(480, 504, why, 18, INK, True, "center")
        cv.showPage()
    cv.save()
    assert len({s["note_id"] for s in data}) == len(data)
    assert [s["scene"] for s in data] == sorted(s["scene"] for s in data)
    # Retain the original mathematical diagrams. Update page references and
    # frame the two transitions explicitly in the printed and recorded views.
    original = pymupdf.open()
    layer = BytesIO()
    cv = Canvas(layer, pagesize=(960, 540), invariant=True)

    def white(x, y, w, h):
        cv.setFillColor(HexColor("#ffffff"))
        cv.rect(x, 540 - y - h, w, h, fill=1, stroke=0)

    chapters = json.loads((ASSET / "chapters.json").read_text())
    for scene_id in range(1, 35):
        page_no = scene_id + sum(item["scene"] <= scene_id for item in data)
        if scene_id == 7:
            draw_area(cv, chapters[6], page_no)
        elif scene_id > 1:
            white(800, 10, 140, 39)
            text(911, 34, f"{page_no:02} / 76", 14, SUB, anchor="right")
        if page_no >= 31:
            ch = chapters[scene_id - 1]
            white(0, 0, 960, 141)
            if page_no in (39, 40):
                white(0, 141, 960, 399)
                guided.main_example(sys.modules[__name__], page_no)
            if page_no == 56:
                white(455, 203, 477, 210)
                for k, row in enumerate(
                    [
                        ("T (s)", "k", "Δf", "cₖ", "cₖ / Δf"),
                        ("2", "1", "1/2", "1/π", "2/π"),
                        ("4", "2", "1/4", "1/(2π)", "2/π"),
                        ("8", "4", "1/8", "1/(4π)", "2/π"),
                    ]
                ):
                    for x, num in zip([495, 570, 642, 748, 862], row):
                        text(x, 225 + k * 50, num, 17, INK if k else C, not k, "center")
                    line(455, 239 + k * 50, 911, 239 + k * 50)
                white(457, 405, 485, 48)
                text(468, 434, "예를 들어   (1/π) ÷ (1/2) = 2/π ≈ 0.637", 17, G, True)
            if page_no == 68:
                white(654, 247, 252, 41)
                text(895, 274, "0 Hz (표본의 합)", 16, INK, False, "right")
            if page_no == 76:
                white(0, 445, 960, 95)
                text(480, 448, "X(f) = 0.25 sinc(0.25f) exp(−i2πf × 0.25)", 19, G, True, "center")
            if page_no == 73:
                white(20, 404, 920, 53)
                pair("2 Hz에서 0.702, 3 Hz에서 0.584", "2.5 Hz에서 진폭 1")
            white(0, 474 if page_no == 49 else 465, 960, 75 if page_no != 49 else 66)
            text(49, 34, guided.context(page_no, ch.get("tag") or "FOURIER"), 14, SUB, True)
            text(911, 34, f"{page_no:02} / 76", 14, SUB, anchor="right")
            text(48, 83, ch["title"], 30, INK, True)
            text(49, 124, ch["desc"], 18, SUB)
            line(49, 477 if page_no == 49 else 469, 911, 477 if page_no == 49 else 469)
            text(480, 508, ch["why"], 18, INK, True, "center")
        if scene_id == 2:
            white(820, 115, 110, 355)
            for j, ref in enumerate(["04–32", "33–47", "48–52", "53–66", "67–76"]):
                text(908, 155 + 70 * j, ref, 16, SUB, anchor="right")
        if scene_id == 3:
            white(33, 49, 903, 92)
            white(28, 461, 906, 70)
            text(48, 84, "반대로, 네 점만 보고 진폭을 찾을 수 있을까?", 30, INK, True)
            text(
                49,
                124,
                "앞에서는 진폭과 출발점을 정해 그렸다. 이제 1 Hz 한 성분만 가정하고, 중심선과 진폭, 위상을 모른다고 하자.",
                18,
                SUB,
            )
            text(
                480,
                501,
                "4는 두 끝을 모두 쟀을 때의 추측이다. 다음에는 반 주기 차이인 두 점으로 중심선부터 찾자.",
                18,
                INK,
                True,
                "center",
            )
        cv.showPage()
    cv.save()
    stamps = pymupdf.open(stream=layer.getvalue(), filetype="pdf")
    with ZipFile(ASSET / "slides.zip") as src:
        for j in range(1, 35):
            pg = original.new_page(width=960, height=540)
            if j != 7:
                pg.insert_image(pg.rect, stream=src.read(f"{j:02}.png"))
            if j > 1:
                pg.show_pdf_page(pg.rect, stamps, j - 1)
    with ZipFile(ASSET / "synced.zip", "w", ZIP_DEFLATED) as z:
        for j, pg in enumerate(original, 1):
            z.writestr(f"{j:02}.png", pg.get_pixmap(matrix=pymupdf.Matrix(4 / 3, 4 / 3)).tobytes())
    additions = pymupdf.open(stream=out.getvalue(), filetype="pdf")
    deck = pymupdf.open()
    toc = []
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
    deck.set_toc([[1, f"{page:02}   {title.split('   ', 1)[1]}", page] for _, title, page in toc])
    deck.set_metadata({"title": f"푸리에 변환을 처음부터 발견하기 · 가정을 하나씩 풀어 보는 {len(deck)}장"})
    guided.render(sys.modules[__name__], ASSET, deck)
    deck.save(ASSET / "Fourier_Slides_KO.pdf", garbage=4, deflate=True)
    (ASSET / "assumptions.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    build(Path(sys.argv[1]))

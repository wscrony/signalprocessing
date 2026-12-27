"""Draw stills and timed frames from one mathematical model."""

import math

from reportlab.lib.colors import HexColor

from tools.notes.layout import runs, width

INK, BLUE, GREEN, ORANGE, GRAY, RULE = "#102945", "#184ddd", "#007562", "#c34608", "#45627c", "#d4dfed"
LIGHT, WARM = "#dce9ff", "#ffead5"


def value(t):
    return math.cos(2 * math.pi * t)


def data(n):
    return [(j / n, value(j / n), value(j / n) ** 2) for j in range(n)]


def fmt(v):
    return (
        f"{v:.6f}".rstrip("0").rstrip(".").replace("-0", "0")
        if abs(v) < 1e-10
        else f"{v:.6f}".rstrip("0").rstrip(".").replace("-", "−")
    )


def pair32(j):
    return j + (8 if j >= 8 else 0), j + (16 if j >= 8 else 8)


def draw(c, meta, p, phase=6):
    cue = min(5, int(phase))
    part = min(1, (phase - cue) * 1.55) if phase < 6 else 1

    def tx(x, y, s, sz=18, col=INK, b=False, anchor="left", lim=864):
        while width(s, sz, b) > lim:
            sz -= 0.25
        assert sz >= 12, (s, sz)
        x -= width(s, sz, b) * dict(left=0, right=1, center=0.5)[anchor]
        assert 6 < x and x + width(s, sz, b) < 954, (s, x)
        c.setFillColor(HexColor(col))
        for f, r in runs(s, b):
            c.setFont(f, sz)
            c.drawString(x, 540 - y, r)
            x += c.stringWidth(r, f, sz)

    def box(x, y, w, h, col):
        c.setFillColor(HexColor(col))
        c.rect(x, 540 - y - h, w, h, fill=1, stroke=0)

    def ln(x, y, X, Y, col=RULE, lw=1, dash=False):
        c.setStrokeColor(HexColor(col))
        c.setLineWidth(lw)
        c.setDash([4, 3] if dash else [])
        c.line(x, 540 - y, X, 540 - Y)
        c.setDash([])

    def dot(x, y, col, r=4):
        c.setFillColor(HexColor(col))
        c.circle(x, 540 - y, r, fill=1, stroke=0)

    def brace(x, x2, y, label):
        for u in [x, x2]:
            ln(u, y - 6, u, y + 6, ORANGE, 1.8)
        ln(x, y, x2, y, ORANGE, 1.6)
        tx(max(144, min(815, (x + x2) / 2)), y + 25, label, 16, ORANGE, True, "center")

    def grow(start, finish):
        return min(1, max(0, (phase - start) / (finish - start)))

    def chart(
        y,
        h,
        fn,
        lo=0,
        hi=1,
        n=4,
        shown=None,
        bars=False,
        marks=True,
        axis=True,
        focus=(),
        curve=BLUE,
        move=None,
        fill=False,
        labels=False,
    ):
        left, right = 87, 887
        dx = 800 / n

        def X(t):
            return left + 800 * t

        def Y(z):
            return y + h * (hi - z) / (hi - lo)

        if shown is None:
            shown = n
        if fill:
            for j in range(400):
                v = fn(j / 400)
                box(X(j / 400), Y(max(v, 0.5)), 2, abs(Y(v) - Y(0.5)), LIGHT if v > 0.5 else WARM)
        if bars:
            for j in range(n):
                g = min(1, max(0, shown - j))
                if g <= 0:
                    break
                z = fn(j / n)
                box(
                    left + j * dx,
                    Y(z),
                    dx * g,
                    Y(0) - Y(z),
                    WARM if j in focus else ("#d7e6ff" if j % 2 == 0 else "#e6efff"),
                )
        for j in range(n + 1):
            ln(left + dx * j, y, left + dx * j, y + h, RULE, 0.6, True)
        for z in [lo, 0, hi] if lo < 0 else [0, 0.5, 1]:
            ln(left, Y(z), right, Y(z), "#91a9bf" if z == 0 else RULE, 1.2 if z == 0 else 0.7)
            tx(73, Y(z) + 5, fmt(z), 14, GRAY, False, "right")
        if axis:
            for j in range(5):
                tx(X(j / 4), y + h + 23, fmt(j / 4) + ("초" if j == 4 else ""), 15, GRAY, False, "center")
        if bars:
            for j in range(n):
                g = min(1, max(0, shown - j))
                if g <= 0:
                    break
                u = left + j * dx
                z = fn(j / n)
                ln(u, Y(z), u + g * dx, Y(z), ORANGE if j in focus or z < 1e-9 else GREEN, 3)
                if labels and g > 0.95:
                    tx(
                        u + dx * (0.76 if n == 8 and z != 0.5 and (z > 0.8 or z < 0.1) else 0.5),
                        Y(z) + (28 if z > 0.8 else -11),
                        fmt(z),
                        17,
                        INK,
                        True,
                        "center",
                    )
        path = c.beginPath()
        for j in range(401):
            (path.moveTo if j == 0 else path.lineTo)(X(j / 400), 540 - Y(fn(j / 400)))
        c.setStrokeColor(HexColor(curve))
        c.setLineWidth(2.6)
        c.drawPath(path)
        if marks:
            for j in range(min(n, math.ceil(shown))):
                if n <= 8:
                    ln(X(j / n), Y(0), X(j / n), Y(fn(j / n)), ORANGE if j in focus else GRAY, 1.2, True)
                dot(X(j / n), Y(fn(j / n)), ORANGE if j in focus else INK, 6 if j in focus else (4 if n <= 8 else 2.7))
        if move is not None:
            ln(X(move), y - 3, X(move), y + h + 3, ORANGE, 1.6, True)
            dot(X(move), Y(fn(move)), ORANGE, 6)
        return X, Y

    def eq(j, s, color=INK):
        y = 174 + 57 * j
        if cue == j and phase < 6:
            box(48, y - 26, 862, 42, LIGHT)
        if phase >= j:
            tx(63, y, f"{j + 1:02}", 15, GRAY, True)
            tx(118, y, s, 21, color, True, lim=774)

    def cap(s):
        ln(49, 465, 911, 465)
        tx(480, 503, s, 18, INK, True, "center")

    def sq(t):
        return value(t) ** 2

    tx(48, 34, "SAMPLING    /    " + meta["tag"], 14, GRAY, True)
    tx(911, 34, f"{p:02} / 76", 14, GRAY, False, "right")
    tx(48, 81, meta["title"], 30, INK, True)
    tx(49, 121, meta["desc"], 18, GRAY)
    if p == 21:

        def fraction(x, y, top, bottom, w):
            tx(x, y - 11, top, 21, BLUE, True, "center")
            ln(x - w / 2, y, x + w / 2, y, INK, 1.5)
            tx(x, y + 27, bottom, 21, GREEN, True, "center")

        tx(48, 171, "측정한 값의 비", 17, GRAY, True)
        tx(50, 238, "a", 28, INK, True)
        tx(69, 244, "N", 14, INK, True)
        tx(91, 238, "=", 21, INK, True)
        fraction(200, 230, "Σ yₙ Cₙ", "Σ Cₙ²", 137)
        if phase >= 1:
            tx(312, 171, "같은 폭을 위아래에 곱한다", 17, GRAY, True)
            tx(303, 238, "=", 21, INK, True)
            if phase >= 2:
                fraction(456, 230, "Σ yₙ Cₙ Δt", "Σ Cₙ² Δt", 200)
            else:
                fraction(456, 230, "(Σ yₙ Cₙ) × Δt", "(Σ Cₙ²) × Δt", 200)
        if phase >= 3:
            tx(48, 335, "분자", 17, BLUE, True)
            tx(123, 335, "신호 × 기준 × 밑변    →    부호를 포함한 넓이의 합", 19, BLUE, True)
            tx(48, 380, "분모", 17, GREEN, True)
            tx(123, 380, "기준 × 기준 × 밑변    →    제곱 곡선 아래의 넓이 합", 19, GREEN, True)
        if phase >= 4:
            tx(681, 171, "0부터 T까지 적분한다", 17, GRAY, True)
            tx(613, 206, "N → ∞", 15, ORANGE, True, "center")
            tx(613, 239, "→", 30, ORANGE, True, "center")
            tx(613, 267, "Δt → 0", 15, ORANGE, True, "center")
            fraction(787, 230, "∫ y(t) C(t) dt", "∫ C²(t) dt", 222)
            tx(48, 431, "T는 고정한다. 두 곡선이 연속이고 분모의 적분이 양수이면 적분의 비를 얻는다.", 17, GRAY)
        if phase < 5:
            return
    p -= 1
    if p == 21:
        tx(49, 160, "센서 신호   y(t) = 3 cos(2πt) + 4 sin(4πt)", 17, INK, True)
        motion = grow(3, 5.8) if 3 <= phase < 5.8 else None
        chart(173, 90, lambda t: 3 * value(t) + 4 * math.sin(4 * math.pi * t), -7, 7, axis=False, move=motion)
        tx(49, 296, "기준 파동   C(t) = cos(2πt)     ·     진폭 1, 주파수 1 Hz", 17, GREEN, True)
        chart(311, 109, value, -1, 1, curve=GREEN, move=motion)
    if p == 22:
        k = min(3, max(0, cue - 1))
        box(87 + 200 * k, 167, 200, 158, "#edf4ff")
        tx(48, 151, "한 바퀴  1초", 16, BLUE, True)
        tx(890, 151, "한 칸  1/4초", 16, ORANGE, True, "right")
        chart(167, 158, value, -1, 1, shown=min(cue, 4), focus=[k], move=(k * 0.25 if cue in range(1, 5) else None))
        for j, (t, z, _) in enumerate(data(4)):
            x = 87 + j * 200
            ln(x, 368, x + 200, 368, BLUE, 1.5)
            for xx in [x, x + 200]:
                ln(xx, 362, xx, 374, BLUE, 1.5)
            tx(x + 100, 394, f"{j + 1}번   ·   {fmt(t)}초", 16, GRAY, False, "center")
            if cue > j:
                tx(x + 100, 429, "표본값  " + fmt(z), 20, ORANGE if j == k else INK, True, "center")
    if p == 23:
        k = min(3, max(0, cue - 1))
        tx(48, 151, "Cosine    C(t)", 16, BLUE, True)
        X, Y = chart(166, 88, value, -1, 1, focus=[k], axis=False)
        tx(48, 291, "Cosine 제곱    C²(t)", 16, GREEN, True)
        U, V = chart(304, 86, sq, curve=GREEN, focus=[k], shown=min(cue, 4))
        if 1 <= cue <= 4:
            z = value(k / 4)
            dot(X(k / 4), Y(z) * (1 - part) + V(z * z) * part, ORANGE, 7)
        for j, (_, z, z2) in enumerate(data(4)):
            if cue > j:
                tx(176 + j * 200, 445, f"({fmt(z)})² = {fmt(z2)}", 18, ORANGE if j == k else INK, True, "center")
    if p == 24:
        k = max(0, min(3, cue - 1))
        tx(49, 158, "곡선    C²(t)", 16, BLUE, True)
        tx(911, 158, "직사각형    왼쪽 끝의 높이 × 0.25초", 16, GREEN, True, "right")
        chart(184, 180, sq, bars=True, shown=max(0, min(4, cue - 1 + part)), labels=True, focus=[k])
        brace(87 + k * 200, 87 + (k + 1) * 200, 413, "밑변  0.25초")
    if p == 25:
        n = 4 if phase < 0.6 else 8
        tx(49, 157, "처음 네 시각은 유지하고 그 사이를 한 번씩 더 읽는다.", 17, GRAY, True)
        chart(181, 165, sq, n=n, bars=True, focus=[1, 3, 5, 7] if n == 8 else [], labels=True)
        if n == 8:
            brace(187, 287, 393, "0.125초")
        tx(871, 421, "45°에서   (√2 / 2)² = 1/2", 19, GREEN, True, "right")
    if p == 26:
        pairs = int(16 * grow(3.6, 5.4))
        i, j = pair32(min(15, pairs))
        if cue <= 2:
            i, j = 0, 8
        tx(49, 158, "표본 번호 0~31    ·    한 칸 1/32초    ·    각도 11.25°씩 증가", 16, GRAY, True)
        chart(179, 145, sq, n=32, bars=True, shown=32 * grow(0, 1), focus=[i, j])
        brace(87 + 25 * i, 87 + 25 * j, 367, "8칸 = 90°")
        tx(480, 435, f"표본 {i}과 {j}     cos² θ + sin² θ = 1        {pairs} / 16쌍", 18, GREEN, True, "center")
    if p == 27:
        n = [4, 4, 2, 8, 32, 128][cue]
        if cue == 3:
            n = 8 if part < 0.45 else 16
        tx(49, 159, f"N = {n}     ·     밑변 1/{n}초", 17, BLUE, True)
        tx(910, 159, "사각형 넓이의 합    " + ("1초" if n == 2 else "0.5초"), 17, GREEN, True, "right")
        chart(184, 184, sq, n=n, bars=True, marks=n <= 32, move=grow(cue, cue + 0.9) if phase < 6 else None)
        tx(480, 440, "Σ C²(tₙ) Δt       →       ∫₀¹ cos²(2πt) dt      (Δt → 0)", 20, BLUE, True, "center")
    if p == 28:
        tx(49, 161, "cos(2θ) = 2 cos² θ − 1", 18, INK, True)
        tx(910, 161, "cos²(2πt) = 1/2 + (1/2) cos(4πt)", 18, BLUE, True, "right")
        chart(182, 176, sq, n=4, marks=False, fill=True, move=grow(2, 4.75) if 2 <= phase < 4.75 else None)
        ln(87, 270, 887, 270, INK, 1.7, True)
        tx(480, 437, "중심선 위의 초과분과 아래의 부족분이 상쇄된다.     1/2 × 1초 = 0.5초", 17, INK, True, "center")
    if p == 29:
        eq(0, "계수 aₖ = 신호와 기준을 곱한 넓이 / 기준을 제곱한 넓이")
        eq(1, "기준  Cₖ(t) = cos(2πkt/T)       k = 1, 2, 3, …", BLUE)
        eq(2, "분모  ∫ Cₖ²(t) dt = T/2 + 0 = T/2", GREEN)
        eq(3, "T/2로 나누기    →    2/T를 곱하기", ORANGE)
        eq(4, "aₖ = (2/T) ∫ y(t) cos(2πkt/T) dt", BLUE)
        if cue == 5:
            tx(480, 441, "T = 1초     (48/32) / (16/32) = 1.5 / 0.5 = 3", 18, INK, True, "center")
    cap(meta["why"])

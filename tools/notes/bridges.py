"""Worked introductions to the image and echo experiments in Lecture 01."""

from math import pi, sin
from urllib.parse import quote

import numpy as np

from tools.notes.layout import BLUE, GRID, INK, ORANGE, PAPER, SUB, TEAL, WHITE, Book, C, D, L, R


def _photo_rows(p):
    """Show seven pixels, with one extra neighbor on either side for the blur calculation."""
    left, right, step = L + 113, L + 262, 15
    for x, label in [(left, "원본의 세 칸"), (right, "흐려진 가운데 칸"), (L + 415, "가운데 칸의 밝기")]:
        p.text(x, 260, label, 9, SUB, True, "center")
    for row, (name, pixels) in enumerate(
        [("넓은 면", [1] * 9), ("경계", [0] * 4 + [1] * 5), ("가는 줄", [1, 0] * 4 + [1])]
    ):
        y = 270 + 28 * row
        p.text(L, y + 13, name, 9.8, INK, True)
        p.arrow(left + 62, y + 9, right - 62, y + 9, TEAL, 1.1)
        result = [(a + 2 * b + c) / 4 for a, b, c in zip(pixels, pixels[1:], pixels[2:])]
        for x, values, radius, color in [(left, pixels[1:-1], 1, BLUE), (right, result, 0, TEAL)]:
            for j, value in enumerate(values):
                gray = f"{round(value * 255):02x}"
                x0 = x + (j - 3.5) * step
                p.box(x0, y, step, 18, "#" + gray * 3, GRID, 0)
                if x == left and abs(j - 3) <= radius:
                    p.text(x0 + step / 2, y + 12, value, 9, INK if value else WHITE, True, "center")
            dx = (radius + 0.5) * step
            p.line(x - dx, y + 20, x + dx, y + 20, color, 2)
        a, b, c = pixels[3:6]
        p.math(
            L + 415,
            y + 9,
            rf"\frac{{1}}{{4}}\times {a}+\frac{{1}}{{2}}\times {b}+\frac{{1}}{{4}}\times {c}={result[3]:g}",
            14,
        )


def _wave_sum(p):
    def broad(t):
        return 10 * sin(2 * pi * t)

    def fine(t):
        return 5 * sin(14 * pi * t)

    for j, (label, wave, color) in enumerate(
        [
            ("완만한 물결", broad, BLUE),
            ("촘촘한 물결", fine, TEAL),
            ("두 물결이 겹친 밝기 변화", lambda t: broad(t) + fine(t), INK),
        ]
    ):
        x = C + (j - 1) * 178
        p.line(x - 65, 468, x + 65, 468)
        p.path([(x - 65 + i / 2, 468 - wave(i / 260)) for i in range(261)], color, 1.3)
        p.text(x, 498, label, 9, color, True, "center")
        if j < 2:
            p.text(x + 89, 473, ["+", "="][j], 15, SUB, True, "center")


def before_restoration(p: Book):
    p.page(
        "Blur & Noise",
        "원본을 먼저 쪼개야 할까요? 복원에 쓰는 것은 찍힌 사진과 밝기가 섞인 규칙입니다.",
        "06A   /   IMAGE RESTORATION",
        p.site + "?lec01=" + quote("② Distortion 보정"),
        watch=(5,),
    )
    p.body(
        140,
        "사진의 각 칸(Pixel)에서 읽은 밝기 값이 이 실험의 신호(Signal)입니다. 신호의 모양이 일정한 규칙에",
        "따라 바뀌는 현상이 왜곡(Distortion)입니다. 예를 들어 옆 칸끼리 밝기가 섞이면 사진이 흐려집니다(Blur).",
        "센서가 더하는 불필요한 밝기 변화는 Noise입니다. 규칙적인 줄무늬도 Noise일 수 있습니다.",
    )
    p.sub(204, "01    이웃한 세 칸을 섞어 봅시다", "검정  0      /      흰색  1")
    p.body(
        225,
        "점 하나의 빛이 퍼지는 모양을 점 퍼짐 함수(PSF)라고 합니다. 여기서는 왼쪽, 가운데, 오른쪽에 ¼, ½, ¼씩",
        "퍼집니다. 한 칸씩 옮겨 가며 이 비율로 주변 밝기를 곱해 더하는 계산이 합성곱(Convolution)입니다.",
        dy=16,
    )
    _photo_rows(p)
    p.body(
        367, "가는 줄은 칸마다 흑백이 바뀝니다. 섞으면 검은 칸도 0.5가 되어 밝기 차이인 대비(Contrast)가 사라집니다."
    )
    p.sub(394, "02    왜 무늬별로 살펴볼까요?")
    p.body(
        415,
        "단위 길이 안에서 물결이 반복되는 횟수가 공간 주파수(Spatial Frequency)입니다. 찍힌 사진 한 줄을",
        "여러 물결의 합으로 쓰면 흐림의 효과를 쉽게 계산할 수 있습니다. 물결마다 대비에 일정한 수를 곱합니다.",
        dy=17,
    )
    _wave_sum(p)
    p.body(520, "글자의 가는 획과 잡음이 같은 주파수에 섞일 수 있어서, 이렇게 나눠 봐도 잡음만 골라낼 수는 없습니다.")
    p.sub(547, "03    절반으로 줄어든 무늬를 되살려 봅시다", "F 위의 기호는 추정값(Estimate)을 뜻합니다.")
    p.body(
        569,
        "원래 대비 F가 0.6인 무늬가 절반만 남는다고 합시다. 남은 비율 H는 0.5입니다. 여기에 잡음 W가 더해져",
        "사진에 찍힌 값은 G = H × F + W입니다. 잡음이 없다면 0.5를 곱한 결과를 다시 0.5로 나누면 됩니다.",
        dy=17,
    )
    p.box(L, 597, D, 54)
    for j, (noise, observed, estimate) in enumerate([("0", "0.30", "0.60"), ("0.02", "0.32", "0.64")]):
        y = 614 + 22 * j
        color = TEAL if j == 0 else ORANGE
        p.math(L + 53, y, f"W={noise}", 14, color)
        p.math(L + 213, y, rf"G=0.5\times0.6+{noise}={observed}", 14)
        p.arrow(L + 322, y, L + 344, y, color)
        p.math(L + 428, y, rf"\hat F={observed}\div 0.5={estimate}", 14, color)
    p.body(
        670,
        "흐림을 되돌리려고 G를 H로 나누는 계산이 역필터(Inverse Filter)입니다. H가 0이면 나눌 수 없습니다.",
        "복원할 때는 G와 H만 압니다. F가 0.64이고 W가 0이어도 G가 0.32라서 두 경우를 구별할 수 없습니다.",
        "G에 곱하는 배율(Gain)은 1/H입니다. 0.5로 나누면 2를 곱한 셈이라 잡음도 0.02에서 0.04로 커집니다.",
        "배율이 너무 커지지 않게 제한하는 방법이 정규화(Regularization)입니다. 1/H의 분자와 분모에 H를 곱하면",
        "H/H²입니다. 분모에 양수 λ를 더해 배율을 H/(H² + λ)로 낮추면 무늬도 잡음도 덜 커집니다.",
        dy=16.5,
    )
    p.line(L, 747, R, 747)
    p.body(
        762,
        "원본을 따로 보관한 실험에서는 원본과 복원한 사진이 얼마나 비슷한지 PSNR이라는 점수로 나타냅니다.",
        "각 칸에서 두 사진의 밝기 차이를 제곱해 평균을 냅니다. 이 평균이 작을수록 PSNR이 높습니다.",
        color=SUB,
        sz=10,
        dy=16,
    )


def _tile(p, cx, top, values, step, *, mark=0, color=BLUE, numbers=False):
    """Render each sample as a square, keeping the 8 x 8 periodic grid visible at print size."""
    size = step * len(values)
    left = cx - size / 2
    for (m, n), value in np.ndenumerate(values):
        x, y = left + n * step, top + m * step
        gray = f"{round(value * 255):02x}"
        p.box(x, y, step, step, "#" + gray * 3, GRID if numbers else None, 0)
        if numbers:
            p.text(x + step / 2, y + step / 2 + 3, f"{value:g}", 9.4, INK if value >= 0.5 else WHITE, True, "center")
    corners = [(left, top), (left + size, top), (left + size, top + size), (left, top + size), (left, top)]
    p.path(corners, GRID, 0.7)
    if mark:
        start, end = 4 - mark // 2, 5 + mark // 2
        corners = [
            (left + n * step, top + m * step) for m, n in [(start, start), (start, end), (end, end), (end, start)]
        ]
        p.path([*corners, corners[0]], WHITE, 2.7)
        p.path([*corners, corners[0]], color, 1.5)


def _photo_2d(p, f, weights, blurred, g):
    photos = [
        (L + 43, "원본  f", "f[4, 4] = 1", BLUE),
        (L + 150, "표시한 아홉 칸", "가운데가 [4, 4]", BLUE),
        (L + 254, "섞는 비율  h", "전체를 16으로 나눔", SUB),
        (L + 363, "흐린 사진  h * f", "0.725", TEAL),
        (L + 466, "촬영한 사진  g", "0.735", ORANGE),
    ]
    for x, title, caption, color in photos:
        p.text(x, 204, title, 9.3, color, True, "center")
        p.text(x, 299, caption, 9, color, True, "center")
    _tile(p, photos[0][0], 212, f, 9, mark=3)
    p.arrow(L + 85, 248, L + 108, 248, BLUE)
    _tile(p, photos[1][0], 212, f[3:6, 3:6], 24, numbers=True)
    p.text(L + 202, 253, "×", 14, SUB, True, "center")
    for (m, n), value in np.ndenumerate(weights):
        x, y = photos[2][0] + (n - 1) * 24, 224 + m * 24
        p.box(x - 12, y - 12, 24, 24, BLUE if value == 4 else PAPER if value == 2 else WHITE, GRID, 0)
        p.text(x, y + 3, value, 10, WHITE if value == 4 else INK, True, "center")
    p.arrow(L + 297, 248, L + 320, 248, TEAL)
    _tile(p, photos[3][0], 212, blurred, 9, mark=1, color=TEAL)
    p.text(L + 414, 252, "+ w", 9, ORANGE, True, "center")
    _tile(p, photos[4][0], 212, g, 9, mark=1, color=ORANGE)


def before_2d(p: Book):
    p.page(
        "One Photo, Two Calculations",
        "같은 사진의 [4, 4] 칸을 두 번 계산해 봅시다. 이웃한 칸을 섞어도, 무늬를 겹쳐도 같은 값이 나올까요?",
        "06B   /   IMAGE RESTORATION",
        p.site + "?lec01=" + quote("② Distortion 보정"),
        watch=(5,),
    )
    m, n = np.indices((8, 8))
    patterns = [(2, 0), (0, 2), (2, 2)]
    waves = np.array([np.cos(2 * pi * (u * n + v * m) / 8) for u, v in patterns])
    contrasts = np.array([0.60, 0.20, 0.20])

    def compose(levels):
        return 0.5 + 0.5 * sum(level * wave for level, wave in zip(levels, waves))

    f = compose(contrasts)
    weights = np.outer([1, 2, 1], [1, 2, 1])
    blurred = sum(weight * np.roll(f, (i - 1, j - 1), axis=(0, 1)) for (i, j), weight in np.ndenumerate(weights)) / 16
    g = blurred + 0.01 * waves[0]
    p.sub(141, "01    사진의 한 칸을 이웃과 섞습니다", "g = h * f + w")
    p.body(
        163,
        "원본 f는 8 × 8칸입니다. 위에서 아래로 행 m, 왼쪽에서 오른쪽으로 열 n을 0부터 7까지 셉니다. 사진은",
        "사방으로 이어져 반복됩니다. 가로와 세로로 각각 [1, 2, 1] ÷ 4씩 섞으면 아홉 칸에 곱할 비율 h를 얻습니다.",
        dy=17,
    )
    _photo_2d(p, f, weights, blurred, g)
    p.body(
        321,
        "같은 자리끼리 곱해 더한 뒤 16으로 나누면 11.6 ÷ 16 = 0.725입니다. 이 계산을 합성곱(*)이라 합니다.",
        "잡음 w를 더하면 촬영한 사진 g가 됩니다. 표시한 칸에서는 g[4, 4] = 0.725 + 0.01 = 0.735입니다.",
        dy=17,
    )
    p.sub(365, "02    같은 사진을 세 가지 무늬로 읽습니다")
    p.body(
        387,
        "무늬 C가 가로 8칸 안에서 반복되는 횟수를 u, 세로 8칸에서 반복되는 횟수를 v로 씁니다. 아래 세로줄은",
        "오른쪽으로 갈 때 두 번 밝아져 (2, 0)입니다. 그림에서 검정은 −1, 회색은 0, 흰색은 +1입니다.",
        dy=17,
    )
    for i, (pattern, label) in enumerate(zip(patterns, ["세로줄", "가로줄", "대각선"])):
        x = L + 42 + 85 * i
        _tile(p, x, 416, 0.5 + 0.5 * waves[i], 7)
        p.text(x, 487, f"{label}  {pattern}", 8.7, SUB, True, "center")
    p.text(L + 386, 424, "C는 +1, 0, −1, 0을 반복합니다. 0번에서 +1로 시작해", 9.8, BLUE, True, "center")
    p.text(L + 386, 439, "세로줄은 n, 가로줄은 m, 대각선은 m+n번째 값을 씁니다.", 9.6, BLUE, True, "center")
    p.math(L + 386, 460, r"f=0.5+0.5\,(0.60\,C_{2,0}+0.20\,C_{0,2}+0.20\,C_{2,2})", 13.2)
    p.math(L + 386, 483, r"w=0.01\,C_{2,0}", 14.5, ORANGE)
    p.body(
        510,
        "각 무늬의 가장 밝은 칸과 어두운 칸의 차이가 F입니다. 회색 0.5에서 위아래로 F/2씩 변합니다. 세로줄은",
        "0.80 − 0.20 = 0.60입니다. Noise도 같은 방식으로 W = 0.01 − (−0.01) = 0.02입니다.",
        dy=17,
    )
    p.sub(554, "03    각 무늬에 남은 비율 H를 곱합니다", "G = H · F + W")
    p.body(
        576,
        "세로줄의 밝기 변화 [0, 1, 0]을 가로로 섞으면 가운데가 ½이 됩니다. 세로로는 값이 같아 그대로입니다.",
        "대각선은 양쪽 방향에서 절반씩 줄어 ¼이 남습니다. 가운데 점(·)은 같은 (u, v)끼리 곱하라는 뜻입니다.",
        "여기서는 밝아지는 위치(위상)가 어긋나지 않아 실수만 써서 촬영한 무늬의 대비 G를 구할 수 있습니다.",
        dy=17,
    )
    rows = [["무늬  (u, v)", "원본 F", "남은 비율 H", "잡음 W", "사진에 남은 대비 G"]]
    gains = np.array([0.50, 0.50, 0.25])
    noise = np.array([0.02, 0, 0])
    observed = gains * contrasts + noise
    assert np.allclose(g, compose(observed))
    for pair, F, H, W, G in zip(patterns, contrasts, gains, noise, observed):
        rows.append([str(pair), f"{F:.2f}", f"{H:.2f}", f"{W:.2f}", f"{H:.2f} × {F:.2f} + {W:.2f} = {G:.2f}"])
    p.table(622, rows, [1, 1, 1.1, 0.9, 2.4], 22, 9.8)
    p.body(735, "각 무늬에 G의 절반을 곱해 평균 밝기 0.5에 더합니다. [4, 4]에서는 세 물결이 모두 +1입니다.")
    p.eq(
        745,
        r"g=0.5+0.5\,(0.32\,C_{2,0}+0.10\,C_{0,2}+0.05\,C_{2,2})\quad g[4,4]=0.5+0.5\,(0.32+0.10+0.05)=0.735",
        13,
        35,
    )


def _echo_rows(p):
    original = (2, 0, 0)
    echo = (0,) + tuple(a / 2 for a in original[:-1])
    recorded = tuple(a + b for a, b in zip(original, echo))
    x0, step = L + 194, 125
    for n in range(len(original)):
        p.text(x0 + n * step, 242, f"n = {n}", 9.4, SUB, True, "center")
    for j, (name, values, color) in enumerate(
        [("처음 소리   x[n]", original, BLUE), ("메아리", echo, TEAL), ("녹음   y[n]", recorded, ORANGE)]
    ):
        y = 251 + 49 * j
        p.text(L, y + 19, name, 10.7, color, True)
        for n, value in enumerate(values):
            x = x0 + n * step
            p.box(x - 42, y, 84, 28, PAPER if value else WHITE, color if value else GRID, 4)
            p.text(x, y + 19, f"{value:g}", 12.5, color if value else SUB, True, "center")
            if j == 0 and value:
                p.arrow(x + 22, y + 29, x + step - 22, y + 47, TEAL)
                p.text(x + step - 11, y + 42, "× 0.5", 9.4, TEAL, True)
            if j == 1:
                p.line(x - 42, y + 38, x + 42, y + 38, SUB, 0.9)
        if j == 1:
            p.text(x0 - 62, y + 20, "+", 14, SUB, True, "center")


def before_echo(p: Book):
    p.page(
        "How an Echo Forms",
        "벽에 부딪힌 소리가 조금 늦게 한 번 더 들리는 현상이 메아리(Echo)입니다.",
        "07A   /   ECHO & INVERSE SYSTEM",
        p.site + "?lec01=" + quote("② Distortion 보정"),
        watch=(5,),
    )
    p.sub(146, "01    손뼉을 한 번 쳤는데 왜 두 번 들릴까요?")
    p.body(
        169,
        "손뼉 소리처럼 짧은 신호를 펄스(Pulse)라고 합니다. 여기서는 첫 칸에만 크기 2인 소리를 넣습니다.",
        "시간 순서대로 칸에 0부터 번호를 붙이고, n번 칸의 원래 소리를 x[n]이라고 씁니다.",
        "메아리는 원래 소리의 복사본입니다. 늦게 오는 칸 수는 지연(Delay) D, 크기의 배율은 이득(Gain) a입니다.",
        "여기서는 한 칸 늦게(D = 1), 절반 크기(a = 0.5)로 한 번 돌아옵니다. 녹음 y[n]은 두 소리의 합입니다.",
    )
    _echo_rows(p)
    p.body(
        401,
        "화살표를 따라가 보세요. 첫 소리 2가 한 칸 뒤에 1로 돌아옵니다. 이때는 이미 손뼉 소리가 끝났습니다.",
        "그래서 두 번째 칸의 녹음값은 0 + 1 = 1입니다. 잡음이 전혀 없어도 메아리 때문에 녹음이 달라집니다.",
    )
    p.sub(448, "02    녹음에서 무엇을 빼야 할까요?", "D = 1     /     a = 0.5     /     Noise = 0")
    p.body(
        471,
        "이제 위의 두 줄을 가리고 녹음만 봅시다. 메아리가 언제, 얼마만큼 돌아오는지는 안다고 가정합니다.",
        "지금이 n번 칸이면 한 칸 전은 n − 1입니다. 지금 도착한 메아리는 그때 낸 소리 x[n−1]의 절반입니다.",
    )
    p.eq(502, r"y[n]=x[n]+0.5\,x[n-1]\qquad\Longrightarrow\qquad x[n]=y[n]-0.5\,x[n-1]", 16, 43)
    p.body(567, "양쪽에서 같은 메아리를 빼면 x[n]만 남습니다. 시작 전에는 조용했으므로 x[−1] = 0부터 출발합니다.")
    p.table(
        580,
        [
            ["현재 칸 n", "녹음 y[n]", "앞서 구한 소리", "지금 도착한 메아리", "이번에 복원한 소리"],
            ["0", "2", "x[−1] = 0", "0.5 × 0 = 0", "2 − 0 = 2"],
            ["1", "1", "x[0] = 2", "0.5 × 2 = 1", "1 − 1 = 0"],
            ["2", "0", "x[1] = 0", "0.5 × 0 = 0", "0 − 0 = 0"],
        ],
        [1, 1.1, 1.5, 1.8, 1.9],
        24,
    )
    p.sub(703, "03    한 칸 전에 복원한 값을 왜 다시 쓸까요?")
    p.body(
        724,
        "메아리는 한 번만 옵니다. n = 1에서 새로 낸 소리만 다음 칸에 돌아오므로 마지막 줄에 x[1] = 0을 씁니다.",
        "앞선 결과를 다시 쓰면 재귀적(Recursive)이고, 현재와 과거의 녹음만 쓰면 인과적(Causal)입니다.",
        "이처럼 녹음에서 원래 소리를 되찾는 규칙을 역시스템(Inverse System)이라고 합니다.",
        "메아리가 D칸 늦게 오면 n − D번 칸의 복원값에 a를 곱한 뒤 지금 녹음에서 뺍니다.",
        dy=17,
    )

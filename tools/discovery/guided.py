"""Worked examples in the slide deck. Keep the video chapter numbers stable."""

import json
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pymupdf
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).parent


def context(page, tag):
    if 34 <= page <= 41:
        return "새 센서 x     /     1초 주기    ·    평균 0    ·    잡음 없음    ·    1~6 Hz만 허용    ·    성분 수는 검사로 결정"
    return tag


def matrix(draw, labels, rows, y=166, step=44):
    x0 = 246
    for j, row in enumerate([labels, *rows]):
        y0 = y + j * step
        draw.line(49, y0 + 13, 911, y0 + 13, draw.RULE if j else draw.INK)
        for k, item in enumerate(row):
            dx = (914 - x0) / (len(row) - 1)
            color = draw.SUB if not j else draw.C if not k else draw.INK
            draw.text(
                51 if not k else x0 + dx * (k - 0.5),
                y0,
                item,
                17 if j else 15,
                color,
                not k or not j,
                "left" if not k else "center",
                x0 - 58 if not k else dx - 4,
            )


def main_example(d, p):
    def center(y, s, col=None, size=19):
        d.text(480, y, s, size, col or d.G, True, "center")

    if p == 35:
        d.table(
            ["후보 k", "반 초 동안 돈 각도", "반 초 뒤의 높이", "두 값의 평균"],
            [
                ("1 Hz", "180°", "부호가 뒤집힌다", "0"),
                ("2 Hz", "360°", "같은 높이로 돌아온다", "원래 높이"),
                ("3, 5 Hz", "540°, 900°", "부호가 뒤집힌다", "0"),
                ("4, 6 Hz", "720°, 1080°", "같은 높이로 돌아온다", "원래 높이"),
            ],
            [49, 216, 436, 735, 925],
        )
        center(445, "예를 들어   [x(0.25) + x(0.75)] / 2 = (−1 − 3) / 2 = −2")
    if p == 39:
        center(169, "aₖ = Σ xₙ Cₖ(tₙ) / Σ Cₖ²(tₙ)       Cₖ(t) = cos(2πkt)       tₙ = n/16초", d.INK)
        matrix(
            d,
            ["후보 k (Hz)", "1", "2", "3", "4", "5", "6"],
            [
                ["곱의 합  Σ xₙ Cₖ", "0", "16", "0", "0", "0", "0"],
                ["제곱합  Σ Cₖ²", "8", "8", "8", "8", "8", "8"],
                ["계수  aₖ", "0", "2", "0", "0", "0", "0"],
            ],
            213,
            39,
        )
        center(384, "후보 주파수 2 Hz    →    1초에 두 바퀴 도는 기준 cos(4πt)를 시험했다.", d.C, 19)
        center(426, "Cosine 계수 2    →    곱의 합 16을 제곱합 8로 나눴다.  (16/16) / (8/16) = 2", d.S, 18)
    if p == 40:
        d.plot(
            49,
            "남은 파동 r(t)   ·   한 주기 확대",
            lambda t: d.sin(10 * d.pi * t),
            end=0.2,
            ticks=[0, 0.05, 0.1, 0.15, 0.2],
            marks=[(i / 20, d.sin(i * d.pi / 2)) for i in range(5)],
            col=d.S,
        )
        d.text(505, 181, "1~6 Hz를 두 기준으로 검사한 결과", 18, d.INK, True)
        for j, (label, data) in enumerate(
            [
                ("후보 k (Hz)", ["1", "2", "3", "4", "5", "6"]),
                ("Cosine", ["0", "2", "0", "0", "0", "0"]),
                ("Sine", ["0", "0", "0", "0", "1", "0"]),
            ]
        ):
            y = 230 + 52 * j
            d.text(505, y, label, 16, d.SUB, True)
            for k, v in enumerate(data):
                d.text(
                    651 + 47 * k, y, v, 18, d.INK if j == 0 or v == "0" else (d.C if j == 1 else d.S), True, "center"
                )
            d.line(505, y + 15, 909, y + 15)
        center(434, "1~6 Hz 중 2 Hz와 5 Hz에서만 하나 이상의 계수가 0이 아니다.", d.INK)
    if p == 53:
        for x, T, color in [(49, 2, d.C), (507, 4, d.S)]:
            d.text(x, 176, f"복사 간격 T = {T}초", 18, d.INK, True)

            def X(t, x=x):
                return x + 212 + t * 37

            for t in [-4, -2, 0, 2, 4]:
                d.text(X(t), 380, str(t).replace("-", "−"), 15, d.SUB, anchor="center")
            d.text(x + 390, 398, "시간 (s)", 14, d.SUB, anchor="right")
            for v, y in [(1, 223), (0, 354)]:
                d.line(X(-5), y, X(5), y)
                d.text(x + 5, y + 5, str(v), 15, d.SUB)
            d.line(X(0), 206, X(0), 354, d.SUB, 1, True)
            for mid in range(-4, 5, T):
                a, b = X(mid - 0.5), X(mid + 0.5)
                for l, r in [(a, a), (b, b)]:
                    d.line(l, 354, r, 223, color, 2)
                d.line(a, 223, b, 223, color, 2.5)
        d.pair("Δf = 1/2 = 0.5 Hz", "Δf = 1/4 = 0.25 Hz")


def extra(d, p):
    def center(y, s, col=None, size=18):
        d.text(480, y, s, size, col or d.G, True, "center")

    if p == "pairs":
        matrix(
            d,
            ["표본 번호 n", *map(str, range(8))],
            [
                ["xₙ", "2", "√2+A", "−q", "−√2−B", "−1", "−√2−B", "−q", "√2+A"],
                ["xₙ₊₈", "2", "√2−A", "q", "−√2+B", "−3", "−√2+B", "q", "√2−A"],
                ["짝평균 Eₙ", "2", "√2", "0", "−√2", "−2", "−√2", "0", "√2"],
                ["반차 Dₙ", "0", "A", "−q", "−B", "1", "−B", "−q", "A"],
            ],
            173,
            44,
        )
        center(397, "잡음 없는 예제의 입력값    q = √2/2,   A = √(2 + √2)/2,   B = √(2 − √2)/2", d.SUB, 16)
        center(439, "1번 열에서   [(√2 + A) + (√2 − A)] / 2 = √2    ·    두 값의 차를 2로 나누면 A")
    elif p == "cosine":
        matrix(
            d,
            ["표본 번호 n", *map(str, range(8))],
            [
                ["짝평균 Eₙ", "2", "√2", "0", "−√2", "−2", "−√2", "0", "√2"],
                ["C₂ = cos(45° × n)", "1", "q", "0", "−q", "−1", "−q", "0", "q"],
                ["Eₙ × C₂", "2", "1", "0", "1", "2", "1", "0", "1"],
                ["C₂²", "1", "1/2", "0", "1/2", "1", "1/2", "0", "1/2"],
            ],
            171,
            43,
        )
        center(388, "q = √2/2     ·     √2 × q = 1     ·     q² = 1/2     ·     두 줄의 합은 각각 8과 4다.", d.SUB, 17)
        center(434, "16점 전체로 돌아가면   Σ xₙ C₂ = 2 × 8 = 16,    Σ C₂² = 2 × 4 = 8", d.C, 20)
    elif p == "sine":
        matrix(
            d,
            ["표본 번호 n", *map(str, range(8))],
            [
                ["반차 Dₙ", "0", "A", "−q", "−B", "1", "−B", "−q", "A"],
                ["각도 (360°씩 빼기)", "0°", "112.5°", "225°", "337.5°", "90°", "202.5°", "315°", "67.5°"],
                ["S₅", "0", "A", "−q", "−B", "1", "−B", "−q", "A"],
                ["Dₙ × S₅ = S₅²", "0", "A²", "1/2", "B²", "1", "B²", "1/2", "A²"],
            ],
            170,
            42,
        )
        center(386, "A = sin 67.5°,   B = sin 22.5°,   q = √2/2.   A² + B² = 1이므로 마지막 줄의 합은 4다.", d.SUB, 16)
        center(431, "반 초 뒤 S₅도 부호가 바뀐다.  Σ xₙ S₅ = 2 × 4 = 8,    Σ S₅² = 2 × 4 = 8", d.C, 19)


def render(d, asset, deck):
    # Main slide numbers stay aligned with the existing video, VTT and workbook.
    rows = defaultdict(list)
    for filename in ("series_steps", "complex_steps", "discrete_steps"):
        for row in (HERE / (filename + ".txt")).read_text().splitlines():
            pg, tag, title, desc, *body, why = row.split("|")
            assert len(body) == 6
            rows[int(pg)].append((tag, title, desc, body, why))
    rows[38].extend(
        [
            (
                "Sensor Data",
                "16개 측정값을 어떻게 여덟 쌍으로 묶을까?",
                "xₙ = x(n/16)이다. 같은 열의 두 값은 반 초 차이다. 두 값의 합과 차를 각각 2로 나눠 보자.",
                "pairs",
                "E는 짝수 Hz만, D는 홀수 Hz만 담는다. 두 묶음을 모두 검사해야 원래 기록을 설명할 수 있다.",
            ),
            (
                "Cosine Test",
                "2 Hz 후보에서 16과 8은 어떻게 나올까?",
                "한 칸에 360° × 2/16 = 45°씩 돈다. 반 초 뒤 C₂가 같으므로 두 곱을 합치면 (xₙ + xₙ₊₈) C₂ = 2 Eₙ C₂다.",
                "cosine",
                "폭 1/16초를 곱하면 위 넓이는 1, 아래 넓이는 1/2이다. 나누면 a₂ = 2다.",
            ),
        ]
    )
    rows[39].append(
        (
            "Sine Test",
            "5 Hz 후보를 측정값으로 직접 검사하면?",
            "38B의 반차 Dₙ을 쓴다. 5 Hz Sine은 한 칸에 360° × 5/16 = 112.5°씩 돈다.",
            "sine",
            "b₅ = 8/8 = 1이다. 홀수 Hz 묶음 D와 S₅가 일치하므로 다른 홀수 후보의 계수는 0이다.",
        )
    )
    buf = BytesIO()
    d.cv = Canvas(buf, pagesize=(960, 540), invariant=True)
    titles = {}
    for page, entries in sorted(rows.items()):
        for j, (tag, title, desc, body, why) in enumerate(entries):
            key = f"{page}{chr(65 + j)}"
            titles[key] = title
            d.text(49, 34, context(page, "WORKED EXAMPLE     /     " + tag), 14, d.SUB, True)
            d.text(911, 34, key, 15, d.C, True, "right")
            d.text(48, 83, title, 30, d.INK, True)
            d.text(49, 124, desc, 18, d.SUB)
            if isinstance(body, str):
                extra(d, body)
            else:
                for k in range(3):
                    y = 193 + k * 104
                    d.line(49, y - 36, 911, y - 36)
                    d.text(49, y, f"{k + 1:02}", 16, d.SUB, True)
                    d.text(105, y, body[2 * k], 22, [d.C, d.INK, d.G][k], True, limit=803)
                    d.text(105, y + 36, body[2 * k + 1], 17, d.INK, limit=803)
            d.line(49, 466, 911, 466)
            d.text(480, 504, why, 18, d.INK, True, "center")
            d.cv.showPage()
    d.cv.save()
    extra_doc = pymupdf.open(stream=buf.getvalue(), filetype="pdf")
    guide = pymupdf.open()
    toc = []
    with ZipFile(asset / "worked.zip", "w", ZIP_DEFLATED) as z:
        z.writestr("titles.json", json.dumps(titles, ensure_ascii=False))
        for page, (_, title, _) in enumerate(deck.get_toc(), 1):
            guide.insert_pdf(deck, from_page=page - 1, to_page=page - 1)
            toc.append([1, title, len(guide)])
            for k, (key, name) in enumerate(titles.items()):
                if int(key[:-1]) != page:
                    continue
                guide.insert_pdf(extra_doc, from_page=k, to_page=k)
                toc.append([2, f"{key}   {name}", len(guide)])
                z.writestr(key + ".png", extra_doc[k].get_pixmap(matrix=pymupdf.Matrix(1.5, 1.5)).tobytes())
    guide.set_toc(toc)
    guide.set_metadata({"title": "푸리에 변환을 처음부터 발견하기 · 본문과 손계산 풀이"})
    guide.save(asset / "Fourier_Guided_KO.pdf", garbage=4, deflate=True)

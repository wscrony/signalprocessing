"""Build the 67 aligned writing sheets, review key, and end-of-lesson practice."""

import json
import sys
from io import BytesIO
from pathlib import Path

import pymupdf
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from tools.discovery.build import ASSET
from tools.discovery.recording import draw, ordered, wrap
from tools.notes.layout import BLUE, GRID, INK, SUB, TEAL, H, W, register_fonts, width

EXERCISES = [
    (
        "Multiple choice",
        "주파수 한 가지",
        "x(t) = 1 + 5 cos(2πt) − 12 sin(2πt)이다. 최댓값을 고르고, 두 계수의 절댓값을 더해서는 안 되는 이유를 쓰자.",
        "A   12        B   13        C   14        D   18",
        "C. 같은 각도를 쓰므로 합친 진폭은 √(5² + (−12)²) = 13이다. 중심선 1을 더해 14다. 두 항이 각각 최대가 되는 시각은 다르다.",
    ),
    (
        "Short answer",
        "숨은 성분",
        "u = 2 cos(2πt), v = u + 6 sin(4πt)이다. t = n/4초에서 왜 구별되지 않는지 보이고, t = 1/8초에 v − u를 구하자.",
        "n = 0, 1, 2, 3      ·      sin(π/2) = 1",
        "4π(n/4) = nπ이고 sin(nπ) = 0이다. 네 점은 모두 같다. t = 1/8초이면 v − u = 6 sin(π/2) = 6이다. 새 표본이 두 후보를 구별해 준다.",
    ),
    (
        "Derivation",
        "분모를 유도하기",
        "주기 T, 양의 정수 k에 대해 C = cos(2πkt/T)이다. 0초부터 T초까지 C²의 적분을 구하고 Cosine 계수에 2/T가 붙는 이유를 쓰자.",
        "cos² θ = (1 + cos 2θ)/2",
        "상수 1/2의 넓이는 T/2다. 나머지 Cosine은 2k바퀴 돌아 적분이 0이다. 따라서 ∫xC dt를 ∫C² dt로 나누는 일은 2/T를 곱하는 일이다. k = 0은 따로 평균을 구한다.",
    ),
    (
        "Multiple choice",
        "어떤 간격을 바꾸는가?",
        "높이 1, 폭 1초인 직사각형 펄스 하나를 T초마다 복사한다. T를 4초에서 8초로 바꾸면 0.5 Hz에서 k와 계수 c의 크기는 어떻게 달라질까?",
        "A   k 두 배, c 절반      B   둘 다 두 배      C   둘 다 절반",
        "A. k = fT이므로 2에서 4로 바뀐다. 원래 펄스의 X(0.5)는 일정하고 c = X(0.5)/T이므로 c는 절반이다. c를 1/T로 나누면 같은 값이 남는다.",
    ),
    (
        "Short answer",
        "폭과 중심 시각",
        "높이 2인 펄스가 0.125초부터 0.625초까지 켜진다. 0 Hz 값, 첫 양의 영점, 중심이 0인 같은 펄스에 대한 1 Hz의 위상 변화를 구하자.",
        "위상 변화는 −360° × 주파수 × 지연 시간이다.",
        "폭은 0.625 − 0.125 = 0.5초다. 넓이는 2 × 0.5 = 1, 첫 영점은 1/0.5 = 2 Hz다. 중심 시각은 0.375초이므로 위상 변화는 −360° × 0.375 = −135°다.",
    ),
    (
        "Explanation",
        "측정 계획 세우기",
        "초당 32회로 2.5 Hz를 1초 기록했다. 2초 기록할 때와 초당 64회로 1초 기록할 때 중 어느 방법이 이 주파수를 DFT 눈금에 맞추는가? 근거를 쓰자.",
        "두 기록 모두 64점이다. 간격은 관측 시간의 역수다.",
        "2초를 기록한다. 간격 0.5 Hz의 5번 칸이 2.5 Hz다. 초당 64회로 1초를 재면 여전히 간격은 1 Hz다. 측정 횟수가 같아도 기록 길이에 따라 주파수 간격이 다르다.",
    ),
]


def make():
    rows = [r.split("|") for r in Path(__file__).with_name("checkpoints.txt").read_text().splitlines()]
    seq = ordered()
    spans = json.loads((ASSET / "timeline.json").read_text())["pages"]
    slides = pymupdf.open(ASSET / "Fourier_Slides_KO.pdf")
    assert len(rows) == len(seq) == len(spans) == len(slides) == 67
    buf = BytesIO()
    cv = Canvas(buf, pagesize=(W, H), invariant=True)
    toc = []

    def text(y, s, sz=12, color=INK, b=False, x=40, w=W - 80):
        while width(s, sz, b) > w:
            sz -= 0.25
        assert sz >= 8, (s, sz)
        draw(cv, x, H - y, s, sz, color, b)

    def paragraph(y, s, sz=12, step=19, maxlines=3, color=INK):
        while len(wrap(s, sz, W - 82)) > maxlines:
            sz -= 0.25
        assert sz >= 9, (s, sz)
        for j, l in enumerate(wrap(s, sz, W - 82)):
            text(y + step * j, l, sz, color)

    def rule(y, c=GRID):
        cv.setLineWidth(0.55)
        cv.setStrokeColor(HexColor(c))
        cv.line(40, H - y, W - 40, H - y)

    def head(p, tag, title):
        text(38, "SIGNAL PROCESSING     /     FOURIER", 9, BLUE, True)
        text(38, tag, 10, TEAL, True, x=324, w=237)
        rule(52, BLUE)
        text(86, title, 20, INK, True)
        rule(795)
        text(813, "푸리에 변환을 처음부터 발견하기", 9, SUB)
        text(813, f"{p:02}   /   89", 9, BLUE, True, x=503, w=60)
        toc.append([1, f"{p:02}   {title}", p])

    def clock(t):
        return f"{int(t) // 60:02}:{int(t) % 60:02}"

    for p, (r, ch, tm) in enumerate(zip(rows, seq, spans), 1):
        why, q, choices, _ = r
        head(p, f"SLIDE  {p:02}      {clock(tm['start'])} – {clock(tm['end'])}", ch["title"])
        paragraph(114, why, 12, 17, 2, TEAL)
        text(162, "01    아래 그림을 가리고 직접 채우기", 11, BLUE, True)
        paragraph(189, q, 13, 19, 2)
        text(232, "후보      " + choices, 11, SUB, True)
        for y in (268, 301):
            rule(y)
        text(336, "02    그림과 식을 대조하기", 11, BLUE, True)
        text(336, f"빈칸과 질문 해설   {68 + (p - 1) // 4}쪽", 9, SUB, x=415, w=146)
        paragraph(658, ch["prompt"], 12, 18, 3)
        for y in (724, 753, 782):
            rule(y)
        cv.showPage()
    for i in range(17):
        head(
            68 + i,
            "REVIEW     /     스스로 채점하기",
            f"{4 * i + 1:02}–{min(4 * i + 4, 67):02}쪽 빈칸과 생각 문제 풀이",
        )
        for j in range(4):
            idx = 4 * i + j
            if idx >= 67:
                break
            y = 131 + 168 * j
            text(y, f"{idx + 1:02}    " + seq[idx]["title"], 13, BLUE, True)
            paragraph(y + 26, rows[idx][3], 11, 16, 3, TEAL)
            ch = seq[idx]
            hint = ch["hint"]
            if idx == 66:
                hint = "높이 1인 펄스를 0.1초 더 늦춰도 넓이 0.25와 첫 영점 4 Hz는 유지된다. 1 Hz의 위상은 −126°가 된다. 두 경계에서는 높이 0과 1의 평균인 0.5로 복원된다."
            paragraph(y + 80, hint, 11, 16, 5)
            rule(y + 151)
        cv.showPage()
    for i in range(3):
        head(
            85 + i,
            "PRACTICE     /     중급·응용",
            ["한 주파수라는 가정 점검하기", "한 주기에서 한 번의 펄스까지", "측정 조건을 스스로 정하기"][i],
        )
        for j in range(2):
            idx = i * 2 + j
            kind, title, q, tip, _ = EXERCISES[idx]
            y = 133 + 342 * j
            text(y, f"Q{idx + 1}    {title}     ·     {kind}", 13, BLUE, True)
            paragraph(y + 29, q, 12, 19, 4)
            text(y + 105, tip, 11, TEAL)
            for z in range(7):
                rule(y + 139 + z * 27)
        cv.showPage()
    for i in range(2):
        head(88 + i, "SOLUTIONS     /     계산 확인", f"연습문제 {3 * i + 1}–{3 * i + 3} 풀이")
        for j in range(3):
            idx = i * 3 + j
            y = 142 + 217 * j
            text(y, f"Q{idx + 1}    " + EXERCISES[idx][1], 14, BLUE, True)
            paragraph(y + 34, EXERCISES[idx][-1], 13, 23, 6)
            rule(y + 179)
        cv.showPage()
    cv.save()
    doc = pymupdf.open(stream=buf.getvalue(), filetype="pdf")
    # Keep the part that supplies the input data. Omit the worked results.
    crops = {
        7: (35, 155, 550, 460),
        8: (35, 155, 480, 402),
        11: (35, 155, 729, 409),
        13: (40, 146, 924, 305),
        15: (36, 151, 570, 469),
        18: (43, 145, 915, 398),
        20: (33, 151, 646, 414),
        21: (35, 150, 924, 398),
        22: (37, 153, 663, 340),
        23: (40, 152, 703, 408),
        28: (30, 150, 920, 389),
        29: (42, 150, 900, 261),
        30: (42, 150, 919, 388),
        31: (40, 145, 915, 400),
        33: (35, 152, 930, 401),
        35: (44, 151, 911, 255),
        37: (38, 152, 919, 394),
        39: (505, 145, 907, 432),
        43: (34, 151, 914, 392),
        44: (35, 150, 923, 403),
        47: (25, 155, 490, 414),
        50: (40, 155, 915, 270),
        51: (40, 155, 919, 407),
        55: (39, 153, 925, 406),
        56: (36, 152, 921, 410),
        57: (39, 155, 925, 398),
        60: (45, 152, 590, 372),
        61: (39, 150, 922, 407),
        63: (40, 149, 915, 403),
        64: (40, 144, 916, 390),
        67: (40, 150, 480, 423),
    }
    for j in range(67):
        bounds = crops.get(j + 1)
        dest = pymupdf.Rect(40, 350, W - 40, 350 + (W - 80) * 9 / 16)
        if bounds:
            rect = pymupdf.Rect(bounds)
            # Draw only the selected diagram so neighbouring text cannot bleed into the margin.
            img = slides[j].get_pixmap(matrix=pymupdf.Matrix(1.75, 1.75), clip=rect)
            doc[j].insert_image(dest, stream=img.tobytes())
        else:
            doc[j].show_pdf_page(dest, slides, j)
    doc.set_toc(toc)
    doc.set_metadata({"title": "푸리에 변환을 처음부터 발견하기 · 67장 필기노트와 연습문제"})
    doc.save(ASSET / "Fourier_Workbook_KO.pdf", garbage=4, deflate=True)


if __name__ == "__main__":
    register_fonts(Path(sys.argv[1]))
    make()

"""Collect the individual handouts with a linked index and the lecture 01 review."""

from argparse import ArgumentParser
from math import pi, sin
from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from pypdf.generic import Fit
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from sp.course import LECTURES
from sp.series import SITE, Episode
from sp.transfer import ITEMS
from tools.notes.series import HEAD, ROOT, compile_pdf, md

LABELS = ["신호 처리 입문"] + [lec.short for lec in LECTURES[1:]]
REVIEW = {"notes": "1강 서술형 응용", "solutions": "1강 서술형 응용 풀이"}


def draw_samples(path):
    """Vector plot of the two explicit lecture 01 functions at 4 Hz."""
    canvas = Canvas(str(path), pagesize=(480, 146))
    ink, blue, teal, orange = map(HexColor, ("#172B48", "#174FB7", "#007560", "#CF531C"))

    def position(t, frequency):
        value = sin(2 * pi * t) + 0.5 * sin(2 * pi * frequency * t + 0.6)
        return 24 + 424 * t, 72 + 32 * value

    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(ink)
    canvas.setLineWidth(0.5)
    canvas.setStrokeColor(HexColor("#D6E0EE"))
    for h in (-1, 0, 1):
        y = 72 + 32 * h
        canvas.line(24, y, 448, y)
        canvas.drawRightString(16, y - 3, str(h))
    for j in range(5):
        x = position(j / 4, 3)[0]
        canvas.line(x, 22, x, 122)
        canvas.drawCentredString(x, 8, f"{j / 4:g}")
    canvas.drawString(462, 8, "s")
    canvas.setLineWidth(1.5)
    for f, color, start, label in [(3, blue, 105, "x(t)"), (-1, teal, 202, "y(t)")]:
        canvas.setStrokeColor(color)
        canvas.line(start, 135, start + 15, 135)
        canvas.drawString(start + 21, 132, label)
        curve = canvas.beginPath()
        curve.moveTo(*position(0, f))
        for i in range(1, 401):
            curve.lineTo(*position(i / 400, f))
        canvas.drawPath(curve)
    canvas.drawString(307, 132, "Samples at 4 Hz")
    canvas.setFillColor(orange)
    canvas.circle(297, 135, 3, stroke=0, fill=1)
    for j in range(5):
        canvas.circle(*position(j / 4, 3), 3, stroke=0, fill=1)
    canvas.save()


def first_review(kind):
    """Keep the one review not already present in a lecture's last page."""
    question, reasoning = ITEMS[1]
    noise, _, alias = question.rpartition(". ")
    noise_key, _, alias_key = reasoning.rpartition(". ")
    assert noise and noise_key
    player = SITE + "/lecture-01/subtitle?topic="
    answers = kind == "solutions"
    return "\n\n".join(
        [
            r"\titleline{" + REVIEW[kind] + "}",
            r"\tagline{01\quad Noise and Inner Product\watchlink{" + player + "08}{관련 영상 08}}",
            md(noise + "."),
            r"아홉 값이 모두 1인 펄스와의 내적은 잡음 표본 아홉 개를 더한 값입니다. "
            r"독립인 잡음의 합에서는 분산을 더합니다. 분산은 표준편차를 제곱한 값입니다. "
            r"모든 값을 $a$배 하면 표준편차는 $|a|$배가 됩니다.",
            r"\tagline{A\quad Variance}" + "표본 하나의 분산과 아홉 표본을 더한 값의 분산을 차례로 적어 보세요.",
            r"\[2^2=4,\qquad \underbrace{4+4+\cdots+4}_{9}=36\]" if answers else r"\writeline" * 3,
            r"\tagline{B\quad Standard Deviation}" + "합의 표준편차를 구하세요. 평균은 합의 몇 배인지 생각해 보세요.",
            r"\[\sqrt{36}=6,\qquad \frac{1}{9}\sqrt{36}=\frac{6}{9}=\frac{2}{3}\]" if answers else r"\writeline" * 3,
            r"\callout{" + md(noise_key + ".") + "}" if answers else r"\writeline" * 2,
            r"\vfill\tagline{02\quad Sampling and Aliasing\watchlink{" + player + "02}{관련 영상 02}}",
            md(alias.removeprefix("별도로 ")),
            r"\begin{align*}"
            r"x(t)&=\sin(2\pi t)+0.5\sin(6\pi t+0.6)\\"
            r"y(t)&=\sin(2\pi t)+0.5\sin(-2\pi t+0.6)"
            r"\end{align*}",
            r"\includegraphics[width=\linewidth]{samples.pdf}",
            r"$t$의 단위는 초이고 $n$은 정수입니다. $t=n/4$에서 두 번째 사인 항의 각도 차이를 구하세요. "
            r"사인은 각도 차이가 $2\pi$의 정수배이면 같은 값을 갖습니다.",
            r"\[(6\pi t+0.6)-(-2\pi t+0.6)=8\pi t=8\pi\cdot\frac{n}{4}=2\pi n\]" if answers else r"\writeline" * 3,
            r"\callout{" + md(alias_key) + "}" if answers else r"\writeline" * 3,
        ]
    )


def validate_videos(pages, n, kind):
    """Require each printed link to point to the matching episode, in reading order."""
    targets = (
        [(1, 4), (2, 5), (3, 6), (7, 8, 9), (10, 11, 12)] if kind == "notes" else [(4, 5, 6), (7, 8, 9, 10, 11, 12)]
    )
    for page, indices in zip(pages, [*targets, (1, 2, 3, 13)], strict=True):
        urls = []
        for ref in page.get("/Annots", []):
            link = ref.get_object()
            if link.get("/A"):
                urls.append(link["/A"]["/URI"])
                left, bottom, right, top = link["/Rect"]
                assert 0 <= left < right <= page.mediabox.width
                assert 0 <= bottom < top <= page.mediabox.height
        expected = [Episode(n, i).url for i in indices]
        assert urls == expected, (n, kind, urls, expected)


def supplement(kind, starts, total):
    solutions = kind == "solutions"
    edition = "정답과 풀이" if solutions else "강의 노트와 연습 문제"
    first = [
        r"\vspace*{9pt}\titleline{신호 처리 입문}",
        r"{\large\bfseries\color{blue}" + edition + r"}\hfill 1–14강\quad / \quad " + str(total) + "쪽",
        r"\par\vspace{10pt}\callout{"
        + (
            "직접 푼 다음 풀이와 비교하세요. 2강부터는 확인 문제, 종합 문제, 필기와 서술형 순서입니다. 초록색 영상 번호를 누르면 해당 실험이나 문제 풀이가 열립니다."
            if solutions
            else "2강부터는 실험과 확인 문제, 종합 문제, 필기와 서술형 순서입니다. 각 강의 마지막 쪽을 펼쳐 두고 초록색 영상 번호를 눌러 실험을 보며 필기하세요."
        )
        + "}",
        r"\tagline{차례\hfill 통합본 PDF 쪽 번호}",
    ]
    for n, label in enumerate([*LABELS, REVIEW[kind]], 1):
        title = f"{n:02}" if n <= 14 else "+"
        first.append(
            r"{\color{blue}\bfseries "
            + title
            + r"}\qquad\textbf{"
            + label
            + r"}\hfill "
            + str(starts[n - 1] + 1)
            + r"\par\vspace{6pt}{\color{line}\hrule}\vspace{16pt}"
        )
    first.append(
        r"\vfill{\small 제목을 누르면 해당 강의로 이동합니다. 2강부터는 하단 왼쪽의 교재명을 누르면 차례로 돌아옵니다.}"
    )
    return ["\n\n".join(first), first_review(kind)]


def build(folder, fonts, tmp, kind):
    paths = [folder / f"{l.url_path}-{kind}.pdf" for l in LECTURES]
    counts = []
    for n, path in enumerate(paths, 1):
        pages = PdfReader(path).pages
        counts.append(len(pages))
        if n >= 2:
            validate_videos(pages, n, kind)
    assert counts == ([21] + 13 * [6] if kind == "notes" else [6] + 13 * [3])
    offsets = [1]
    for count in counts:
        offsets.append(count + offsets[-1])
    suffix = "강의 노트" if kind == "notes" else "정답과 풀이"
    prefix = "신호 처리 입문"
    doc = tmp / f"{kind}-review.pdf"
    preamble = (
        HEAD.replace("FONTS", str(fonts.resolve()))
        .replace("NUMBER", "01–14")
        .replace("SHORT", suffix)
        .replace("KIND", prefix)
        .replace(r"\bfseries\color{blue}\thepage", r"\bfseries\color{blue}01–14")
    )
    draw_samples(tmp / "samples.pdf")
    problem = compile_pdf((tmp, kind, supplement(kind, offsets, offsets[-1] + 1), preamble, doc))
    if problem:
        raise ValueError(problem)
    writer = PdfWriter()
    writer.add_metadata({"/Title": prefix + " · " + suffix, "/Author": "Signal Processing"})
    extra = PdfReader(doc)
    writer.add_page(extra.pages[0])
    writer.add_outline_item("차례", 0)
    for n, path in enumerate(paths, 1):
        writer.append(path, outline_item=f"{n}강 · {LABELS[n - 1]}", import_outline=False)
    writer.add_page(extra.pages[1])
    writer.add_outline_item(REVIEW[kind], offsets[-1])
    # Read the index row positions from the typeset page. The first lecture
    # already uses the lower left margin for links to its live exercises.
    rows = {}

    def locate(text, cm, tm, font, sz):
        x, y = cm[4] + tm[4], cm[5] + tm[5]
        if 45 < x < 72 and 50 < y < 680:
            rows[text.strip()] = y

    def link(source, rect, target):
        annotation = writer.add_annotation(source, Link(rect=rect, target_page_index=target, fit=Fit.fit()))
        # A local PDF destination must name a page object, not a numeric page index.
        annotation["/Dest"][0] = writer.pages[target].indirect_reference

    extra.pages[0].extract_text(visitor_text=locate)
    for i, page in enumerate(offsets, 1):
        y = rows[f"{i:02}" if i <= 14 else "+"]
        link(0, (51, y - 5, 544, y + 13), page)
    for p in range(offsets[1], len(writer.pages)):
        link(p, (48, 24, 150, 49), 0)
    writer.page_mode = "/UseOutlines"
    target = folder / f"signal-processing-{kind}.pdf"
    writer.write(target)
    reader = PdfReader(target)
    assert len(reader.pages) == offsets[-1] + 1
    assert len(reader.outline) == 16
    for n in range(2, 15):
        validate_videos(reader.pages[offsets[n - 1] : offsets[n]], n, kind)
    for p in reader.pages:
        assert abs(p.mediabox.width - 595.27) < 1 and abs(p.mediabox.height - 841.89) < 1
    for link_ref, page, bookmark in zip(reader.pages[0]["/Annots"], offsets, reader.outline[1:16], strict=True):
        assert link_ref.get_object()["/Dest"][0] == reader.pages[page].indirect_reference
        assert reader.get_destination_page_number(bookmark) == page
    for page in list(reader.pages)[offsets[1] :]:
        assert page["/Annots"][-1].get_object()["/Dest"][0] == reader.pages[0].indirect_reference
    print(target, len(writer.pages), "pages")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--fonts", type=Path, default=ROOT / "tmp/pdfs")
    parser.add_argument("--folder", type=Path, default=ROOT / "output/pdf")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        for k in ("notes", "solutions"):
            build(args.folder, args.fonts, Path(tmp), k)

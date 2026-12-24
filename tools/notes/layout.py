"""Print layout helpers for the Signal Processing workbooks. All dimensions are in pt."""

import math
import re
from pathlib import Path

import matplotlib as mpl
from matplotlib.path import Path as MPath
from matplotlib.textpath import TextPath
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[2]
W, H = A4
L, R, C = 43, W - 43, W / 2
D = R - L
INK, SUB, GRID, PAPER = "#122945", "#47617b", "#c5d2e1", "#f1f6fc"
BLUE, TEAL, ORANGE = "#1d54cc", "#006f68", "#ae4314"
WHITE = "#ffffff"
mpl.rcParams.update({"mathtext.fontset": "stix"})


def register_fonts(directory):
    for bold in (False, True):
        style = "Bold" if bold else "Regular"
        file = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        for name, path in [
            ("en", Path(mpl.get_data_path()) / "fonts" / "ttf" / file),
            ("ko", directory / f"NanumGothic-{style}.ttf"),
        ]:
            pdfmetrics.registerFont(TTFont(name + str(int(bold)), str(path)))


def runs(text, bold):
    for part in re.findall(r"[가-힣]+|[^가-힣]+", text):
        yield ("ko" if "가" <= part[0] <= "힣" else "en") + str(int(bold)), part


def width(s, size, bold=False):
    return sum(pdfmetrics.stringWidth(t, f, size) for f, t in runs(s, bold))


class Book:
    def __init__(self, lecture, suffix, total, site, *, page_labels=None):
        # Keep printed references stable when a supplement is inserted before a lab.
        if page_labels is not None and (len(page_labels) != total or len(set(page_labels)) != total):
            raise ValueError("Each sheet needs a distinct page label")
        self.page_labels = page_labels
        directory = ROOT / "output" / "pdf"
        directory.mkdir(exist_ok=True, parents=True)
        self.cv = Canvas(
            str(directory / f"lecture-{lecture:02d}-{suffix}.pdf"),
            pagesize=A4,
            invariant=1,
            pageCompression=1,
            initialFontName="en0",
        )
        self.label = "Lecture Notes" if suffix == "notes" else "Solutions"
        self.lecture = lecture
        self.cv.setTitle(f"Signal Processing | Lecture {lecture:02d} | {self.label}")
        self.cv.setAuthor("Signal Processing")
        self.total, self.site, self.i = total, site, 0

    def close(self):
        assert self.i == self.total
        self.cv.save()

    def text(self, x, y, s, size=10.8, color=INK, b=False, align="left", limit=None):
        s = str(s)
        w = width(s, size, b)
        if align == "center":
            x -= w / 2
        elif align == "right":
            x -= w
        if x < 25 or x + w > W - 25 or (limit and w > limit):
            raise ValueError(f"page {self.i} overflow {s!r}, {x:.1f} + {w:.1f}, limit {limit}")
        self.cv.setFillColor(HexColor(color))
        for f, t in runs(s, b):
            font = pdfmetrics.getFont(f)
            for ch in t:
                if ord(ch) not in font.face.charWidths:
                    raise ValueError("Missing glyph " + ch + " " + f)
            self.cv.setFont(f, size)
            self.cv.drawString(x, H - y, t)
            x += pdfmetrics.stringWidth(t, f, size)
        return x

    def body(self, y, *lines, x=L, sz=10.8, color=INK, dy=18):
        for i, t in enumerate(lines):
            self.text(x, y + dy * i, t, sz, color, limit=R - x + 1)

    def line(self, x, y, x2, y2, color=GRID, w=0.65, dash=False):
        c = self.cv
        c.setStrokeColor(HexColor(color))
        c.setDash([3, 2] if dash else [])
        c.setLineWidth(w)
        c.line(x, H - y, x2, H - y2)

    def box(self, x, y, w, h, color=PAPER, edge=None, r=5):
        c = self.cv
        c.setFillColor(HexColor(color))
        c.setDash([])
        c.setLineWidth(0.7)
        if edge:
            c.setStrokeColor(HexColor(edge))
        c.roundRect(x, H - y - h, w, h, r, fill=1, stroke=bool(edge))

    def dot(self, x, y, color=BLUE, r=3):
        self.cv.setFillColor(HexColor(color))
        self.cv.circle(x, H - y, r, stroke=0, fill=1)

    def arrow(self, x, y, x2, y2, color=BLUE, w=1.4):
        self.line(x, y, x2, y2, color, w)
        a = math.atan2(y2 - y, x2 - x)
        for b in [a - 0.45, a + 0.45]:
            self.line(x2, y2, x2 - 6 * math.cos(b), y2 - 6 * math.sin(b), color, w)

    def path(self, points, color=BLUE, w=1.35, dashed=False):
        c = self.cv
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(w)
        c.setDash([3, 2] if dashed else [])
        c.setLineJoin(1)
        p = c.beginPath()
        for i, (x, y) in enumerate(points):
            (p.lineTo if i else p.moveTo)(x, H - y)
        c.drawPath(p, stroke=1)

    def math(self, x, y, mathstr, size=16, color=INK, align="center", limit=D):
        """Path-based typesetting keeps stacked fractions and subscripts sharp at print size."""
        path = TextPath((0, 0), "$" + mathstr + "$", size=size)
        bb = path.get_extents()
        if bb.width > limit:
            raise ValueError(f"page {self.i} math overflow {mathstr} {bb.width}")
        x -= bb.x0 + ({"center": 0.5, "left": 0, "right": 1}[align]) * bb.width
        c = self.cv
        c.saveState()
        c.translate(x, H - y - (bb.y0 + bb.y1) / 2)
        c.setFillColor(HexColor(color))
        p = c.beginPath()
        start = prev = None
        for v, kind in path.iter_segments(curves=True, simplify=False):
            if kind == MPath.MOVETO:
                p.moveTo(*v)
                start = v
            elif kind == MPath.LINETO:
                p.lineTo(*v)
            elif kind == MPath.CURVE3:
                a = (prev + 2 * v[:2]) / 3
                b = (v[2:] + 2 * v[:2]) / 3
                p.curveTo(*a, *b, *v[2:])
            elif kind == MPath.CURVE4:
                p.curveTo(*v)
            elif kind == MPath.CLOSEPOLY:
                p.close()
                v = start
            prev = v[-2:]
        c.drawPath(p, fill=1, stroke=0, fillMode=1)
        c.restoreState()

    def link(self, x, y, x2, y2, url):
        self.cv.linkURL(url, (x, H - y2, x2, H - y), relative=0, thickness=0)

    def page(self, title, lead, tag, url=None, *, watch=()):
        if self.i:
            self.cv.showPage()
        if self.page_labels is None:
            number, last = f"{self.i + 1:02d}", f"{self.total:02d}"
        else:
            number, last = self.page_labels[self.i], self.page_labels[-1]
            self.cv.addPageLabel(self.i, prefix=number)  # PDF page indexes start at zero.
        self.i += 1
        dest = f"p{self.i}"
        self.cv.bookmarkPage(dest)
        self.cv.addOutlineEntry(f"{number}   {title}", dest)
        self.path(
            [
                (L + i, 38 + h)
                for i, h in enumerate(
                    [0, 0, 0, 0, 0, -1, -2, 0, 1, 1, 1, -3, -9, -4, 3, 5, 1, 0, 0, 0, -1, -2, -1, 0, 0, 0, 0]
                )
            ],
            BLUE,
            1.65,
        )
        self.text(L + 35, 41, "SIGNAL PROCESSING", 9, BLUE, True)
        self.text(L + 156, 41, f"LECTURE {self.lecture:02d}   /   {self.label.upper()}", 8.1, SUB, True)
        self.text(R, 41, tag, 8.8, TEAL, True, "right")
        self.line(L, 53, R, 53, INK, 1)
        self.text(L, 88, title, 23, INK, True, limit=D)
        self.text(L, 113, lead, 11.3, SUB, limit=D)
        self.line(L, 791, R, 791)
        foot = "Open lab  ↗" if url else "Open lecture  ↗"
        self.text(L, 809, foot, 8.9, BLUE, True)
        self.link(L, 795, L + 94, 818, url or self.site)
        self.text(C, 809, "sigprocessing.streamlit.app", 8.7, SUB, False, "center")
        x = C + 78
        for i, episode in enumerate(watch):
            label = ("Watch " if i == 0 else "") + f"{episode:02d} ↗"
            end = self.text(x, 809, label, 8.9, BLUE, True, limit=R - 54 - x)
            self.link(x - 3, 795, end + 3, 818, f"{self.site}/subtitle?topic={episode:02d}")
            x = end + 8
        self.text(R, 809, f"{number}   /   {last}", 9, INK, True, "right")

    def sub(self, y, title, aside=""):
        self.text(L, y, title, 12.2, BLUE, True)
        if aside:
            self.text(R, y, aside, 9.0, SUB, True, "right")

    def write(self, y, count=2, dy=25, x=L, end=R):
        for i in range(count):
            self.line(x, y + i * dy, end, y + i * dy, "#aebed1", 0.65)

    def fill(self, y, *parts, x=L, sz=11.3):
        """Inline handwriting fields; numbers specify their widths, in points."""
        for t in parts:
            if isinstance(t, str):
                x = self.text(x, y, t, sz, INK, True)
            else:
                self.line(x + 4, y + 3, x + t - 4, y + 3, BLUE, 1)
                x += t
        if x > R + 1:
            raise ValueError(f"fill overflows {parts} at {x:.1f}")

    def eq(self, y, expr, size=17, h=54):
        self.box(L, y, D, h)
        self.math(C, y + h / 2, expr, size, INK, limit=D - 20)

    def table(self, y, rows, weights, dy=32, sz=10):
        assert all(len(row) == len(weights) for row in rows)
        self.box(L, y, D, 26, PAPER, r=2)
        for j, row in enumerate(rows):
            center = y + 13 if not j else y + 26 + (j - 0.5) * dy
            x = L
            for i, cell in enumerate(row):
                w = D * weights[i] / sum(weights)
                if cell is None:
                    self.line(x + 0.16 * w, center + 7, x + 0.84 * w, center + 7, BLUE, 0.9)
                else:
                    self.text(
                        x + w / 2,
                        center + (3 if not j else 3.5),
                        cell,
                        sz if j else 8.8,
                        (INK if j else SUB),
                        i == 0 or not j,
                        "center",
                        w - 6,
                    )
                x += w
            if j:
                self.line(L, center + dy / 2, R, center + dy / 2)
        return y + 26 + (len(rows) - 1) * dy

    def axes(self, x, y, w, h, xx, yy, xt=(), yt=()):
        def u(t):
            return x + w * (t - xx[0]) / (xx[1] - xx[0])

        def v(t):
            return y + h - h * (t - yy[0]) / (yy[1] - yy[0])

        for a in yt:
            self.line(x, v(a), x + w, v(a), GRID, 0.5)
            self.text(x - 8, v(a) + 3, f"{a:g}", 8.6, SUB, False, "right")
        self.line(x, y, x, y + h, SUB, 0.7)
        self.line(x, y + h, x + w, y + h, SUB, 0.7)
        for a in xt:
            self.line(u(a), y + h, u(a), y + h + 3, SUB, 0.7)
            self.text(u(a), y + h + 14, f"{a:g}", 8.6, SUB, False, "center")
        return u, v

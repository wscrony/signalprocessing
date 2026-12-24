"""Regenerate the static assets in ``assets/``.

Run from the repository root:

    python tools/make_assets.py [path/to/a/bold/monospace.ttf]

The app only reads the generated files, so this script (and the font it uses)
is not needed at runtime.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

W, H = 320, 224


def _font(size: int, path: str | None):
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def make_eyechart(font_path: str | None = None) -> Image.Image:
    """An eye-chart style test image: shrinking text rows, a tone ramp and a stripe wedge."""
    im = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(im)
    rows = [
        ("S P", 58),
        ("D S P 1", 36),
        ("SIGNAL 42", 24),
        ("NOISE FILTER 2026", 15),
        ("sampling model radar ecg", 11),
    ]
    y = 6
    for text, size in rows:
        font = _font(size, font_path)
        left, top, right, bottom = d.textbbox((0, 0), text, font=font)
        d.text(((W - (right - left)) / 2 - left, y - top), text, fill=0, font=font)
        y += (bottom - top) + 10

    # Resolution wedge: vertical stripes whose spacing shrinks from left to right.
    x = np.arange(W - 24)
    period = np.linspace(14.0, 2.2, x.size)
    phase = 2.0 * np.pi * np.cumsum(1.0 / period)
    stripes = (np.sin(phase) > 0).astype(np.uint8) * 255
    arr = np.asarray(im).copy()
    arr[H - 24 : H - 8, 12 : W - 12] = stripes[None, :]

    # Tone ramp: a smooth black-to-white gradient (shows noise on flat areas).
    ramp = np.linspace(0.0, 255.0, W - 24).astype(np.uint8)
    arr[H - 50 : H - 34, 12 : W - 12] = ramp[None, :]
    return Image.fromarray(arr, mode="L")


def make_logo() -> str:
    """Site mark: a sinusoid drawn as samples (stems with dots)."""
    n = 9
    xs = [10 + i * 10 for i in range(n)]
    ys = [32 - 20 * np.sin(2 * np.pi * i / (n - 1)) for i in range(n)]
    stems = "".join(
        f'<line x1="{x}" y1="32" x2="{x}" y2="{y:.1f}" stroke="#2f84e6" stroke-width="2.4" stroke-linecap="round"/>'
        f'<circle cx="{x}" cy="{y:.1f}" r="3.4" fill="#2f84e6"/>'
        for x, y in zip(xs, ys)
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 64" width="100" height="64">'
        '<line x1="4" y1="32" x2="96" y2="32" stroke="#8f8f8f" stroke-width="1.2"/>'
        f"{stems}</svg>\n"
    )


def main() -> None:
    font_path = sys.argv[1] if len(sys.argv) > 1 else None
    ASSETS.mkdir(exist_ok=True)
    make_eyechart(font_path).save(ASSETS / "eyechart.png", optimize=False)
    (ASSETS / "logo.svg").write_text(make_logo(), encoding="utf-8")
    print("wrote", ASSETS / "eyechart.png", "and", ASSETS / "logo.svg")


if __name__ == "__main__":
    main()

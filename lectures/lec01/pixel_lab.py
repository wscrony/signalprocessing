"""Track one pixel from the original image through blur and additive noise."""

import numpy as np
import streamlit as st

from lectures.lec01.common import lab_diagram
from sp import ui

_WEIGHTS = np.outer([1, 2, 1], [1, 2, 1])


def _patches(f: np.ndarray) -> np.ndarray:
    """Index [m, n] returns the 3 × 3 neighbourhood centred there, wrapping the edges."""
    return np.lib.stride_tricks.sliding_window_view(np.pad(f, 1, mode="wrap"), (3, 3))


def images() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return the original, blurred, additive noise and measured 8 × 8 images."""
    m, n = np.indices((8, 8))

    def wave(index):
        # These phases are exact quarter turns, so the samples are all −1, 0 or 1.
        return np.rint(np.cos(2 * np.pi * 2 * index / 8)).astype(int)

    f = 0.5 + 0.5 * (0.60 * wave(n) + 0.20 * wave(m) + 0.20 * wave(m + n))
    b = (_patches(f) * _WEIGHTS).sum(axis=(-2, -1)) / _WEIGHTS.sum()
    w = 0.01 * wave(n)
    return f, b, w, b + w


_STYLE = """
<style>
.l1-pixels {container-type:inline-size;font-variant-numeric:tabular-nums;word-break:keep-all}
.l1-pixels .maps {
  display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(.3rem,2cqw,1.6rem);
  max-width:49rem;margin:auto;text-align:center
}
.l1-pixels .map-label {
  display:flex;flex-wrap:wrap;gap:.15rem .6rem;align-items:baseline;justify-content:center;
  font-size:.94rem;font-weight:600
}
.l1-pixels b {color:var(--blue)}
.l1-pixels .map-label b {font-size:1.13rem}
.l1-pixels svg {display:block;width:100%;max-width:14rem;margin:.25rem auto}
.l1-pixels .detail {
  display:grid;grid-template-columns:1fr 1fr;gap:1.25rem;align-items:center;margin-top:.7rem;
  padding-top:.8rem;border-top:1px solid var(--sp-rule);font-size:.93rem;line-height:1.55
}
.l1-pixels table {width:100%;border-collapse:separate;border-spacing:3px;table-layout:fixed}
.l1-pixels :is(th,td) {text-align:center;padding:.22rem 0;border:none;border-radius:.32rem}
.l1-pixels th {font-size:.84rem;font-weight:500;color:var(--muted)}
.l1-pixels th:first-child {width:13%}
.l1-pixels th:last-child {width:15%}
.l1-pixels td {font-weight:600}
.l1-pixels td:last-child {background:var(--tint);color:var(--blue)}
.l1-pixels td.picked {box-shadow:inset 0 0 0 3px #2460e5}
.l1-pixels .math {font-weight:600;font-size:1.02rem;margin:.25rem 0}
.l1-pixels .math + div {margin-top:.65rem}
.l1-pixels .note {font-size:.85rem;color:var(--muted);margin-top:.35rem}
@container (max-width: 680px) {
  .l1-pixels .detail {grid-template-columns:100%;gap:.75rem}
}
@container (max-width: 410px) {
  .l1-pixels .map-label {flex-direction:column;align-items:center;font-size:.82rem}
  .l1-pixels .map-label b {font-size:1rem}
  .l1-pixels :is(td,th) {font-size:clamp(.75rem,4cqw,.92rem)}
  .l1-pixels .math {font-size:.92rem}
}
</style>
"""


def _grid(label: str, image: np.ndarray, m: int, n: int, *, source: bool = False) -> str:
    axes = "".join(f'<text x="{i + 0.5}" y="-.23">{i}</text><text x="-.47" y="{i + 0.68}">{i}</text>' for i in range(8))
    pixels = []
    for (r, c), value in np.ndenumerate(image):
        pixels.append(
            f'<rect x="{c}" y="{r}" width="1" height="1" fill="hsl(0,0%,{100 * value:g}%)" '
            f'stroke="#7791ae" stroke-width=".025"><title>[{r}, {c}] = {value:.3f}</title></rect>'
        )
        if source and (r - m) % 8 in (7, 0, 1) and (c - n) % 8 in (7, 0, 1):
            pixels.append(
                f'<rect x="{c + 0.05}" y="{r + 0.05}" width=".9" height=".9" fill="none" '
                'stroke="#ffab28" stroke-width=".09"/>'
            )
    return f"""
      <div>
        <div class="map-label">{label} <b>{image[m, n]:.3f}</b></div>
        <svg viewBox="-.9 -.9 9 9" role="img" aria-label="{label} 8행 8열, 선택한 [{m}, {n}]의 밝기 {image[m, n]:.3f}">
          <g font-size=".54" text-anchor="middle" fill="var(--muted)">{axes}</g>
          {"".join(pixels)}
          <rect x="{n + 0.1}" y="{m + 0.1}" width=".8" height=".8" fill="none" stroke="white" stroke-width=".23"/>
          <rect x="{n + 0.1}" y="{m + 0.1}" width=".8" height=".8" fill="none" stroke="#2460e5" stroke-width=".15"/>
        </svg>
      </div>
    """


def _calculation(f, b, w, g, m, n) -> str:
    patch = _patches(f)[m, n]
    totals = (patch * _WEIGHTS).sum(axis=1)
    columns = "".join(f'<th scope="col">n={j % 8}</th>' for j in range(n - 1, n + 2))
    rows = []
    for i, row in enumerate(patch):
        cells = []
        for j, value in enumerate(row):
            ink = "#101828" if value >= 0.5 else "#fff"
            selected = ' class="picked"' if i == j == 1 else ""
            cells.append(
                f'<td{selected} style="background:hsl(0,0%,{100 * value:g}%);color:{ink}">'
                f"{value:.1f} × {_WEIGHTS[i, j]}</td>"
            )
        rows.append(f'<tr><th scope="row">m={(m + i - 1) % 8}</th>{"".join(cells)}<td>{totals[i]:.1f}</td></tr>')
    addition = " + ".join(f"{x:.1f}" for x in totals)
    noise = w[m, n]
    signed = f"{noise:+.3f}".replace("-", "−") if noise else "0.000"
    sign = "−" if noise < 0 else "+"
    return f"""
      <div class="detail">
        <div>
          <strong>원본 f[{m}, {n}] 주변 9칸</strong> · 밝기 × 횟수
          <table aria-label="선택한 Pixel 주변의 원본 밝기와 각 밝기를 더하는 횟수">
            <thead><tr><th></th>{columns}<th scope="col">행 합</th></tr></thead>
            <tbody>{"".join(rows)}</tbody>
          </table>
          <div class="note">끝을 넘어가면 반대쪽으로 이어집니다. 0번 바로 앞은 7번입니다.</div>
        </div>
        <div aria-live="polite">
          <div><strong>① Blur</strong>　가운데는 4번, 상하좌우는 2번씩, 대각선은 1번씩 더합니다.
            총 16번 더하므로 16으로 나눕니다.</div>
          <div class="math">({addition}) ÷ 16 = <b>{b[m, n]:.3f}</b></div>
          <div><strong>② Noise</strong>　같은 칸에 w[{m}, {n}] = <b>{signed}</b>을 더합니다.</div>
          <div class="math">g[{m}, {n}] = {b[m, n]:.3f} {sign} {abs(noise):.3f} = <b>{g[m, n]:.3f}</b></div>
        </div>
      </div>
    """


@st.fragment
def render() -> None:
    with ui.sim("원본에서 관측까지 한 Pixel 따라가기", "pixels"):
        row, col = st.columns(2)
        m = row.slider("행 m · 위에서 아래로 ↓", 0, 7, 4, key="pixel_m", persist_state="session")
        n = col.slider("열 n · 왼쪽에서 오른쪽으로 →", 0, 7, 4, key="pixel_n", persist_state="session")
        f, b, w, g = images()
        lab_diagram(
            f"""{_STYLE}
            <div class="l1-pixels">
              <div class="maps">
                {_grid("원본 f", f, m, n, source=True)}
                {_grid("Blur 후 b", b, m, n)}
                {_grid("관측 g", g, m, n)}
              </div>
              {_calculation(f, b, w, g, m, n)}
            </div>"""
        )
        st.caption(
            "파란 테두리는 선택한 칸, 주황 테두리는 함께 섞는 이웃입니다. "
            "이 실험의 Noise는 열마다 +0.010, 0, −0.010, 0을 반복합니다. 열 n을 4에서 6으로 옮겨 보세요."
        )

"""Lecture 1, section 1: what a signal is."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lectures.lec01 import checkpoint
from sp import quiz, signals, theme, ui

ORANGE_RGB = np.array([0.957, 0.447, 0.188])
GALLERY = ["강물 온도", "소리", "ECG", "Sunspot 수", "Image", "Movie"]
_GALLERY_NAMES = {"ECG": "심전도", "Sunspot 수": "태양 흑점", "Image": "사진", "Movie": "동영상"}


def _facts(variable: str, value: str, dim: str, notation: str) -> None:
    st.markdown(
        "| 독립 변수 | 값 (종속 변수) | 차원 | 표기 |\n|---|---|---|---|\n"
        f"| {variable} | {value} | {dim} | {notation} |"
    )


# --------------------------------------------------------------------------
# Gallery
# --------------------------------------------------------------------------
def _select_river_sample(index: int) -> None:
    st.session_state["river_index"] = index


def _river() -> None:
    days, temp = signals.river_temperature()
    hours = (days * 24).round(2)
    examples = {60: ("A", theme.OUT), 120: ("B", theme.AUX)}
    st.markdown("**River Temperature**　·　A를 읽은 뒤 B를 눌러 노트 2쪽의 시각과 온도를 골라 보세요.")
    with st.container(horizontal=True, vertical_alignment="bottom", gap="small"):
        n = st.number_input(
            "Sample Index n", 0, len(temp) - 1, 60, step=1, key="river_index", width=145, persist_state="session"
        )
        with st.container(horizontal=True, width="content", gap="small"):
            for i, (label, _) in examples.items():
                st.button(
                    f"{label} · x[{i}]",
                    key=f"river_{label}",
                    on_click=_select_river_sample,
                    args=(i,),
                    type="primary" if i == n else "secondary",
                )
    if n == 120:
        checkpoint.ask(2)
    locked = not checkpoint.solved(2)
    if locked and n == 120:
        reading = "<span>120 × 0.25 h = ? h</span><span>Day ? · ??:??</span><strong>x[120] = ? °C</strong>"
    else:
        day, minutes = divmod(round(hours[n] * 60), 1440)
        clock = f"Day {day + 1} · {minutes // 60:02d}:{minutes % 60:02d}"
        reading = (
            f"<span>{n} × 0.25 h = {hours[n]:g} h</span><span>{clock}</span><strong>x[{n}] = {temp[n]:.2f} °C</strong>"
        )
    st.html(f'<div class="river-reading" aria-live="polite">{reading}</div>')

    # Omit the hidden sample from the chart data, including its hover target.
    indices = np.arange(len(temp))
    visible = indices[indices != 120] if locked else indices
    fig = theme.figure(height=330, xtitle="Elapsed Time (h)", ytitle="Temperature (°C)", legend=False, hover="closest")
    theme.line(fig, hours[visible], temp[visible], "River Temperature", theme.SIG, customdata=visible)
    fig.update_traces(hovertemplate="n = %{customdata} · %{x} h<br>x[%{customdata}] = %{y:.2f} °C<extra></extra>")
    fig.update_xaxes(dtick=24, range=[0, 120])
    fig.update_yaxes(range=[8, 20])
    if not locked or n != 120:
        fig.add_vline(x=hours[n], line=dict(color=theme.REF, width=1.5, dash="dot"), layer="below")
    if n not in examples:
        theme.dots(fig, [hours[n]], [temp[n]], f"x[{n}]", theme.SIG, size=12)
    for i, (label, color) in examples.items():
        if locked and i == 120:
            fig.add_annotation(
                x=1,
                y=0,
                xref="paper",
                yref="paper",
                showarrow=False,
                xanchor="right",
                yanchor="bottom",
                text="<b>B　x[120] = ? °C</b>",
                font=dict(size=14),
                bgcolor=theme.SURFACE,
                bordercolor=color,
                borderpad=4,
            )
            continue
        theme.dots(fig, [hours[i]], [temp[i]], label, color, size=14 if n == i else 10)
        fig.add_annotation(
            x=hours[i],
            y=temp[i],
            text=f"<b>{label}　x[{i}] ≈ {temp[i]:.2f} °C</b>",
            ax=44,
            ay=-32 if label == "A" else 82,
            arrowcolor=color,
            arrowhead=0,
            arrowwidth=1.5,
            bgcolor=theme.SURFACE,
            bordercolor=color,
            borderpad=4,
            font=dict(size=14),
            standoff=6,
        )
    fig.update_traces(hoverinfo="skip", hovertemplate=None, selector=dict(mode="markers"))

    def table():
        data = pd.DataFrame({"n": indices, "Time (h)": hours, "x[n] (°C)": temp.round(2)})
        if locked:
            data.loc[120, ["Time (h)", "x[n] (°C)"]] = np.nan
        return data

    theme.show(fig, "gal_river", table=table)
    st.caption("15분마다 한 번씩 기록합니다. n × 0.25로 시각을 구하고, x[n]에는 그때 기록된 온도를 적으세요.")
    _facts("시간 $t$", "온도 (°C)", "1차원", "$x(t)$ → $x[n]$")
    st.markdown(
        "오후에 수온이 올라가고 새벽에 내려가는 **하루 주기**가 보입니다. "
        "하루 간격으로 같은 시각의 수온을 비교하면 며칠에 걸친 날씨 변화도 엿볼 수 있습니다."
    )
    ui.data_note("하루 주기와 날씨 변화에 작은 측정 잡음을 더한 모의 데이터입니다.")


def _sound() -> None:
    names = {"A3 (220 Hz)": 220.0, "C4 (262 Hz)": 261.63, "E4 (330 Hz)": 329.63, "A4 (440 Hz)": 440.0}
    choice = st.segmented_control(
        "음 높이", list(names), default="A3 (220 Hz)", key="gal_sound_note", required=True, persist_state="session"
    )
    freq = names[choice]
    fs = 8000
    t, x = signals.note(freq, 1.2, fs)
    n_show = int(0.04 * fs)
    fig = theme.figure(height=300, xtitle="시간 t (ms)", ytitle="음압 (정규화)", legend=False)
    theme.line(fig, t[:n_show] * 1000, x[:n_show], "소리", theme.SIG, fmt=".3f")
    period_ms = 1000.0 / freq
    theme.band(fig, 10.0, 10.0 + period_ms, color=theme.OUT, opacity=0.16)
    fig.add_annotation(
        x=10.0 + period_ms / 2,
        y=1.0,
        yref="paper",
        yanchor="bottom",
        showarrow=False,
        text=f"한 주기 {period_ms:.2f} ms",
        font=dict(size=12),
    )
    theme.show(fig, "gal_sound")
    st.audio(signals.wav_bytes(x, fs), format="audio/wav")
    _facts("시간 $t$", "음압", "1차원", "$x(t)$")
    st.markdown(
        "고막이 느끼는 공기 압력의 변화가 소리 신호입니다. 그림은 처음 40 ms만 확대한 것으로, 같은 모양이 "
        f"**{period_ms:.2f} ms**마다 반복됩니다 (1초에 {freq:.0f}번). 음 높이를 바꾸면 반복 간격이 달라지는 것을 "
        "눈과 귀로 함께 확인해 보세요."
    )
    ui.data_note("합성 데이터: 기본음과 배음 몇 개를 더해 만든 현악기 비슷한 소리입니다. 재생 전 음량을 확인하세요.")


def _ecg() -> None:
    bpm = st.slider("심박수 (bpm)", 50, 110, 70, 5, key="gal_ecg_bpm", persist_state="session")
    t, s, beats = signals.ecg(duration=4.0, bpm=bpm)
    fig = theme.figure(height=320, xtitle="시간 t (s)", ytitle="전압 (mV)", legend=False)
    theme.line(fig, t, s, "ECG", theme.SIG, unit="mV")
    b0 = beats[0]
    for label, dx, y in (("P", -0.18, 0.2), ("R", 0.0, 1.08), ("T", 0.24, 0.37)):
        fig.add_annotation(x=b0 + dx, y=y, text=label, showarrow=False, font=dict(size=13))
    theme.show(fig, "gal_ecg")
    _facts("시간 $t$", "전압 (mV)", "1차원", "$x(t)$")
    st.markdown(
        "심전도(ECG)는 심장의 전기 활동을 피부에서 측정한 기록입니다. 이 파형에는 한 박동마다 작은 P파, "
        "뾰족한 R파가 있는 QRS군, 완만한 T파가 차례로 나타납니다. "
        f"심박수가 분당 {bpm}회일 때 두 R파 사이의 간격은 **{60 / bpm:.2f}초**입니다."
    )
    ui.data_note("가우스 함수 5개(P, Q, R, S, T)를 더해 한 박동의 모양을 만든 모의 데이터입니다.")


def _sunspots() -> None:
    years, counts = signals.sunspots()
    lo, hi = st.slider(
        "표시할 연도", int(years[0]), int(years[-1]), (1900, 2008), key="gal_sun_range", persist_state="session"
    )
    sel = (years >= lo) & (years <= hi)
    fig = theme.figure(height=320, xtitle="연도 n", ytitle="연평균 흑점 수", legend=False, hover="closest")
    theme.stems(fig, years[sel], counts[sel], "흑점 수", theme.SIG, fmt=".1f", size=6)
    theme.show(fig, "gal_sun", table=lambda: pd.DataFrame({"연도": years[sel], "흑점 수": counts[sel]}))
    _facts("연도 $n$ (정수)", "흑점 수", "1차원", "$x[n]$")
    st.markdown(
        "이 자료는 태양의 흑점 수를 해마다 한 값으로 나타낸 **이산 시간 신호**입니다. "
        "큰 봉우리 사이의 연도 차이를 세어 보세요. 대략 11년이 나옵니다. "
        "정보 추출 실험에서는 이 주기를 계산으로 구해 봅니다."
    )
    ui.data_note("1700~2008년의 연평균 흑점 수 관측 자료입니다 (NOAA National Geophysical Data Center, public domain).")


def _image() -> None:
    img = signals.eyechart()
    h, w = img.shape
    m = st.slider("가로줄 번호 m", 0, h - 1, 38, key="gal_img_row", persist_state="session")
    rgb = np.repeat(img[:, :, None], 3, axis=2)
    rgb[max(m - 1, 0) : m + 1, :, :] = ORANGE_RGB
    left, right = st.columns([1, 1.25], vertical_alignment="center")
    left.image(rgb, width="stretch", caption=f"f[m, n] 전체 ({h} × {w} 픽셀). 주황색 선이 m = {m}번 줄")
    with right:
        fig = theme.figure(height=280, xtitle="세로줄 번호 n", ytitle=f"밝기 f[{m}, n]", legend=False)
        theme.line(fig, np.arange(w), img[m], "밝기", theme.SIG, fmt=".2f", shape="hv")
        fig.update_yaxes(range=[-0.06, 1.1])
        theme.show(fig, "gal_img_row_plot")
    _facts("위치 $(m, n)$", "밝기 (0 = 검정, 1 = 흰색)", "2차원", "$f[m, n]$")
    st.markdown(
        "가로줄을 옮겨 보세요. 검은 글자를 지날 때마다 밝기가 0으로 떨어집니다. "
        "사진 전체는 2차원이지만 **한 줄만 고정하면** 가로 위치에 따라 밝기가 변하는 1차원 신호입니다."
    )
    with st.expander("사진의 한 부분을 숫자로 보기", icon=":material/grid_on:"):
        r0, c0 = 14, 106
        patch = np.round(img[r0 : r0 + 10, c0 : c0 + 16] * 255).astype(int)
        fig = go.Figure(
            go.Heatmap(
                z=patch,
                x=np.arange(c0, c0 + 16),
                y=np.arange(r0, r0 + 10),
                colorscale=theme.GREYS,
                zmin=0,
                zmax=255,
                texttemplate="%{z}",
                showscale=False,
                xgap=1,
                ygap=1,
                hovertemplate="f[%{y}, %{x}] = %{z}<extra></extra>",
            )
        )
        fig.update_layout(height=330, margin=dict(l=8, r=8, t=10, b=8), dragmode=False)
        fig.update_yaxes(autorange="reversed", title_text="m", dtick=1)
        fig.update_xaxes(title_text="n", dtick=2)
        theme.show(fig, "gal_img_patch")
        st.caption("첫 줄의 글자 S 윗부분 (10 × 16 픽셀). 저장된 것은 0(검정)에서 255(흰색) 사이의 정수 배열입니다.")
    ui.data_note("점점 작아지는 글자와 줄무늬, 밝기가 서서히 변하는 띠를 넣은 모의 시력 검사표입니다.")


def _movie() -> None:
    mv = signals.movie()
    frames, h, w = mv.shape
    c1, c2, c3 = st.columns(3)
    k = c1.slider("프레임 번호 k (시간)", 0, frames - 1, 8, key="gal_mv_k", persist_state="session")
    m0 = c2.slider("픽셀 위치 m (세로)", 0, h - 1, 24, key="gal_mv_m", persist_state="session")
    n0 = c3.slider("픽셀 위치 n (가로)", 0, w - 1, 52, key="gal_mv_n", persist_state="session")
    scale = 6
    big = np.kron(mv[k], np.ones((scale, scale)))
    rgb = np.repeat(big[:, :, None], 3, axis=2)
    y0, x0 = m0 * scale, n0 * scale
    y_lo, y_hi = max(y0 - 2, 0), min(y0 + scale + 2, h * scale)
    x_lo, x_hi = max(x0 - 2, 0), min(x0 + scale + 2, w * scale)
    rgb[y_lo:y_hi, x_lo:x_hi] = ORANGE_RGB
    rgb[y0 : y0 + scale, x0 : x0 + scale] = big[y0 : y0 + scale, x0 : x0 + scale, None]
    left, right = st.columns([1, 1.25], vertical_alignment="center")
    left.image(rgb, width="stretch", caption=f"프레임 k = {k}. 주황색 테두리가 픽셀 ({m0}, {n0})")
    with right:
        fig = theme.figure(height=280, xtitle="프레임 번호 k (시간)", ytitle=f"밝기 f[{m0}, {n0}, k]", legend=False)
        theme.line(fig, np.arange(frames), mv[:, m0, n0], "밝기", theme.SIG, fmt=".2f")
        theme.dots(fig, [k], [mv[k, m0, n0]], "현재 프레임", theme.OUT, size=11, fmt=".2f")
        fig.update_yaxes(range=[-0.05, 1.08])
        theme.show(fig, "gal_mv_plot")
    _facts("위치 $(m, n)$와 시간 $k$", "밝기", "3차원", "$f[m, n, k]$")
    st.markdown(
        "동영상에서 **한 픽셀의 위치를 고정**하면 시간에 따른 밝기 변화만 남아 1차원 신호가 됩니다. "
        "프레임을 넘겨 보세요. 밝은 점이 선택한 픽셀 위를 지날 때 그래프에 봉우리가 생깁니다."
    )
    ui.data_note("밝은 점이 원을 그리며 도는 48프레임의 모의 영상입니다(48 × 64 픽셀).")


_RENDERERS = {
    "강물 온도": _river,
    "소리": _sound,
    "ECG": _ecg,
    "Sunspot 수": _sunspots,
    "Image": _image,
    "Movie": _movie,
}


@st.fragment
def _gallery() -> None:
    with ui.sim("여섯 가지 신호에서 독립 변수 찾기", "gallery"):
        choice = st.segmented_control(
            "신호 선택",
            GALLERY,
            default=GALLERY[0],
            format_func=lambda label: _GALLERY_NAMES.get(label, label),
            key="gal_choice",
            required=True,
            persist_state="session",
            label_visibility="collapsed",
        )
        _RENDERERS[choice]()


# --------------------------------------------------------------------------
# Sampling
# --------------------------------------------------------------------------
def _analog(t):
    return np.sin(2 * np.pi * 1.0 * t) + 0.5 * np.sin(2 * np.pi * 3.0 * t + 0.6)


def _alias_4hz(t):
    """A 1 Hz alternative. At t=n/4 the two small waves differ in phase by 2πn."""
    return np.sin(2 * np.pi * t) + 0.5 * np.sin(0.6 - 2 * np.pi * t)


def _set_sample_rate(rate: int):
    st.session_state["smp_fs"] = rate


# Compute the two waveforms independently on the same grid.
# Playback and seeking stay in the browser, with no server round trips.
_SAMPLER = """
<style>
#smp_plot {
  --curve: light-dark(#245be1, #83b2ff);
  --sample: light-dark(#ed723e, #ffa172);
  --alias: light-dark(#078147, #54df91);
  --join: light-dark(#686f7c, #bec7d5);
  --paper: light-dark(#f6f9fd, #20252f);
  background: var(--paper); border-radius: 14px; padding: 16px;
  font-variant-numeric: tabular-nums; word-break: keep-all; container-type: inline-size;
}
#smp_plot .keys, #smp_plot .readings, #smp_plot .playback {
  display: flex; gap: 8px 20px; align-items: center; flex-wrap: wrap;
}
#smp_plot .keys { font-size: .83rem; color: var(--sp-ink-2); font-weight: 500; }
#smp_plot .keys span::before {
  content: ''; display: inline-block; width: 18px; border-top: 3px solid var(--curve);
  vertical-align: middle; margin: 0 7px 2px 0;
}
#smp_plot .keys .sample::before {
  width: 9px; height: 9px; border: none; background: var(--sample); border-radius: 50%;
}
#smp_plot [hidden] { display:none !important; }
#smp_plot .keys .alias::before { border-top-color: var(--alias); }
#smp_plot .readings .alias span { color:var(--alias); }
#smp_plot .keys .join::before { border-top: 2px dashed var(--join); }
#smp_plot .graph { cursor: crosshair; touch-action: pan-y; }
#smp_plot svg { width: 100%; height: 218px; display: block; }
#smp_plot text { fill: var(--sp-ink-2); font-size: 12px; }
#smp_plot .readings {
  justify-content: space-around; border-top: 1px solid var(--sp-rule); padding-top: 12px;
  margin: 0 0 14px; line-height: 1.5; font-weight: 600; font-size: .98rem;
}
#smp_plot .readings small { color: var(--sp-ink-2); font-size: .8rem; font-weight: 500; margin-right: 8px; }
#smp_plot .playback button {
  font: inherit; font-size: .86rem; font-weight: 600; color: white; cursor: pointer;
  border: 0; border-radius: 9px; background: #245be1; min-width: 94px; min-height: 38px;
}
#smp_plot .playback button:hover { background: #1649c9; }
#smp_plot .playback button::before {
  content: ''; display: inline-block; border: 5px solid transparent;
  border-left: 8px solid currentColor; margin-right: 4px;
}
#smp_plot .playback button.running::before {
  height: 10px; width: 8px; border: solid currentColor; border-width: 0 3px; margin-right: 7px;
}
#smp_plot .playback input {
  flex: 1; min-width: 50px; accent-color: var(--curve); height: 32px; cursor: pointer;
}
#smp_plot .playback :focus-visible { outline: 2px solid var(--curve); outline-offset: 3px; }
@container (max-width: 510px) {
  #smp_plot .readings { justify-content: space-between; font-size: .88rem; gap: 6px; }
  #smp_plot .readings small { display: block; font-size: .76rem; }
  #smp_plot .keys, #smp_plot .playback { column-gap: 12px; }
}
</style>
<div id="smp_plot">
  <div class="keys">
    <span>연속 신호 x(t)</span><span class="sample">표본 x[n]</span>
    <span class="alias" hidden>비교 신호 g(t) · 1 Hz</span>
    <span class="join" hidden>직선 보조선</span>
  </div>
  <div class="graph" role="img" aria-label="2초 동안의 연속 신호와 일정한 간격으로 읽은 표본"></div>
  <div class="readings">
    <div><small>표본 번호</small><span></span></div>
    <div><small>시각 t</small><span></span></div>
    <div><small>표본값 x[n]</small><span></span></div>
    <div class="alias" hidden><small>초록 곡선 g[n]</small><span></span></div>
  </div>
  <div class="playback">
    <button type="button">재생</button>
    <input type="range" min="0" step="1" aria-label="표본 번호 선택">
  </div>
</div>
<script>
(() => {
  const {curve, samples, fs, connect, comparison} = __SIGNAL_DATA__;
  const panel = document.getElementById("smp_plot");
  if (!panel) return;
  const graph = panel.querySelector(".graph");
  const play = panel.querySelector("button");
  const scrub = panel.querySelector("input");
  const [index, time, value, other] = panel.querySelectorAll(".readings span");
  const last = samples.length - 1, left = 29, right = 18;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  panel.querySelector(".join").hidden = !connect;
  panel.querySelectorAll(".alias").forEach(el => el.hidden = !comparison);
  if (comparison) graph.setAttribute("aria-label", "4 Hz에서 파란 곡선과 초록 곡선이 주황색 표본 9개를 모두 통과합니다.");
  scrub.max = last;
  let n = last, timer = null;
  function select(i) {
    n = i;
    scrub.value = i;
    index.textContent = "n = " + i;
    time.textContent = (i / fs).toFixed(3) + " 초";
    value.textContent = samples[i].toFixed(3);
    if (comparison) other.textContent = comparison.samples[i].toFixed(3);
    scrub.setAttribute("aria-valuetext", i + "번, " + time.textContent + ", 값 " + value.textContent);
    graph.querySelectorAll(".stem").forEach((g, j) => {
      g.setAttribute("opacity", j > i ? 0.2 : 1);
      g.lastElementChild.setAttribute("opacity", j === i ? 1 : 0);
    });
  }
  function draw() {
    const w = graph.clientWidth, width = w - left - right;
    if (width <= 0) return;
    const x = t => left + width * t;
    const y = v => 99 - 56 * v;
    const points = data => data.map((v,i) => x(i / (data.length - 1)) + "," + y(v)).join(" ");
    const radius = Math.max(1.5, Math.min(4.6, width / last * .36));
    function element(parent, name, attributes, label) {
      const node = document.createElementNS("http://www.w3.org/2000/svg", name);
      for (const [k, v] of Object.entries(attributes)) node.setAttribute(k, v);
      if (label != null) node.textContent = label;
      parent.appendChild(node);
      return node;
    }
    graph.replaceChildren();
    const svg = element(graph, "svg", {viewBox: `0 0 ${w} 218`, "aria-hidden": true});
    for (const v of [1, 0, -1]) {
      element(svg, "path", {d: `M${left} ${y(v)}h${width}`, stroke: `var(--sp-rule${v ? "" : "-strong"})`});
      element(svg, "text", {x: left-9, y: y(v)+4, "text-anchor": "end"}, v);
    }
    for (let k=0; k<=4; k++) {
      element(svg, "path", {d: `M${x(k/4)} 11v176`, stroke: "var(--sp-rule)", "stroke-dasharray": "3 4"});
      element(svg, "text", {x: x(k/4), y: 204, "text-anchor": "middle"}, k/2 + "초");
    }
    element(svg, "polyline", {points: points(curve), fill: "none", stroke: "var(--curve)", "stroke-width": 2.5});
    if (comparison) {
      element(svg, "polyline", {
        points: points(comparison.curve), fill: "none", stroke: "var(--alias)", "stroke-width": 2.5
      });
    }
    if (connect) {
      element(svg, "polyline", {
        points: points(samples), fill: "none", stroke: "var(--join)", "stroke-width": 2, "stroke-dasharray": "5 4"
      });
    }
    samples.forEach((v,i) => {
      const stem = element(svg, "g", {
        class: "stem", transform: `translate(${x(i/last)} ${y(v)})`, fill: "var(--sample)"
      });
      element(stem, "path", {d: `M0 0V${y(0)-y(v)}`, stroke: "var(--sample)", "stroke-width": 1.5, opacity: .72});
      element(stem, "circle", {r: radius, stroke: "var(--paper)"});
      const halo = element(stem, "g", {});
      element(halo, "circle", {r: 12, opacity: .22});
      element(halo, "circle", {r: 6, stroke: "var(--paper)", "stroke-width": 2});
    });
    select(n);
  }
  function stop() {
    clearInterval(timer);
    timer = null;
    play.textContent = n === last ? "재생" : "계속";
    play.classList.remove("running");
  }
  play.onclick = () => {
    if (timer !== null) return stop();
    if (n === last) select(0);
    play.classList.add("running");
    play.textContent = "일시정지";
    timer = setInterval(() => {
      if (!panel.isConnected) return stop();
      select(n + 1);
      if (n === last) stop();
    }, Math.max(reduced.matches ? 400 : 100, 4000 / fs));
  };
  scrub.oninput = () => { select(+scrub.value); stop(); };
  graph.onpointerdown = e => {
    const box = graph.getBoundingClientRect();
    const fraction = (e.clientX - box.left - left) / (box.width - left - right);
    select(Math.max(0, Math.min(last, Math.round(fraction * last))));
    stop();
  };
  new ResizeObserver(draw).observe(graph);
})();
</script>
"""


@st.fragment
def _sampling() -> None:
    with ui.sim("파란 곡선에서 값을 하나씩 읽어 보세요", "sampling"):
        c1, c2 = st.columns([2, 1], vertical_alignment="bottom")
        fs = c1.slider("초당 표본 수 $f_s$ (Hz)", 2, 40, 12, key="smp_fs", persist_state="session")
        connect = c2.toggle("표본을 직선으로 잇기", value=False, key="smp_connect", persist_state="session")
        st.button(
            "12 Hz로 돌아가기" if fs == 4 else "4 Hz로 비교하기", key="smp_compare",
            on_click=_set_sample_rate, args=(12 if fs == 4 else 4,),
        )
        n = np.arange(2 * fs + 1)
        ts = n / fs
        samples = _analog(ts)
        grid = np.linspace(0, 2, 801)
        data = {
            "curve": _analog(grid).round(6).tolist(),
            "samples": samples.tolist(),
            "fs": fs,
            "connect": connect,
        }
        columns = {"n": n, "t = n·Ts (초)": ts.round(4), "x[n]": samples.round(4)}
        if fs == 4:
            other = _alias_4hz(ts)
            data["comparison"] = {"curve": _alias_4hz(grid).round(6).tolist(), "samples": other.tolist()}
            columns["초록 g[n]"] = other.round(4)
            columns["절대 차이"] = np.abs(samples - other).round(8)
        st.html(_SAMPLER.replace("__SIGNAL_DATA__", json.dumps(data)), unsafe_allow_javascript=True)
        st.caption(
            f"재생하면 {1000 / fs:.1f} ms 간격으로 값을 읽는 과정을 느리게 보여 줍니다. "
            "그래프를 누르거나 재생 막대를 움직여 원하는 표본을 확인하세요."
        )
        if fs == 4:
            st.info(
                "파란 곡선에는 1 Hz와 3 Hz가 섞여 있습니다. 초록 곡선에는 1 Hz만 있습니다. "
                "0.25초마다 읽으면 0초부터 2초까지 **주황색 점 9개**에서 두 값이 모두 같습니다. "
                f"두 점 사이인 0.375초에는 파란 값이 **{_analog(0.375):.3f}**, "
                f"초록 값이 **{_alias_4hz(0.375):.3f}**입니다. 이때는 측정하지 않았습니다."
            )
        table = st.expander("표로 보기", key="smp_plot__table", on_change="rerun", icon=":material/table_rows:")
        if table.open:
            with table:
                st.dataframe(
                    pd.DataFrame(columns),
                    hide_index=True,
                    height=280,
                )
                st.caption(
                    f"0초부터 2초 직전까지 기록하면 {2 * fs}개입니다. "
                    f"그래프와 표에는 비교를 위해 2초 지점까지 넣어 {n.size}개가 보입니다."
                )
    ui.try_it(
        [
            "파란 곡선에는 1초에 한 번 반복되는 큰 물결(1 Hz)과 세 번 반복되는 작은 물결(3 Hz)이 겹쳐 있습니다.",
            "**4 Hz로 비교하기**를 누르거나 슬라이더를 4 Hz에 맞추세요. 초록 곡선이 나타납니다.",
            "0.25초와 0.5초의 점을 눌러 두 값을 비교하세요. 그 사이에서도 두 곡선이 같나요?",
            "표로 보기에서 아홉 줄을 확인하세요. 표만 받은 사람은 어느 곡선을 기록했는지 알 수 있을까요?",
        ],
        key="sampling",
    )
    if fs == 4:
        ui.later(
            "4 Hz에서 두 곡선 모두 주황색 점을 지납니다. 기록한 숫자만으로는 3 Hz 성분이 있었는지 구별할 수 없습니다. "
            "이런 현상을 <b>에일리어싱(aliasing)</b>이라고 합니다."
        )
    else:
        ui.later(
            f"지금은 1초에 {fs}번 읽습니다. 파란 곡선은 원래 신호이고 주황색 점은 읽은 값입니다. "
            "4 Hz에 맞추면 같은 점을 지나는 초록 곡선을 함께 볼 수 있습니다."
        )
    if connect:
        st.caption("회색 점선은 주황색 점을 직선으로 이은 보조선입니다. 점 사이의 실제 신호는 기록되지 않았습니다.")
    with st.expander("왜 4 Hz에서 일치할까요?"):
        st.markdown("두 식에서 첫 물결은 같습니다. 두 번째 물결만 비교해 보세요.")
        st.latex(r"x(t)=\sin(2\pi t)+0.5\sin(6\pi t+0.6)")
        st.latex(r"g(t)=\sin(2\pi t)+0.5\sin(0.6-2\pi t)")
        st.markdown(
            r"표본 시각 $t=n/4$에서 두 번째 물결의 각도 차이는 $8\pi t=2\pi n$입니다. "
            r"사인은 정수 바퀴만큼 돌아도 값이 같아서 $x(n/4)=g(n/4)$가 됩니다. "
            "두 번째 식의 작은 물결은 한 바퀴에 1초가 걸리고 회전 방향만 반대입니다."
        )


# --------------------------------------------------------------------------
# Check questions
# --------------------------------------------------------------------------
Q_SAMPLES = quiz.Numeric(
    qid="l1_sig_samples",
    prompt="심전도를 $f_s = 360$ Hz로 10초 동안 기록했습니다. 0초부터 10초 직전까지 표본은 모두 몇 개입니까?",
    answer=3600,
    tol=0.5,
    unit="개",
    step=1.0,
    fmt="%.0f",
    explain="표본 수 = 기록 시간 × 표본화 주파수 = $10\\ \\text{s} \\times 360\\ \\text{Hz} = 3600$개입니다.",
    hint="1초에 360개씩 값을 기록합니다.",
)
Q_DIMS = quiz.Choice(
    qid="l1_sig_dims",
    prompt="CT로 몸속의 3차원 영상(volume)을 찍는 일을 일정 시간마다 반복했습니다. "
    "이렇게 얻은 신호의 독립 변수는 몇 개입니까?",
    options=("1개", "2개", "3개", "4개"),
    answer=3,
    explain="공간 좌표 $(x, y, z)$ 3개에 시간 $t$가 더해져 4개입니다. 동영상 $f[m, n, k]$보다 공간이 한 차원 "
    "늘어난 $f[m, n, p, k]$ 꼴입니다.",
    hint="동영상은 공간 좌표 2개에 시간 1개가 필요했습니다.",
    level="상",
)


def render() -> None:
    ui.key_idea(
        "**지금 수온은 18 °C입니다. 어제보다 따뜻해졌을까요?** 한 번 잰 값만으로는 알 수 없습니다. "
        "시각별로 수온을 기록하면 변화를 볼 수 있습니다. 이것이 **신호**(signal)입니다.",
        key="sig",
    )
    ui.heading("Signal은 함수입니다", "개념")
    st.markdown("시각 $t$에 따른 수온을 $x(t)$로 씁니다. 시간이나 위치가 **독립 변수**이고, 측정값이 **함숫값**입니다.")
    st.markdown(
        "수온은 측정 사이에도 변합니다. 모든 순간에 값이 있는 **연속 시간 신호**에서 "
        "일정한 간격으로 값을 하나씩 읽는 일을 **표본화**(sampling)라고 합니다. 다음 실험에서는 두 물결을 합친 신호를 표본화해 봅니다."
    )
    _sampling()

    ui.heading("시각을 표본 번호로 바꾸는 법", "수식")
    st.markdown(
        "1초에 4번 읽는다면 0초, 0.25초, 0.5초, …에 값을 기록합니다. "
        "처음에 0번을 붙이면 **2번 표본** $x[2]$는 **0.5초의 값** $x(0.5)$입니다."
    )
    ui.formula(
        r"x[n] = x(nT_s), \qquad T_s = \frac{1}{f_s}",
        key="sampling",
        symbols={
            "x(t)": "연속 시간 신호(continuous-time signal). 괄호 안에 시각 $t$를 넣습니다.",
            "x[n]": "이산 시간 신호(discrete-time signal). 대괄호 안에 정수 번호 $n$을 넣습니다.",
            "T_s": "표본 간격(sampling interval). 이웃한 두 표본 사이의 시간(초)입니다.",
            "f_s": "표본화 주파수(sampling rate). 1초에 읽는 표본 수(Hz)입니다.",
        },
    )
    ui.heading("사진과 동영상도 신호일까요?", "개념")
    st.markdown(
        "사진에서는 **어느 위치**의 밝기인지, 동영상에서는 **어느 위치의 몇 번째 장면**인지 알아야 합니다. "
        "위치나 시간처럼 값을 찾는 데 필요한 독립 변수의 개수를 **차원**이라고 합니다."
    )
    st.markdown(
        "사진은 가로와 세로 방향으로 표본을 뽑은 $f[m, n]$이고, 그 한 칸이 픽셀입니다. "
        "동영상에는 장면 번호 $k$가 더해져 $f[m, n, k]$가 됩니다."
    )
    _gallery()
    with st.expander("일상 속 신호 7가지 비교하기"):
        st.markdown(
            "| 신호 | 측정값 | 독립 변수 |\n|---|---|---|\n"
            "| 고막에 닿는 소리 | 음압 | 시간 |\n"
            "| 방송 안테나에서 나오는 전파 | 전자기장의 세기 | 시간 |\n"
            "| 심전도(ECG) | 심장의 전기 활동에 따른 전압 | 시간 |\n"
            "| 자동차 가속 페달의 위치 | 페달을 밟은 깊이 | 시간 |\n"
            "| 해마다 센 태양 흑점 수 | 개수 | 시간(연도) |\n"
            "| 사진 | 각 지점의 밝기와 색 | 공간(가로, 세로) |\n"
            "| 동영상 | 각 지점의 밝기와 색 | 공간과 시간 |"
        )

    ui.heading("신호의 차원과 표본 수", "예제")
    with ui.example("예제 1. 독립 변수와 차원 찾기", expanded=True):
        st.markdown(
            "다음 신호의 독립 변수와 차원을 말해 보세요.\n\n"
            "| 신호 | 독립 변수 | 차원 | 표기 |\n|---|---|---|---|\n"
            "| 마이크로 녹음한 목소리 | 시간 | 1 | $x[n]$ |\n"
            "| 흑백 사진 | 가로, 세로 위치 | 2 | $f[m, n]$ |\n"
            "| 흑백 동영상 | 가로, 세로 위치와 시간 | 3 | $f[m, n, k]$ |\n"
            "| 달마다 기록한 흑점 수 | 시간 (월) | 1 | $x[n]$ |\n\n"
            "값을 찾는 데 몇 개의 좌표가 필요한지 세어 보세요. 컬러 사진은 한 지점에 값이 3개(R, G, B) "
            "있지만 가로와 세로 두 위치만 알면 되므로 2차원 신호입니다."
        )
    with ui.example("예제 2. 표본 수 계산하기"):
        audio = 44_100 * 180 * 2
        video = 1920 * 1080 * 3 * 30 * 10
        st.markdown(
            "**(a)** 음악 CD의 스테레오 소리는 두 채널을 각각 $f_s = 44.1$ kHz로 표본화합니다. 3분짜리 곡에는 "
            "값이 몇 개 들어 있을까요?"
        )
        st.latex(rf"44\,100\ \tfrac{{\text{{sample}}}}{{\text{{s}}}} \times 180\ \text{{s}} \times 2 = {ui.num(audio)}")
        st.markdown(
            "**(b)** Full HD(1920 × 1080) 컬러 동영상을 초당 30프레임으로 10초 동안 찍으면 값이 몇 개일까요? "
            "픽셀 하나에 R, G, B 값 3개가 있습니다."
        )
        st.latex(
            rf"1920 \times 1080 \times 3 \times 30\ \tfrac{{\text{{frame}}}}{{\text{{s}}}} \times 10\ \text{{s}} = {ui.num(video)}"
        )
        st.markdown(
            f"소리는 약 **{audio / 1e4:,.0f}만 개**, 영상은 약 **{video / 1e8:.1f}억 개**입니다. "
            "압축 전 10초짜리 영상의 값이 3분짜리 소리보다 훨씬 많습니다. "
            "신호 처리에서 계산 효율을 중요하게 여기는 이유입니다."
        )

    ui.heading("확인 문제", "확인")
    quiz.ask(Q_SAMPLES)
    quiz.ask(Q_DIMS)

"""Lecture 1, section 1: what a signal is."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from sp import quiz, signals, theme, ui

ORANGE_RGB = np.array([0.957, 0.447, 0.188])
GALLERY = ["강물 온도", "소리", "ECG", "Sunspot 수", "Image", "Movie"]


def _facts(variable: str, value: str, dim: str, notation: str) -> None:
    st.markdown(
        "| 독립 변수 | 값 (종속 변수) | 차원 | 표기 |\n|---|---|---|---|\n"
        f"| {variable} | {value} | {dim} | {notation} |"
    )


# --------------------------------------------------------------------------
# Gallery
# --------------------------------------------------------------------------
def _river() -> None:
    t, temp = signals.river_temperature()
    fig = theme.figure(height=320, xtitle="시간 t (일)", ytitle="온도 (°C)", legend=False)
    theme.line(fig, t, temp, "강물 온도", theme.SIG, unit="°C", fmt=".2f")
    fig.update_xaxes(dtick=1)
    theme.show(fig, "gal_river", table=lambda: pd.DataFrame({"t (일)": t, "온도 (°C)": temp.round(2)}))
    _facts("시간 $t$", "온도 (°C)", "1차원", "$x(t)$")
    st.markdown(
        "값이 매일 오후에 올라갔다가 새벽에 내려가는 **하루 주기**가 보입니다. 그 위에 며칠에 걸친 느린 변화가 "
        "겹쳐 있습니다. Signal의 모양 자체가 강과 날씨에 대한 정보를 담고 있습니다."
    )
    ui.data_note("합성 데이터: 하루 주기와 느린 날씨 변화, 약간의 측정 noise를 더해 만들었습니다 (15분 간격).")


def _sound() -> None:
    names = {"A3 (220 Hz)": 220.0, "C4 (262 Hz)": 261.63, "E4 (330 Hz)": 329.63, "A4 (440 Hz)": 440.0}
    choice = st.segmented_control(
        "음 높이", list(names), default="A3 (220 Hz)", key="gal_sound_note", required=True, persist_state="session"
    )
    freq = names[choice]
    fs = 8000
    t, x = signals.note(freq, 1.2, fs)
    n_show = int(0.04 * fs)
    fig = theme.figure(height=300, xtitle="시간 t (ms)", ytitle="Sound pressure (정규화)", legend=False)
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
    _facts("시간 $t$", "Sound pressure", "1차원", "$x(t)$")
    st.markdown(
        "고막이 느끼는 공기 압력의 변화가 소리 signal입니다. 그림은 처음 40 ms만 확대한 것으로, 같은 모양이 "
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
        "Electrocardiogram(ECG)은 심장 근육의 전기 활동을 피부에서 잰 전압입니다. 한 박동마다 작은 P wave, "
        "뾰족한 R peak(QRS complex), 완만한 T wave가 차례로 나타납니다. 심박수를 바꾸면 박동 사이 간격이 "
        f"{60 / bpm:.2f}초로 바뀝니다."
    )
    ui.data_note("합성 데이터: 박동 하나를 Gaussian 모양 5개(P, Q, R, S, T)의 합으로 만든 model입니다.")


def _sunspots() -> None:
    years, counts = signals.sunspots()
    lo, hi = st.slider(
        "표시할 연도", int(years[0]), int(years[-1]), (1900, 2008), key="gal_sun_range", persist_state="session"
    )
    sel = (years >= lo) & (years <= hi)
    fig = theme.figure(height=320, xtitle="연도 n", ytitle="연평균 sunspot 수", legend=False, hover="closest")
    theme.stems(fig, years[sel], counts[sel], "Sunspot 수", theme.SIG, fmt=".1f", size=6)
    theme.show(fig, "gal_sun", table=lambda: pd.DataFrame({"연도": years[sel], "sunspot 수": counts[sel]}))
    _facts("연도 $n$ (정수)", "Sunspot 수", "1차원", "$x[n]$")
    st.markdown(
        "태양 흑점 수는 1년에 값이 하나씩만 있습니다. 독립 변수가 정수여서 처음부터 **discrete-time signal**입니다. "
        "값이 약 11년마다 오르내리는 것이 보이나요? 이 주기를 숫자로 뽑아내는 일은 "
        "③ 정보 추출 section에서 해 봅니다."
    )
    ui.data_note(
        "실제 측정 데이터: 연평균 sunspot number 1700~2008 (NOAA National Geophysical Data Center, public domain)."
    )


def _image() -> None:
    img = signals.eyechart()
    h, w = img.shape
    m = st.slider("가로줄(row) 번호 m", 0, h - 1, 38, key="gal_img_row", persist_state="session")
    rgb = np.repeat(img[:, :, None], 3, axis=2)
    rgb[max(m - 1, 0) : m + 1, :, :] = ORANGE_RGB
    left, right = st.columns([1, 1.25], vertical_alignment="center")
    left.image(rgb, width="stretch", caption=f"f[m, n] 전체 ({h} × {w} pixel). 주황색 선이 m = {m}번 줄")
    with right:
        fig = theme.figure(height=280, xtitle="세로줄(column) 번호 n", ytitle=f"밝기 f[{m}, n]", legend=False)
        theme.line(fig, np.arange(w), img[m], "밝기", theme.SIG, fmt=".2f", shape="hv")
        fig.update_yaxes(range=[-0.06, 1.1])
        theme.show(fig, "gal_img_row_plot")
    _facts("위치 $(m, n)$", "밝기 (0 = 검정, 1 = 흰색)", "2차원", "$f[m, n]$")
    st.markdown(
        "Image는 독립 변수가 **위치**인 signal입니다. 각 좌표에 밝기 값이 하나씩 있습니다. Slider로 줄을 옮기면 "
        "글자가 있는 곳에서 값이 0으로 떨어지는 것이 보입니다. 한 줄만 떼어 보면 image도 지금까지 본 "
        "1차원 signal과 똑같은 모양입니다."
    )
    with st.expander("숫자로 보기: image의 일부를 확대하면", icon=":material/grid_on:"):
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
        st.caption("첫 줄의 글자 S 윗부분 (10 × 16 pixel). 저장된 것은 0(검정)에서 255(흰색) 사이의 정수 배열입니다.")
    ui.data_note(
        "합성 image: 크기가 줄어드는 글자, 밝기 ramp, 간격이 좁아지는 줄무늬로 만든 시력 검사표 모양의 test chart입니다."
    )


def _movie() -> None:
    mv = signals.movie()
    frames, h, w = mv.shape
    c1, c2, c3 = st.columns(3)
    k = c1.slider("Frame 번호 k (시간)", 0, frames - 1, 8, key="gal_mv_k", persist_state="session")
    m0 = c2.slider("Pixel 위치 m (세로)", 0, h - 1, 24, key="gal_mv_m", persist_state="session")
    n0 = c3.slider("Pixel 위치 n (가로)", 0, w - 1, 52, key="gal_mv_n", persist_state="session")
    scale = 6
    big = np.kron(mv[k], np.ones((scale, scale)))
    rgb = np.repeat(big[:, :, None], 3, axis=2)
    y0, x0 = m0 * scale, n0 * scale
    y_lo, y_hi = max(y0 - 2, 0), min(y0 + scale + 2, h * scale)
    x_lo, x_hi = max(x0 - 2, 0), min(x0 + scale + 2, w * scale)
    rgb[y_lo:y_hi, x_lo:x_hi] = ORANGE_RGB
    rgb[y0 : y0 + scale, x0 : x0 + scale] = big[y0 : y0 + scale, x0 : x0 + scale, None]
    left, right = st.columns([1, 1.25], vertical_alignment="center")
    left.image(rgb, width="stretch", caption=f"Frame k = {k}. 주황색 테두리가 pixel ({m0}, {n0})")
    with right:
        fig = theme.figure(height=280, xtitle="Frame 번호 k (시간)", ytitle=f"밝기 f[{m0}, {n0}, k]", legend=False)
        theme.line(fig, np.arange(frames), mv[:, m0, n0], "밝기", theme.SIG, fmt=".2f")
        theme.dots(fig, [k], [mv[k, m0, n0]], "현재 frame", theme.OUT, size=11, fmt=".2f")
        fig.update_yaxes(range=[-0.05, 1.08])
        theme.show(fig, "gal_mv_plot")
    _facts("위치 $(m, n)$와 시간 $k$", "밝기", "3차원", "$f[m, n, k]$")
    st.markdown(
        "Movie는 **공간과 시간** 모두에 따라 변합니다. Frame 하나는 image이고, pixel 하나를 고정해 시간에 따라 "
        "보면 다시 1차원 signal입니다. 밝은 점이 고른 pixel 위를 지나갈 때 오른쪽 그래프에 봉우리가 생깁니다."
    )
    ui.data_note("합성 movie: 밝은 점 하나가 원을 그리며 도는 48 frame짜리 작은 영상입니다 (48 × 64 pixel).")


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
    with ui.sim("Signal gallery: 여섯 가지 signal을 직접 살펴보기", "gallery"):
        choice = st.segmented_control(
            "보고 싶은 signal", GALLERY, default=GALLERY[0], key="gal_choice", required=True, persist_state="session"
        )
        _RENDERERS[choice]()


# --------------------------------------------------------------------------
# Sampling
# --------------------------------------------------------------------------
def _analog(t):
    return np.sin(2 * np.pi * 1.0 * t) + 0.5 * np.sin(2 * np.pi * 3.0 * t + 0.6)


@st.fragment
def _sampling() -> None:
    with ui.sim("Sampling: x(t)에서 x[n] 만들기", "sampling"):
        c1, c2 = st.columns([2, 1], vertical_alignment="bottom")
        fs = c1.slider("Sampling rate $f_s$ (Hz)", 2, 40, 12, key="smp_fs", persist_state="session")
        connect = c2.toggle("Sample을 직선으로 잇기", value=False, key="smp_connect", persist_state="session")
        duration = 2.0
        tc = np.linspace(0.0, duration, 801)
        n = np.arange(int(round(duration * fs)) + 1)
        ts = n / fs
        fig = theme.figure(height=330, xtitle="시간 t (s)", ytitle="값")
        theme.line(fig, tc, _analog(tc), "Continuous-time x(t)", theme.SIG)
        if connect:
            theme.line(fig, ts, _analog(ts), "Sample을 이은 선", theme.AUX, width=1.6, dash="4px,3px", hover=False)
        theme.stems(fig, ts, _analog(ts), "Discrete-time x[n]", theme.OUT)
        fig.update_layout(hovermode="closest")
        theme.show(
            fig,
            "smp_plot",
            table=lambda: pd.DataFrame({"n": n, "t = n·Ts (s)": ts.round(4), "x[n]": _analog(ts).round(4)}),
        )
        ui.metrics(
            [
                ("Sampling interval Ts", f"{1000 / fs:.1f} ms", "Ts = 1 / fs"),
                ("2초 동안의 sample 수", f"{n.size}개", "n = 0부터 2·fs까지"),
                ("가장 빠른 성분", "3 Hz", "x(t)에는 1 Hz와 3 Hz 성분이 들어 있습니다"),
            ]
        )
    ui.try_it(
        [
            "$f_s$를 40 Hz에서 조금씩 낮춰 보세요. Sample 수는 줄지만 한동안은 곡선 모양이 그대로 읽힙니다.",
            "'Sample을 직선으로 잇기'를 켜고 $f_s$를 6 Hz 아래로 내려 보세요. 빠른 성분(3 Hz)이 사라지거나 "
            "다른 모양으로 보이기 시작합니다. 너무 느리게 sampling하면 정보를 잃습니다.",
        ],
        key="sampling",
    )
    ui.later(
        "너무 느린 sampling 때문에 빠른 성분이 엉뚱한 모양으로 보이는 현상을 <b>aliasing</b>이라 합니다. "
        "얼마나 빨리 sampling해야 하는지는 sampling을 다루는 강의에서 자세히 배웁니다."
    )


# --------------------------------------------------------------------------
# Check questions
# --------------------------------------------------------------------------
Q_SAMPLES = quiz.Numeric(
    qid="l1_sig_samples",
    prompt="ECG를 $f_s = 360$ Hz로 10초 동안 sampling했습니다. Sample은 모두 몇 개입니까?",
    answer=3600,
    tol=0.5,
    unit="개",
    step=1.0,
    fmt="%.0f",
    explain="Sample 수 = 시간 × sampling rate = $10\\ \\text{s} \\times 360\\ \\text{Hz} = 3600$개입니다.",
    hint="1초에 360개씩 값을 기록합니다.",
)
Q_DIMS = quiz.Choice(
    qid="l1_sig_dims",
    prompt="CT로 몸속의 3차원 영상(volume)을 찍는 일을 일정 시간마다 반복했습니다. "
    "이렇게 얻은 signal의 독립 변수는 몇 개입니까?",
    options=("1개", "2개", "3개", "4개"),
    answer=3,
    explain="공간 좌표 $(x, y, z)$ 3개에 시간 $t$가 더해져 4개입니다. Movie $f[m, n, k]$보다 공간이 한 차원 "
    "늘어난 $f[m, n, p, k]$ 꼴입니다.",
    hint="Movie는 공간 2개에 시간 1개였습니다.",
    level="상",
)


def render() -> None:
    ui.key_idea(
        "**Signal은 어떤 물리량이 시간이나 공간에 따라 어떻게 변하는지를 나타낸 것입니다.** "
        "수학에서는 독립 변수(시간 $t$, 위치 $(m, n)$)를 넣으면 값이 하나 나오는 **함수**로 다룹니다.",
        key="sig",
    )

    ui.heading("Signal은 함수입니다", "개념")
    st.markdown(
        "Signal이 되려면 두 가지가 있어야 합니다. 변하는 **값**(온도, 압력, 전압, 밝기)과 그 값이 "
        "무엇에 따라 변하는지를 나타내는 **독립 변수**(시간, 공간)입니다. 주변의 거의 모든 측정값이 signal입니다."
    )
    st.markdown(
        "| Signal | 값 | 독립 변수 |\n|---|---|---|\n"
        "| 고막에 닿는 소리 | Sound pressure | 시간 |\n"
        "| 방송 안테나를 떠나는 전파 | 전자기장의 세기 | 시간 |\n"
        "| ECG | 심장 전기 활동이 만든 전압 | 시간 |\n"
        "| 자동차 가속 페달의 위치 | 페달을 밟은 깊이 | 시간 |\n"
        "| 해마다 센 sunspot 수 | 개수 | 시간 (연도) |\n"
        "| 사진 | 각 지점의 밝기와 색 | 공간 (가로, 세로) |\n"
        "| Movie | 각 지점의 밝기와 색 | 공간과 시간 |"
    )
    st.markdown(
        "독립 변수가 몇 개인지가 signal의 **차원**입니다. 아래 gallery에서 1차원부터 3차원까지 직접 확인해 보세요."
    )

    _gallery()

    ui.heading("표기법: continuous-time과 discrete-time", "수식")
    st.markdown(
        "자연의 signal은 대부분 모든 순간에 값이 있습니다. 이런 signal을 **continuous-time signal**이라 하고 "
        "둥근 괄호로 $x(t)$라고 씁니다. 그런데 컴퓨터는 숫자를 유한 개만 저장할 수 있으므로, 일정한 간격 $T_s$마다 "
        "값을 하나씩 읽어 숫자열로 만듭니다. 이 과정이 **sampling**이고, 그 결과가 **discrete-time signal** $x[n]$입니다. "
        "정수만 들어간다는 뜻으로 대괄호를 씁니다."
    )
    ui.formula(
        r"x[n] = x(nT_s), \qquad n = 0, 1, 2, \dots \qquad f_s = \frac{1}{T_s}",
        key="sampling",
        symbols={
            "x(t)": "continuous-time signal. $t$는 실수 (초)",
            "x[n]": "discrete-time signal. $n$은 정수 (몇 번째 sample인지)",
            "T_s": "sampling interval. 이웃한 두 sample 사이의 시간 (초)",
            "f_s": "sampling rate. 1초에 읽는 sample 수 (Hz)",
        },
    )
    st.markdown(
        "같은 규칙이 공간에도 적용됩니다. 사진은 가로와 세로로 sampling한 $f[m, n]$이고, 그 한 칸이 pixel입니다. "
        "Movie는 여기에 frame 번호 $k$가 더해진 $f[m, n, k]$입니다."
    )
    _sampling()

    ui.heading("예제", "예제")
    with ui.example("예제 1. 독립 변수와 차원 찾기", expanded=True):
        st.markdown(
            "다음 signal의 독립 변수와 차원을 말해 보세요.\n\n"
            "| Signal | 독립 변수 | 차원 | 표기 |\n|---|---|---|---|\n"
            "| 마이크로 녹음한 목소리 | 시간 | 1 | $x[n]$ |\n"
            "| 흑백 사진 | 가로, 세로 위치 | 2 | $f[m, n]$ |\n"
            "| 흑백 movie | 가로, 세로 위치와 시간 | 3 | $f[m, n, k]$ |\n"
            "| 달마다 기록한 sunspot 수 | 시간 (월) | 1 | $x[n]$ |\n\n"
            "**푸는 법.** '무엇이 바뀌면 값이 바뀌는가'를 세면 됩니다. 컬러 사진은 한 지점에 값이 3개(R, G, B) "
            "있지만 독립 변수는 여전히 위치 2개이므로 2차원 signal입니다. 값이 여러 개일 뿐입니다."
        )
    with ui.example("예제 2. Sample 수 계산하기"):
        audio = 44_100 * 180 * 2
        video = 1920 * 1080 * 3 * 30 * 10
        st.markdown(
            "**(a)** 음악 CD는 $f_s = 44.1$ kHz로 sampling한 stereo(2 channel) 소리입니다. 3분짜리 곡에는 "
            "값이 몇 개 들어 있을까요?"
        )
        st.latex(rf"44\,100\ \tfrac{{\text{{sample}}}}{{\text{{s}}}} \times 180\ \text{{s}} \times 2 = {ui.num(audio)}")
        st.markdown(
            "**(b)** Full HD(1920 × 1080) 컬러 movie를 초당 30 frame으로 10초 동안 찍으면 값이 몇 개일까요? "
            "Pixel 하나에 R, G, B 값 3개가 있습니다."
        )
        st.latex(
            rf"1920 \times 1080 \times 3 \times 30\ \tfrac{{\text{{frame}}}}{{\text{{s}}}} \times 10\ \text{{s}} = {ui.num(video)}"
        )
        st.markdown(
            f"소리는 약 {audio / 1e6:.1f}백만 개, 영상은 약 {video / 1e9:.2f}십억 개입니다. 차원이 하나 늘 때마다 "
            "다뤄야 할 숫자가 급격히 늘어나기 때문에, 효율적인 계산이 signal processing의 중요한 주제가 됩니다."
        )

    ui.heading("확인 문제", "확인")
    quiz.ask(Q_SAMPLES)
    quiz.ask(Q_DIMS)

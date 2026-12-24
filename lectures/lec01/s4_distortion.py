"""Lecture 1, section 4: problem 2 - correcting distortion."""

from __future__ import annotations

from base64 import b64encode
from io import BytesIO

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image

from lectures.lec01 import common as cm
from sp import diagram as dg
from sp import dsp, quiz, signals, theme, ui

NOISE_LEVELS = [0.0, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05]
LAMBDAS = [1e-6, 1e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1]


def _fmt_lambda(v: float) -> str:
    return f"{v:.0e}".replace("e-0", "e-")


def _model_diagram() -> None:
    b = dg.text(26, 44, "f", "t-math") + dg.text(26, 64, "원래 signal", "t-sub")
    b += dg.arrow(62, 40, 128, 40)
    b += dg.box(130, 10, 170, 60, "Distortion", "규칙 h를 따른다")
    b += dg.arrow(300, 40, 366, 40)
    b += dg.plus(380, 40)
    b += dg.text(380, 122, "w", "t-math") + dg.text(398, 122, "noise", "t-sub", anchor="start")
    b += dg.arrow(380, 102, 380, 54)
    b += dg.arrow(392, 40, 478, 40, "g 관측")
    b += dg.box(480, 10, 190, 60, "보정", "h를 거꾸로 적용", kind="bx-accent")
    b += dg.arrow(670, 40, 746, 40)
    b += dg.text(776, 44, "f̂ ≈ f", "t-math")
    dg.render(
        b,
        820,
        134,
        "원래 signal f가 규칙 h를 따르는 distortion을 겪고 noise w가 더해져 관측 g가 되며, "
        "h를 거꾸로 적용해 f에 가까운 결과를 얻는 block diagram",
        max_width=860,
    )


# --------------------------------------------------------------------------
# 1-D: echo
# --------------------------------------------------------------------------
@st.fragment
def _echo() -> None:
    fs = 8000
    with ui.sim("메아리를 더한 뒤 빼 보기", "echo"):
        c1, c2, c3 = st.columns([1, 1, 1.1], vertical_alignment="bottom")
        d_ms = c1.slider("메아리 지연 D (ms)", 100, 400, 250, 10, key="ec_d", persist_state="session")
        a = c2.slider("메아리 세기 a", 0.2, 0.9, 0.6, 0.05, key="ec_a", persist_state="session")
        exact = c3.toggle("Echo의 D와 a를 정확히 안다", value=True, key="ec_exact", persist_state="session")
        if exact:
            d_hat_ms, a_hat = d_ms, a
        else:
            g1, g2, _ = st.columns([1, 1, 1.1])
            d_hat_ms = g1.slider("내가 가정한 지연 (ms)", 100, 400, 250, 10, key="ec_dh", persist_state="session")
            a_hat = g2.slider("내가 가정한 세기", 0.2, 0.9, 0.6, 0.05, key="ec_ah", persist_state="session")
        D, D_hat = int(d_ms * fs / 1000), int(d_hat_ms * fs / 1000)

        t, x = signals.melody(fs)
        y = dsp.add_echo(x, a, D)
        xh = dsp.remove_echo(y, a_hat, D_hat)

        step = 4  # plot every 4th sample: enough to see the envelope
        fig = theme.figure(
            height=440,
            rows=3,
            legend=False,
            xtitle="시간 t (s)",
            row_titles=["원래 x[n]", "Echo 낀 y[n]", "보정 결과"],
            vertical_spacing=0.07,
        )
        theme.line(fig, t[::step], x[::step], "원래 x[n]", theme.SIG, row=1, width=1.2)
        theme.line(fig, t[::step], y[::step], "Echo 낀 y[n]", theme.RAW, row=2, width=1.2)
        theme.line(fig, t[::step], xh[::step], "보정 결과", theme.OUT, row=3, width=1.2)
        fig.update_yaxes(range=[-1.6, 1.6])
        theme.show(fig, "ec_plot")

        a1, a2, a3 = st.columns(3)
        a1.markdown("원래 소리")
        a1.audio(signals.wav_bytes(x, fs), format="audio/wav")
        a2.markdown("Echo 낀 소리")
        a2.audio(signals.wav_bytes(y, fs), format="audio/wav")
        a3.markdown("보정한 소리")
        a3.audio(signals.wav_bytes(xh, fs), format="audio/wav")

        err_before, err_after = dsp.rmse(y, x), dsp.rmse(xh, x)
        ui.metrics(
            [
                ("보정 전 오차 (RMS)", f"{err_before:.3f}"),
                ("보정 후 오차 (RMS)", f"{err_after:.3f}"),
                ("판정", "완전히 복원" if err_after < 1e-9 else ("개선" if err_after < err_before else "오히려 악화")),
            ]
        )
        ui.data_note("합성 데이터: 음 네 개(C4, E4, G4, C5). Sampling rate 8 kHz. 재생 전에 음량을 확인하세요.")
        st.markdown(
            f"**노트 7쪽 · Delay 단위 바꾸기**　현재 {d_ms} ms × {fs:,} Hz ÷ 1,000 = {D:,} samples입니다. "
            "손으로 계산하는 짧은 예제에서는 따로 $D=2$, $a=0.6$, $y=[1,0,0.6,0,0]$을 씁니다. "
            "$n<0$의 값은 0입니다. $n=4$에서 두 칸 전의 Estimate와 두 칸 전의 관측값을 각각 써 보세요."
        )
    ui.try_it(
        [
            "먼저 세 소리를 차례로 들어 보세요. 'D와 a를 정확히 안다'가 켜져 있으면 보정한 소리는 원래 소리와 "
            "완전히 같고, 보정 후 오차가 0입니다.",
            "스위치를 끄고 **가정한 지연**만 실제와 다르게 해 보세요. Echo가 지워지지 않고, 엉뚱한 자리에 새 "
            "echo가 생깁니다.",
            "지연은 맞추고 **가정한 세기**만 틀리게 해 보세요. Echo가 작아지기는 하지만 남습니다.",
        ],
        key="echo",
    )


# --------------------------------------------------------------------------
# 2-D: blurred image
# --------------------------------------------------------------------------
def _before_after(observed: np.ndarray, restored: np.ndarray) -> None:
    """Compare the two arrays at matching pixel locations, including on phones."""

    def png(values: np.ndarray) -> str:
        buf = BytesIO()
        Image.fromarray(np.rint(255 * values).astype(np.uint8)).save(buf, format="PNG")
        return b64encode(buf.getvalue()).decode("ascii")

    st.html(
        f"""
        <div class="l1-compare">
          <div class="l1-split">
            <img alt="복원한 시력표" src="data:image/png;base64,{png(restored)}">
            <img alt="흐리게 관측한 시력표" src="data:image/png;base64,{png(observed)}">
            <i aria-hidden="true">↔</i>
            <input type="range" aria-label="왼쪽의 관측 영상과 오른쪽의 복원 영상 비교" min="0" max="100" value="50">
          </div>
          <div class="l1-caption"><span>관측</span>경계선을 끌어 비교하세요<span>복원</span></div>
        </div>
        <script>
        (() => {{
          const box = document.currentScript.parentNode.querySelector('.l1-split');
          const slider = box.querySelector('input');
          function update() {{
            box.style.setProperty('--split', slider.value+'%');
            slider.setAttribute('aria-valuetext', '관측 '+slider.value+'%, 복원 '+(100-slider.value)+'%');
          }}
          slider.addEventListener('input', update);
          update();
        }})();
        </script>""",
        unsafe_allow_javascript=True,
    )


@st.fragment
def _deblur() -> None:
    with ui.sim("흐려진 시력표 복원하기", "deblur"):
        c1, c2, c3 = st.columns([1.15, 1, 1], vertical_alignment="top")
        kind_label = c1.segmented_control(
            "흐림의 종류",
            ["초점 흐림", "흔들림"],
            default="초점 흐림",
            key="db_kind",
            required=True,
            persist_state="session",
        )
        kind = "motion" if kind_label == "흔들림" else "gaussian"
        if kind == "gaussian":
            size = c2.slider(
                "흐림 크기 (pixel)",
                0.5,
                4.0,
                2.0,
                0.25,
                key="db_size_g",
                persist_state="session",
                help="점 하나가 퍼지는 Gaussian의 표준편차",
            )
        else:
            size = float(
                c2.slider(
                    "흔들린 거리 (pixel)",
                    3,
                    25,
                    11,
                    2,
                    key="db_size_m",
                    persist_state="session",
                    help="노출 중에 카메라가 가로로 움직인 거리",
                )
            )
        noise = c3.select_slider(
            "잡음 크기 σ (밝기 0~1 기준)", NOISE_LEVELS, value=0.002, key="db_noise", persist_state="session"
        )

        d1, d2, d3 = st.columns([1.15, 1, 1], vertical_alignment="top")
        method = d1.segmented_control(
            "복원 방법",
            ["역필터", "정규화 역필터"],
            default="정규화 역필터",
            key="db_method",
            required=True,
            persist_state="session",
        )
        regularized = method == "정규화 역필터"
        lam = 0.0
        if regularized:
            lam = d2.select_slider(
                "정규화 세기 λ", LAMBDAS, value=1e-3, format_func=_fmt_lambda, key="db_lam", persist_state="session"
            )
        exact = d3.toggle("흐림 크기를 정확히 안다", value=True, key="db_exact", persist_state="session")
        assumed = size
        if not exact:
            if kind == "gaussian":
                assumed = d3.slider("가정한 흐림 크기", 0.5, 4.0, 2.0, 0.25, key="db_as_g", persist_state="session")
            else:
                assumed = float(d3.slider("가정한 흔들린 거리", 3, 25, 11, 2, key="db_as_m", persist_state="session"))

        f, g = cm.blur_case(kind, size, noise, 1)
        fh = cm.restore_case(kind, size, noise, 1, assumed, lam)
        g_show, fh_show = np.clip(g, 0, 1), np.clip(fh, 0, 1)

        st.markdown(
            "**글자를 몇 번째 줄까지 읽을 수 있나요?** 복원 전후에 가는 줄무늬가 얼마나 또렷한지도 비교해 보세요."
        )
        ref, comparison = st.columns(2)
        ref.image(f, width="stretch", caption="원본 · 실험에서만 알 수 있는 기준")
        with comparison:
            _before_after(g_show, fh_show)
        st.caption("PSNR은 원본과 얼마나 비슷한지를 나타냅니다. 값이 클수록 픽셀 밝기의 평균 제곱 오차가 작습니다.")

        psnr_g, psnr_fh = dsp.psnr_db(f, g_show), dsp.psnr_db(f, fh_show)
        ui.metrics(
            [
                ("관측 영상의 PSNR", f"{psnr_g:.1f} dB", "원본과 얼마나 가까운지. 클수록 좋습니다"),
                ("복원 결과의 PSNR", f"{psnr_fh:.1f} dB"),
                (
                    "복원의 효과",
                    f"{psnr_fh - psnr_g:+.1f} dB".replace("-", "−"),
                    "음수이면 복원 후 원본과의 차이가 커졌습니다",
                ),
            ]
        )

        st.markdown("**한 줄만 잘라서 보기**")
        m = st.slider("가로줄(row) 번호 m", 0, f.shape[0] - 1, 70, key="db_row", persist_state="session")
        n = np.arange(f.shape[1])
        fig = theme.figure(height=300, xtitle="세로줄(column) 번호 n", ytitle=f"밝기 (m = {m})")
        theme.line(fig, n, g_show[m], "관측 g", theme.RAW, width=1.4, fmt=".2f")
        theme.line(fig, n, f[m], "원본 f", theme.SIG, fmt=".2f")
        theme.line(fig, n, fh_show[m], "복원 결과", theme.OUT, fmt=".2f")
        fig.update_yaxes(range=[-0.08, 1.12])
        theme.show(fig, "db_row_plot")

        if regularized:
            st.markdown("**λ를 얼마로 해야 하나**")
            psnrs = [
                dsp.psnr_db(f, np.clip(cm.restore_case(kind, size, noise, 1, assumed, lv), 0, 1)) for lv in LAMBDAS
            ]
            fig2 = theme.figure(
                height=280, xtitle="정규화 세기 λ", ytitle="복원 결과의 PSNR (dB)", legend=False, hover="closest"
            )
            theme.line(fig2, LAMBDAS, psnrs, "PSNR", theme.OUT, fmt=".1f", unit="dB")
            theme.dots(fig2, [lam], [psnrs[LAMBDAS.index(lam)]], "지금 λ", theme.OUT, size=12, fmt=".1f", unit="dB")
            theme.ref_hline(fig2, psnr_g, f"관측 image {psnr_g:.1f} dB", position="top left")
            fig2.update_xaxes(
                type="log", tickvals=LAMBDAS, ticktext=[_fmt_lambda(v) for v in LAMBDAS], range=[-6.25, -0.75]
            )
            theme.show(
                fig2,
                "db_lam_plot",
                table=lambda: pd.DataFrame({"λ": [_fmt_lambda(v) for v in LAMBDAS], "PSNR (dB)": np.round(psnrs, 2)}),
            )
            st.caption(
                "λ가 너무 작으면 noise가 증폭되고, 너무 크면 blur가 덜 풀리고 전체 밝기도 조금 줄어듭니다. "
                "가운데 어딘가가 가장 좋습니다. Noise 제거에서 M을 고를 때와 같은 구조입니다."
            )
        ui.data_note(
            "합성 image를 계산으로 흐리게 하고 noise를 더했습니다. 계산은 image가 상하좌우로 이어져 있다고 "
            "가정하는 FFT로 합니다."
        )
        st.markdown(
            "**노트 6쪽 · 한 Frequency의 Gain**　사진 전체의 Noise SD와 구분해서, "
            "한 무늬에 $F=0.6$, $H=0.01$, $W=0.002$를 넣습니다. "
            "Inverse Filter는 $1/H$, Regularized Inverse는 $H/(H^2+\\lambda)$를 곱합니다. "
            "노트의 $\\lambda=0.001$은 위 조절 막대의 1e-3입니다."
        )
        st.caption("Output을 구할 때는 Gain에 관측값 G = HF + W를, 남은 Noise를 구할 때는 W만 곱하세요.")
    ui.try_it(
        [
            "Noise를 **0**으로 두고 **역필터**를 고르세요. 흐림 크기가 2 이하라면 원본과 구별할 수 없을 만큼 돌아옵니다. "
            "Blur의 규칙을 정확히 알면 되돌릴 수 있습니다. (크기를 3 이상으로 키우면 noise가 0이어도 흐트러집니다. "
            "컴퓨터 계산의 아주 작은 반올림 오차마저 증폭되기 때문입니다.)",
            "흐림 크기를 2로 두고 noise만 **0.001**로 올려 보세요. 눈에 보이지도 않는 noise인데 역필터 결과는 완전히 "
            "망가집니다.",
            "**정규화 역필터**로 바꾸고 λ를 움직여 PSNR이 가장 높은 곳을 찾으세요. 글자가 몇째 줄까지 읽히나요?",
            "'흐림 크기를 정확히 안다'를 끄고 **가정한 흐림 크기**를 실제보다 크게 잡아 보세요. 글자 둘레에 "
            "물결무늬(ringing)가 생깁니다. Model이 틀리면 결과도 틀립니다.",
            "흐림의 종류를 **흔들림**으로 바꿔 같은 실험을 해 보세요.",
        ],
        key="deblur",
    )


@st.fragment
def _gain_demo() -> None:
    c1, c2 = st.columns([1, 2.4], vertical_alignment="center")
    with c1:
        sb = st.slider("흐림 크기 (pixel)", 0.5, 4.0, 2.0, 0.25, key="db_gain_size", persist_state="session")
        lam = st.select_slider(
            "정규화 세기 λ", LAMBDAS, value=1e-3, format_func=_fmt_lambda, key="db_gain_lam", persist_state="session"
        )
    w = 320
    psf = dsp.gaussian_psf((1, w), sb)
    H = np.abs(np.fft.fft(psf[0]))[: w // 2 + 1]
    freq = np.arange(w // 2 + 1) / w
    inv = 1.0 / np.maximum(H, 1e-12)
    reg = H / (H**2 + lam)
    with c2:
        fig = theme.figure(
            height=330, xtitle="무늬의 촘촘함 (cycle/pixel). 오른쪽일수록 가는 무늬", ytitle="곱해지는 배율"
        )
        theme.line(fig, freq, H, "Blur가 곱하는 배율 |H|", theme.SIG, fmt=".2e")
        theme.line(fig, freq, inv, "역필터가 곱하는 배율 1/|H|", theme.RAW, fmt=".2e")
        theme.line(fig, freq, reg, "정규화 역필터가 곱하는 배율", theme.OUT, fmt=".2e")
        fig.update_yaxes(type="log", range=[-6, 9], dtick=3, exponentformat="power", zeroline=False)
        theme.show(fig, "db_gain_plot")
    with c1:
        st.metric("역필터의 최대 배율", f"{inv.max():.1e}".replace("e+0", "e+").replace("e+", " × 10^"))
        st.metric("정규화 역필터의 최대 배율", f"{reg.max():.1f}")


Q_ECHO = quiz.Numeric(
    qid="l1_dist_echo",
    prompt="전화선의 echo가 $y[n] = x[n] + 0.5\\,x[n-2]$로 생기고, 관측값이 "
    "$y[n] = \\{2,\\ 4,\\ 1,\\ 0\\}$ ($n = 0, \\dots, 3$)입니다. $n < 0$에서 $x[n] = 0$이라 할 때, "
    "보정식 $\\hat{x}[n] = y[n] - 0.5\\,\\hat{x}[n-2]$로 구한 $\\hat{x}[3]$은 얼마입니까?",
    answer=-2.0,
    tol=0.01,
    step=0.5,
    fmt="%.2f",
    explain="앞에서부터 차례로 구합니다. $\\hat{x}[0] = 2$, $\\hat{x}[1] = 4$, "
    "$\\hat{x}[2] = 1 - 0.5 \\times 2 = 0$, $\\hat{x}[3] = 0 - 0.5 \\times 4 = -2$입니다.",
    hint="$\\hat{x}[3]$을 구하려면 $\\hat{x}[1]$이 먼저 필요합니다.",
)
Q_INVERSE = quiz.Choice(
    qid="l1_dist_inverse",
    prompt="Blur의 규칙을 정확히 아는데도, 관측에 아주 작은 noise만 있으면 역필터의 결과가 완전히 망가졌습니다. "
    "가장 알맞은 설명은 무엇입니까?",
    options=(
        "Noise가 있으면 blur의 규칙 자체가 바뀌기 때문에",
        "Blur가 거의 0배로 줄여 놓은 가는 무늬를 되살리려고 아주 큰 수를 곱하는데, 그때 같은 자리의 noise도 "
        "함께 커지기 때문에",
        "역필터는 image의 평균 밝기를 보존하지 못하기 때문에",
        "Noise는 평균이 0이라 역필터를 지나면 저절로 사라져야 하는데 계산 오차가 생겼기 때문에",
    ),
    answer=1,
    explain="Blur는 가는 무늬를 $|H| \\approx 0$배로 줄입니다. 역필터는 이를 되돌리려고 $1/|H|$라는 큰 수를 "
    "곱하는데, 관측값은 '줄어든 signal + noise'이므로 noise도 같은 배율로 커집니다. 정규화는 이 배율에 "
    "상한을 두어 noise 증폭을 막는 대신 가는 무늬를 일부 포기합니다.",
    hint="아래쪽 '곱해지는 배율' 그래프에서 역필터 곡선의 오른쪽 끝을 보세요.",
    level="상",
)


def _hand_example() -> None:
    x = np.array([1.0, 2.0, 0.0, -1.0, 0.0, 0.0])
    a, D = 0.5, 2
    y = dsp.add_echo(x, a, D)
    xh = dsp.remove_echo(y, a, D)
    st.markdown(
        "어떤 통신 선로가 $y[n] = x[n] + 0.5\\,x[n-2]$라는 echo를 만듭니다. 보낸 signal이 "
        f"$x[n] = \\{{{', '.join(f'{v:g}' for v in x)}\\}}$ ($n = 0, \\dots, 5$)일 때 받은 signal $y[n]$을 구하고, "
        "거기서 다시 $x[n]$을 되찾아 보세요. $n < 0$에서는 모든 값이 0입니다."
    )
    st.markdown("**1단계. Echo 넣기** ($y[n] = x[n] + 0.5\\,x[n-2]$)")
    st.dataframe(
        pd.DataFrame({"n": np.arange(6), "x[n]": x, "0.5·x[n−2]": a * dsp.delay(x, D), "y[n]": y}),
        hide_index=True,
    )
    st.markdown(
        "**2단계. 식을 뒤집기.** $y[n] = x[n] + 0.5\\,x[n-2]$를 $x[n]$에 대해 풀면 "
        "$x[n] = y[n] - 0.5\\,x[n-2]$입니다. 오른쪽의 $x[n-2]$는 두 칸 전에 이미 구한 값이므로, 앞에서부터 "
        "차례로 계산할 수 있습니다."
    )
    st.latex(r"\hat{x}[n] = y[n] - 0.5\,\hat{x}[n-2]")
    rows = []
    for k in range(6):
        prev = xh[k - 2] if k >= 2 else 0.0
        rows.append({"n": k, "y[n]": y[k], "x̂[n−2]": prev, "x̂[n] = y[n] − 0.5·x̂[n−2]": xh[k]})
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.markdown(
        "마지막 열이 처음의 $x[n]$과 똑같습니다. Echo를 만든 규칙($a = 0.5$, $D = 2$)을 **정확히 알았기 때문에** "
        "완전히 되돌릴 수 있었습니다. 이 규칙이 바로 distortion의 model입니다."
    )


def render() -> None:
    ui.key_idea(
        "**통화 중 울리는 내 목소리와 흐릿한 사진은 무엇이 같을까요?** 둘 다 원래 신호에 "
        "다른 시점이나 위치의 신호가 섞인 경우입니다. 섞이는 규칙을 알면 왜곡을 줄일 수 있습니다.",
        key="dist",
    )

    ui.heading("왜곡이 생기는 두 가지 예", "개념")
    st.markdown(
        "- **메아리**(echo) · 지금 소리에 조금 전 소리가 작게 섞입니다. 몇 초 늦게 돌아오는지 알아야 합니다.\n"
        "- **흐림**(blur) · 한 점에 모여야 할 빛이 주변 픽셀에 섞입니다. 어느 방향으로 얼마나 퍼졌는지 알아야 합니다."
    )
    _model_diagram()
    st.markdown(
        "이렇게 일정한 규칙에 따라 신호의 모양이 달라지는 현상을 **왜곡**(distortion)이라고 합니다. "
        "규칙을 거꾸로 적용하면 원래 신호에 가까워질 수 있지만, 함께 섞인 잡음까지 커질 수 있습니다."
    )

    ui.heading("메아리 실험 · echo를 식으로 지우기", "수식")
    ui.formula(
        r"y[n] = x[n] + a\,x[n-D] \qquad\Longrightarrow\qquad \hat{x}[n] = y[n] - a\,\hat{x}[n-D]",
        key="echo",
        symbols={
            "x[n]": "원래 signal",
            "y[n]": "echo가 낀 관측값",
            "a": "echo의 세기 (0과 1 사이)",
            "D": "echo의 지연 (sample 수)",
            r"\hat{x}[n]": "보정 결과. 이미 구한 $\\hat{x}[n-D]$를 써서 앞에서부터 차례로 계산",
        },
    )
    st.markdown(
        "왼쪽 식이 distortion의 model이고, 오른쪽 식은 그것을 $x[n]$에 대해 푼 것입니다. "
        "중요한 점은 오른쪽 식에 $a$와 $D$가 들어 있다는 것입니다. **Distortion의 규칙을 모르면 보정식을 쓸 수 없습니다.**"
    )
    _echo()

    ui.heading("사진 실험 · 점 하나가 퍼지는 모양", "개념")
    st.markdown(
        "Image의 blur도 '이웃과 섞인다'는 점에서 echo와 같은 종류의 식입니다. 섞이는 방식을 "
        "**point spread function**(PSF) $h$라고 합니다. 점 하나를 찍었을 때 그것이 어떻게 퍼지는지를 나타내는 "
        "작은 image입니다."
    )
    ui.formula(
        r"g[m, n] = \sum_{i}\sum_{j} h[i, j]\; f[m-i,\ n-j] \;+\; w[m, n]",
        key="blur",
        symbols={
            "f[m, n]": "원래의 선명한 image (알고 싶은 것)",
            "h[i, j]": "PSF. 가로로 $j$, 세로로 $i$만큼 떨어진 이웃이 섞이는 비율. 모두 더하면 1",
            "g[m, n]": "관측한 흐린 image",
            "w[m, n]": "noise",
        },
    )
    psf_g = dsp.psf_preview(dsp.gaussian_psf((64, 64), 2.0), 8)
    psf_m = dsp.psf_preview(dsp.motion_psf((64, 64), 11), 8)
    p1, p2, p3 = st.columns([1, 1, 3], vertical_alignment="center")
    p1.image(np.kron(psf_g / psf_g.max(), np.ones((8, 8))), caption="초점 흐림의 PSF (크기 2)", width="stretch")
    p2.image(np.kron(psf_m / psf_m.max(), np.ones((8, 8))), caption="흔들림의 PSF (거리 11)", width="stretch")
    p3.markdown(
        "초점이 흐리면 점이 둥글게 퍼지고, 카메라가 가로로 흔들리면 점이 가로 줄이 됩니다. "
        "흐린 image는 원본의 모든 점을 이 모양으로 바꿔서 겹쳐 놓은 것입니다. 보정은 이 겹침을 풀어내는 계산입니다. "
        "아래 simulator는 그 계산을 대신 해 줍니다. 어떻게 계산하는지보다 **무엇을 알아야 하고 어디서 "
        "실패하는지**에 집중하세요."
    )
    _deblur()

    ui.heading("왜 역필터는 잡음에 약할까요?", "수식")
    with ui.step(1, "Blur는 가는 무늬일수록 더 많이 줄인다", "db1"):
        st.markdown(
            "넓은 면은 이웃과 섞여도 값이 그대로지만, 가는 줄무늬는 밝은 줄과 어두운 줄이 섞여 회색이 됩니다. "
            "Test chart 아래쪽 줄무늬가 오른쪽(가는 쪽)부터 사라지는 것이 이것입니다. 무늬의 촘촘함마다 "
            "blur가 곱하는 배율을 $|H|$라 하면, 가는 무늬에서 $|H|$는 0에 가깝습니다."
        )
    with ui.step(2, "역필터는 줄어든 만큼 다시 곱한다", "db2"):
        st.markdown("관측값은 무늬마다 '배율이 곱해진 원본 + noise'입니다. 역필터는 이것을 $H$로 나눕니다.")
        st.latex(r"G = H\,F + W \qquad\Longrightarrow\qquad \hat{F} = \frac{G}{H} = F + \frac{W}{H}")
        st.markdown(
            "원본 $F$는 정확히 돌아오지만 noise가 $1/H$배가 됩니다. $|H|$가 $10^{-6}$인 무늬에서는 noise가 "
            "100만 배로 커집니다. 눈에 보이지 않던 noise가 image 전체를 덮는 이유입니다."
        )
    with ui.step(3, "정규화: 곱하는 배율에 상한을 둔다", "db3"):
        st.latex(r"\hat{F} = \frac{H^{*}}{|H|^{2} + \lambda}\; G")
        st.markdown(
            "$|H|$가 큰 곳(굵은 무늬)에서는 $\\lambda$가 무시되어 역필터와 같고, $|H|$가 작은 곳(가는 무늬)에서는 "
            "분모가 $\\lambda$에 막혀 배율이 커지지 못합니다. 가는 무늬를 일부 포기하는 대신 noise 증폭을 막습니다. "
            "아래에서 세 배율을 직접 비교해 보세요."
        )
        _gain_demo()
    ui.later(
        "여기서 $F, G, H$는 각 signal을 '무늬의 촘촘함(frequency)별 성분'으로 나타낸 것입니다. 이 표현이 "
        "<b>Fourier transform</b>이고 8강(Properties of Fourier Transforms)에서, $H$와 같은 "
        "<b>frequency response</b>는 12강에서 정식으로 배웁니다. 지금은 그래프를 읽을 수 있으면 충분합니다."
    )

    ui.heading("예제", "예제")
    with ui.example("예제. Echo를 손으로 넣고 지우기", expanded=True):
        _hand_example()

    ui.heading("확인 문제", "확인")
    quiz.ask(Q_ECHO)
    quiz.ask(Q_INVERSE)

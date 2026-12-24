"""Lecture 1, section 6: the philosophy of signal processing - models."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from lectures.lec01 import common as cm
from sp import diagram as dg
from sp import dsp, quiz, theme, ui

MAX_ORDER = 15


def _flow_diagram() -> None:
    b = dg.box(4, 14, 180, 64, "사전 지식", "물리, 생물학, 경험")
    b += dg.arrow(184, 46, 228, 46)
    b += dg.box(230, 14, 200, 64, "Model", "signal과 noise에 대한 가정", kind="bx-accent")
    b += dg.arrow(430, 46, 474, 46)
    b += dg.box(476, 14, 200, 64, "Algorithm", "model을 이용하는 계산 절차")
    b += dg.arrow(676, 46, 720, 46)
    b += dg.box(722, 14, 134, 64, "결과", "좋고 나쁨이 갈린다")
    dg.render(
        b, 860, 92, "사전 지식에서 model을 세우고, model에서 algorithm을 만들어 결과를 얻는 흐름도", max_width=900
    )


# --------------------------------------------------------------------------
# A wrong model gives a wrong answer
# --------------------------------------------------------------------------
@st.fragment
def _wrong_model() -> None:
    with ui.sim("같은 데이터, 정반대의 model", "wrongmodel"):
        c1, c2 = st.columns([2, 1], vertical_alignment="bottom")
        belief = c1.segmented_control(
            "내가 믿는 model",
            ["Signal은 천천히 변하는 부분이다", "Signal은 빠르게 변하는 부분이다"],
            default="Signal은 천천히 변하는 부분이다",
            key="md_belief",
            required=True,
            persist_state="session",
        )
        M = c2.slider("평균 창 길이 M (sample)", 3, 21, 7, 2, key="md_m", persist_state="session")
        t, s, x, _ = cm.ecg_case(0.12, seed=2, duration=3.0)
        smooth = dsp.moving_average(x, M)
        slow = belief.startswith("Signal은 천천히")
        y = smooth if slow else x - smooth
        fig = theme.figure(
            height=420,
            rows=2,
            xtitle="시간 t (s)",
            vertical_spacing=0.1,
            row_titles=["측정값 (mV)", "내 algorithm의 결과 (mV)"],
        )
        theme.line(fig, t, x, "측정값 x[n]", theme.RAW, width=1, row=1, unit="mV")
        theme.line(fig, t, s, "실제 ECG s[n]", theme.SIG, row=1, unit="mV")
        theme.line(fig, t, y, "결과 y[n]", theme.OUT, row=2, unit="mV")
        fig.update_yaxes(range=[-0.6, 1.3])
        theme.show(fig, "md_wrong")
        sl = slice(cm.ECG_MARGIN, -cm.ECG_MARGIN)
        st.latex(r"y[n] = \text{MA}_M\{x\}[n]" if slow else r"y[n] = x[n] - \text{MA}_M\{x\}[n]")
        ui.metrics(
            [
                ("결과의 SNR", ui.fmt_db(dsp.snr_db(s[sl], y[sl])), "실제 ECG s[n]을 기준으로 잰 값"),
                ("측정값의 SNR", ui.fmt_db(dsp.snr_db(s[sl], x[sl]))),
            ]
        )
        if slow:
            st.markdown(
                "천천히 변하는 부분만 남겼더니 실제 ECG에 가까운 파형이 나왔습니다. Model이 현실과 맞았기 때문입니다."
            )
        else:
            st.markdown(
                "빠르게 변하는 부분만 남겼더니 **noise만** 나왔습니다. 계산은 한 줄도 틀리지 않았습니다. "
                "틀린 것은 '무엇이 signal인가'에 대한 가정입니다. 좋지 않은 model은 좋지 않은 결과를 냅니다."
            )
        ui.data_note("합성 ECG에 표준편차 0.12 mV의 white noise를 더한 데이터입니다.")


# --------------------------------------------------------------------------
# Complexity versus performance
# --------------------------------------------------------------------------
def _truth(t):
    return np.exp(-2.0 * t) * np.sin(2.0 * np.pi * 1.5 * t) + 0.3 * t


@st.fragment
def _complexity() -> None:
    seed = st.session_state.setdefault("md_seed", 0)
    with ui.sim("복잡한 model이 항상 더 좋을까", "complexity"):
        c1, c2, c3, c4 = st.columns([1.2, 1.1, 1.1, 0.9], vertical_alignment="bottom")
        p = c1.slider(
            "Model의 차수 p",
            0,
            MAX_ORDER,
            3,
            key="md_p",
            persist_state="session",
            help="p차 다항식. 정해야 할 계수는 p + 1개입니다.",
        )
        sigma = c2.slider("Noise 크기 σ", 0.0, 0.5, 0.15, 0.05, key="md_sigma", persist_state="session")
        N = c3.slider("측정한 sample 수 N", 16, 80, 30, 2, key="md_n", persist_state="session")
        with c4:
            if st.button("새 noise 뽑기", key="md_new", icon=":material/casino:"):
                st.session_state["md_seed"] = seed = seed + 1

        t = np.linspace(0.0, 1.0, N)
        s = _truth(t)
        rng = np.random.default_rng(100 + seed)
        y = s + sigma * rng.standard_normal(N)
        coef = dsp.ls_fit(dsp.legendre_design(t, p), y)
        tf = np.linspace(0.0, 1.0, 401)
        fit_fine = dsp.legendre_design(tf, p) @ coef
        fit = dsp.legendre_design(t, p) @ coef

        fig = theme.figure(height=350, xtitle="시간 t", ytitle="값")
        theme.dots(fig, t, y, "측정값 (signal + noise)", theme.RAW, size=7)
        theme.line(fig, tf, _truth(tf), "실제 signal", theme.SIG)
        theme.line(fig, tf, np.clip(fit_fine, -3, 3), f"{p}차 model이 맞춘 곡선", theme.OUT)
        fig.update_yaxes(range=[-1.0, 1.25])
        fig.update_layout(hovermode="closest")
        theme.show(fig, "md_fit")
        ui.metrics(
            [
                ("정해야 할 계수", f"{p + 1}개"),
                ("측정값과의 오차 (RMS)", f"{dsp.rmse(fit, y):.3f}", "곡선이 측정값을 얼마나 잘 지나가는가"),
                (
                    "실제 signal과의 오차 (RMS)",
                    f"{dsp.rmse(fit, s):.3f}",
                    "우리가 정말 줄이고 싶은 값. 현실에서는 알 수 없습니다",
                ),
            ]
        )

        st.markdown("**차수에 따른 오차: 무엇이 줄고 무엇이 느는가**")
        orders, bias2, var, e_true, e_data = dsp.expected_fit_errors(t, s, sigma, MAX_ORDER)
        fig2 = theme.figure(height=360, xtitle="Model의 차수 p", ytitle="평균 제곱 오차 (기대값, log 눈금)")
        theme.line(fig2, orders, e_data, "측정값과의 오차", theme.AUX, fmt=".4f", dash="5px,3px")
        theme.line(fig2, orders, var, "Noise를 따라가서 생기는 오차", theme.RAW, fmt=".4f")
        theme.line(fig2, orders, bias2, "Model이 단순해서 생기는 오차", theme.SIG, fmt=".4f")
        theme.line(fig2, orders, e_true, "실제 signal과의 오차 (합계)", theme.OUT, width=2.6, fmt=".4f")
        theme.dots(fig2, [p], [e_true[p]], "지금 p", theme.OUT, size=12, fmt=".4f", showlegend=False)
        best = int(np.argmin(e_true))
        theme.ref_vline(fig2, best, f"가장 좋은 차수 p = {best}")
        lo = max(float(e_true.min()) / 8.0, 1e-7)
        hi = float(max(e_true.max(), e_data.max())) * 1.6
        fig2.update_yaxes(
            type="log",
            range=[float(np.log10(lo)), float(np.log10(hi))],
            dtick=1,
            exponentformat="power",
            zeroline=False,
        )
        fig2.update_xaxes(dtick=1)
        theme.show(
            fig2,
            "md_errors",
            table=lambda: pd.DataFrame(
                {
                    "p": orders,
                    "측정값과의 오차": e_data.round(5),
                    "noise를 따라간 오차": var.round(5),
                    "단순해서 생긴 오차": bias2.round(5),
                    "실제 signal과의 오차": e_true.round(5),
                }
            ),
        )
        st.caption(
            "'측정값과의 오차'는 차수를 올릴수록 계속 줄어듭니다. 그래서 측정값만 보면 복잡한 model이 좋아 보입니다. "
            "그러나 '실제 signal과의 오차'는 어느 차수부터 다시 커집니다. 곡선이 noise까지 따라가기 시작하기 "
            "때문입니다. 이 곡선들은 noise를 무수히 다시 뽑았을 때의 평균값입니다. 세로축은 한 칸이 10배인 "
            "log 눈금입니다."
        )
        ui.data_note("합성 데이터: 감쇠하는 sinusoid에 완만한 기울기를 더한 곡선을 실제 signal로 두었습니다.")
    ui.try_it(
        [
            "차수를 **0, 1, 2**로 두어 보세요. Model이 너무 단순해서 실제 signal의 굴곡을 따라가지 못합니다.",
            "차수를 **5 근처**로 올리세요. 곡선이 실제 signal과 거의 겹칩니다.",
            "차수를 **15**까지 올리세요. 곡선이 측정값 하나하나를 쫓아가며 출렁입니다. '측정값과의 오차'는 "
            "가장 작은데 '실제 signal과의 오차'는 오히려 큽니다.",
            "Noise를 **0**으로 내려 보세요. Noise가 없으면 복잡한 model이 손해 볼 일이 없습니다. "
            "반대로 noise를 키우면 가장 좋은 차수가 낮아집니다.",
            "Sample 수 N을 늘려 보세요. 데이터가 많으면 복잡한 model도 감당할 수 있습니다.",
        ],
        key="complexity",
    )


# --------------------------------------------------------------------------
# Least squares by hand
# --------------------------------------------------------------------------
def _line_example() -> None:
    t = np.array([0.0, 1.0, 2.0])
    y = np.array([1.0, 2.0, 4.0])
    A = np.column_stack([np.ones(3), t])
    a0, a1 = dsp.ls_fit(A, y)
    fit = a0 + a1 * t
    res = y - fit
    st.markdown(
        "세 번 측정해서 $(t, y) = (0, 1),\\ (1, 2),\\ (2, 4)$를 얻었습니다. 직선 model $y = a_0 + a_1 t$의 "
        "계수를, 측정값과의 차이를 제곱해서 더한 값이 가장 작도록 정하세요."
    )
    c1, c2 = st.columns([1.25, 1], vertical_alignment="center")
    with c2:
        fig = theme.figure(height=300, xtitle="t", ytitle="y", hover=False)
        tt = np.linspace(-0.2, 2.2, 50)
        theme.line(fig, tt, a0 + a1 * tt, "맞춘 직선", theme.OUT)
        for ti, yi, fi in zip(t, y, fit):
            fig.add_shape(
                type="line", x0=ti, x1=ti, y0=fi, y1=yi, line=dict(color=theme.REF, width=1.5, dash="3px,3px")
            )
        theme.dots(fig, t, y, "측정값", theme.RAW, size=10)
        fig.add_annotation(
            x=1.0, y=(y[1] + fit[1]) / 2, text="residual", showarrow=False, xanchor="left", xshift=6, font=dict(size=12)
        )
        theme.show(fig, "md_line")
    with c1:
        st.markdown("**1단계. 줄이려는 양을 쓴다.** 점마다 세로 방향의 차이(residual)를 제곱해서 더합니다.")
        st.latex(r"E(a_0, a_1) = \sum_{n=1}^{3}\big(y_n - a_0 - a_1 t_n\big)^2")
        st.markdown("**2단계. $a_0$, $a_1$로 미분해서 0으로 둔다.** 계수에 대한 연립방정식 두 개가 나옵니다.")
        st.latex(
            r"\begin{aligned} 3a_0 + \big(\textstyle\sum t_n\big)a_1 &= \textstyle\sum y_n \\"
            r" \big(\textstyle\sum t_n\big)a_0 + \big(\textstyle\sum t_n^2\big)a_1 &= \textstyle\sum t_n y_n \end{aligned}"
            r"\quad\Longrightarrow\quad"
            rf"\begin{{aligned}} 3a_0 + {t.sum():g}a_1 &= {y.sum():g} \\ {t.sum():g}a_0 + {np.sum(t**2):g}a_1 &= {np.sum(t * y):g} \end{{aligned}}"
        )
    st.markdown("**3단계. 푼다.**")
    st.latex(rf"a_0 = \tfrac{{5}}{{6}} \approx {a0:.3f}, \qquad a_1 = \tfrac{{3}}{{2}} = {a1:.1f}")
    st.dataframe(
        pd.DataFrame({"t": t, "측정값 y": y, "직선의 값": fit.round(3), "residual": res.round(3)}),
        hide_index=True,
    )
    st.markdown(
        f"Residual을 제곱해서 더하면 {np.sum(res**2):.3f}입니다. 2차식 $y = a_0 + a_1 t + a_2 t^2$을 쓰면 점이 "
        "세 개이고 계수도 세 개라서 세 점을 정확히 지나고 이 값이 0이 됩니다. 그렇다고 2차식이 더 옳다는 뜻은 "
        "아닙니다. 측정값에 noise가 있었다면, 정확히 지나는 곡선은 noise까지 그대로 따라간 것입니다."
    )


Q_COMPLEX = quiz.Choice(
    qid="l1_model_complex",
    prompt="Noise가 큰 데이터에서, 계수가 많은 복잡한 model이 단순한 model보다 실제 signal에서 **더 멀어지는** "
    "일이 생깁니다. 이유로 가장 알맞은 것은 무엇입니까?",
    options=(
        "복잡한 model은 계산 시간이 오래 걸려서 중간에 오차가 쌓이기 때문에",
        "복잡한 model은 미세한 변화까지 표현할 수 있어서, 측정값의 noise까지 signal인 것처럼 따라가기 때문에",
        "복잡한 model은 측정값과의 오차가 단순한 model보다 항상 크기 때문에",
        "Noise가 크면 least squares 방법 자체를 쓸 수 없기 때문에",
    ),
    answer=1,
    explain="복잡한 model일수록 측정값과의 오차는 오히려 작습니다. 문제는 그 '잘 맞음' 속에 noise를 따라간 몫이 "
    "들어 있다는 것입니다. 계수가 $p + 1$개이면 noise 때문에 생기는 오차가 $\\sigma^2 (p+1)/N$으로 "
    "계수 수에 비례해서 커집니다.",
    hint="Simulator에서 차수를 15로 올렸을 때 곡선이 어떻게 움직였는지 떠올려 보세요.",
    level="상",
)
Q_WHICH = quiz.Choice(
    qid="l1_model_which",
    prompt="다음 중 이 강의에서 말하는 **model**이 아닌 것은 무엇입니까?",
    options=(
        '"심장의 전기 활동은 시간에 따라 매끄럽게 변한다"',
        '"흐린 image는 원본의 각 점이 PSF 모양으로 퍼져서 겹친 것이다"',
        '"Echo의 지연은 $2R/c$이고 frequency는 $2vf_c/c$만큼 변한다"',
        '"측정해서 저장해 둔 ECG sample 2160개"',
    ),
    answer=3,
    explain="앞의 셋은 signal이나 distortion이 어떻게 생겼는지에 대한 가정으로, 사전 지식에서 나왔습니다. "
    "마지막은 데이터 자체입니다. 데이터는 model이 아니며, model이 있어야 그 데이터에서 무엇이 signal인지 "
    "가려낼 수 있습니다.",
    hint="Model은 측정하기 전에도 말할 수 있는 것입니다.",
)


def render() -> None:
    ui.key_idea(
        "**Signal processing을 이끄는 생각은 model입니다.** 무엇이 signal이고 무엇이 noise인지는 데이터에 "
        "적혀 있지 않습니다. 물리나 생물학 같은 사전 지식으로 model을 세우고, 그 model을 이용하는 algorithm을 "
        "만듭니다. Model이 현실과 다르면 결과가 나빠지고, model이 복잡하다고 항상 좋아지지도 않습니다.",
        key="model",
    )

    ui.heading("세 문제에 숨어 있던 model", "개념")
    st.markdown("앞의 세 section을 돌아보면, 매번 계산을 시작하기 전에 '이럴 것이다'라는 가정을 먼저 세웠습니다.")
    _flow_diagram()
    st.markdown(
        "| 문제 | 사전 지식 | Model | 그 model을 이용한 algorithm |\n|---|---|---|---|\n"
        "| Noise 제거 | 생물학: 심장 근육의 활동 | 실제 ECG는 매끄럽게 변하고 noise는 sample마다 튄다 | Moving average |\n"
        "| Distortion 보정 | 광학: 빛이 퍼지는 방식 | 흐린 image는 원본과 PSF가 겹친 것이다 | (정규화) 역필터 |\n"
        "| 정보 추출 | 물리: 전파의 속도, Doppler 효과 | 지연은 $2R/c$, frequency 변화는 $2vf_c/c$ | 후보와의 inner product |"
    )
    st.markdown(
        "Model은 signal과 그 밖의 것을 **구분하는 기준**입니다. 그래서 model을 고르는 일이 algorithm을 "
        "고르는 일보다 먼저입니다. Model에는 두 가지 주의할 점이 있습니다."
    )

    ui.heading("주의 1. Model이 틀리면 결과도 틀린다", "Simulator")
    st.markdown(
        "같은 ECG 데이터에 정반대의 model 두 개를 적용해 봅니다. 하나는 '매끄러운 부분이 signal'이라고 믿고, "
        "다른 하나는 '거친 부분이 signal'이라고 믿습니다. 두 algorithm 모두 moving average를 쓰는 올바른 계산입니다."
    )
    _wrong_model()

    ui.heading("주의 2. 복잡한 model이 항상 좋지는 않다", "개념")
    st.markdown(
        "Model에는 단순한 것과 복잡한 것이 있습니다. 예를 들어 어떤 signal을 다항식으로 나타낸다면 "
        "다음 둘 중에서 고를 수 있습니다."
    )
    cl, cr = st.columns(2)
    with cl:
        ui.formula(r"y[n] = a_0 + a_1 t_n", key="simple", title="단순한 model: 계수 2개")
    with cr:
        ui.formula(
            r"y[n] = a_0 + a_1 t_n + a_2 t_n^2 + \cdots + a_{12} t_n^{12}",
            key="complex",
            title="복잡한 model: 계수 13개",
        )
    st.markdown(
        "복잡한 model은 두 가지 값을 치릅니다. 첫째는 **계산량**입니다. 정해야 할 계수가 많을수록 계산이 늘어납니다. "
        "둘째는 **정확도**인데, 여기에는 반전이 있습니다. 복잡한 model은 더 정확할 수 '있지만', 데이터에 noise가 "
        "있으면 그렇지 않습니다. 미세한 변화까지 표현하는 능력이 noise를 만나면, noise를 signal로 착각하기 때문입니다."
    )
    _complexity()

    ui.heading("계수는 어떻게 정하는가: least squares", "수식")
    st.markdown(
        "위 simulator가 곡선을 맞춘 방법입니다. Model이 만든 값과 측정값의 차이를 모두 제곱해서 더한 뒤, "
        "그 합이 가장 작아지는 계수를 고릅니다."
    )
    ui.formula(
        r"\hat{\mathbf{a}} = \arg\min_{\mathbf{a}} \sum_{n=1}^{N}\Big(y_n - \sum_{k=0}^{p} a_k\,t_n^{\,k}\Big)^{2}"
        r" \qquad\Longrightarrow\qquad \mathbb{E}\big[\text{실제 signal과의 오차}\big]"
        r" = \underbrace{b_p^{2}}_{\text{model이 단순해서}} + \underbrace{\frac{\sigma^{2}(p+1)}{N}}_{\text{noise를 따라가서}}",
        key="ls",
        symbols={
            "y_n": "$n$번째 측정값. $t_n$은 그 측정 시각",
            "a_k": "정해야 할 계수 ($p + 1$개)",
            "b_p^{2}": "$p$차 다항식으로는 아무리 해도 표현할 수 없는 부분의 크기. $p$가 커지면 줄어든다",
            r"\sigma^{2}(p+1)/N": "noise 때문에 계수가 흔들려서 생기는 오차. 계수가 많을수록, 데이터가 적을수록 크다",
        },
    )
    st.markdown(
        "오른쪽 식이 simulator의 두 번째 그래프입니다. 첫 항은 차수를 올리면 줄고 둘째 항은 늘어납니다. "
        "Noise 제거에서 평균 창 길이 $M$을 고를 때 본 구조와 같습니다. **좋은 처리는 늘 이런 두 오차 사이의 "
        "균형점을 찾는 일입니다.**"
    )

    ui.heading("예제", "예제")
    with ui.example("예제. 점 세 개에 직선을 least squares로 맞추기", expanded=True):
        _line_example()

    ui.heading("확인 문제", "확인")
    quiz.ask(Q_COMPLEX)
    quiz.ask(Q_WHICH)

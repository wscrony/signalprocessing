"""Lecture 1, section 8: summary sheet."""

from __future__ import annotations

import streamlit as st

from lectures.lec01 import common as cm
from sp import course, ui


def render() -> None:
    ui.key_idea(
        "1. **Signal**은 물리량이 시간이나 공간에 따라 변하는 모습이고, 함수 $x(t)$, $x[n]$, $f[m, n]$으로 씁니다.\n"
        "2. **Signal processing**은 signal의 특성을 바꾸거나 그 안의 정보를 꺼냅니다. 대표 문제는 "
        "noise 제거, distortion 보정, 정보 추출입니다.\n"
        "3. 어떤 처리든 **model**에서 출발합니다. Model은 사전 지식에서 나오고, 틀리거나 지나치게 복잡하면 "
        "결과가 나빠집니다.\n"
        "4. 이것을 적는 언어는 **수학**이고, 그 중심에 inner product가 있습니다.",
        key="sum",
        label="네 문장으로 줄이면",
    )

    ui.heading("핵심 식 한눈에 보기")
    st.markdown(
        "| 주제 | 식 | 읽는 법 |\n|---|---|---|\n"
        "| Sampling | $x[n] = x(nT_s),\\ f_s = 1/T_s$ | $T_s$초마다 값을 하나씩 읽어 숫자열로 만든다 |\n"
        "| System | $y[n] = T\\{x[n]\\}$ | Signal을 넣으면 signal이 나오는 규칙 |\n"
        "| 측정의 model | $x[n] = s[n] + w[n]$ | 측정값 = 실제 signal + noise |\n"
        "| Moving average | $y[n] = \\frac{1}{M}\\sum_{k=-L}^{L} x[n-k]$ | 이웃 $M$개의 평균. Noise 분산이 $\\sigma^2/M$으로 준다 |\n"
        "| SNR | $10\\log_{10}\\dfrac{\\sum s[n]^2}{\\sum (x[n]-s[n])^2}$ dB | Signal과 noise의 power 비율 |\n"
        "| Echo와 그 보정 | $y[n] = x[n] + a\\,x[n-D]$ 이면 $\\hat{x}[n] = y[n] - a\\,\\hat{x}[n-D]$ | 규칙을 알면 거꾸로 풀 수 있다 |\n"
        "| Blur | $g[m,n] = \\sum_i\\sum_j h[i,j]\\,f[m-i,n-j] + w[m,n]$ | 각 pixel이 PSF 비율로 이웃과 섞인다 |\n"
        "| 정규화 역필터 | $\\hat{F} = \\dfrac{H^{*}}{\\lvert H\\rvert^{2} + \\lambda}\\,G$ | 되돌리되, 곱하는 배율에 상한을 둔다 |\n"
        "| Radar 거리 | $R = c\\tau/2$ | 왕복 시간에서 거리 |\n"
        "| Radar 속도 | $v = c f_d/(2 f_c)$ | Frequency 변화에서 속도 |\n"
        "| 닮은 정도 | $c[\\ell] = \\sum_n r[n+\\ell]\\,p[n]$ | 겹쳐 놓고 곱해서 더한다. 최대인 곳이 답 |\n"
        "| Least squares의 기대 오차 | $b_p^2 + \\sigma^2(p+1)/N$ | 단순해서 생기는 오차 + noise를 따라가서 생기는 오차 |\n"
        "| Inner product | $\\langle\\mathbf{x},\\mathbf{y}\\rangle = \\sum_n x[n]y[n] = \\lVert\\mathbf{x}\\rVert\\lVert\\mathbf{y}\\rVert\\cos\\theta$ | 두 signal이 닮은 정도 |\n"
        "| 평균의 불확실성 | $\\operatorname{std}(\\bar{x}) = \\sigma/\\sqrt{N}$ | $N$번 평균 내면 $\\sqrt{N}$배 정밀해진다 |"
    )

    ui.heading("세 번 되풀이된 한 가지 구조")
    st.markdown(
        "세 simulator에서 조절한 값은 달랐지만, 그래프의 모양은 같았습니다. 한쪽 오차를 줄이면 다른 쪽 오차가 "
        "늘어나고, 가장 좋은 값은 그 사이 어딘가에 있었습니다.\n\n"
        "| 조절한 값 | 너무 작으면 | 너무 크면 |\n|---|---|---|\n"
        "| Moving average의 길이 $M$ | Noise가 그대로 남는다 | Signal까지 뭉개진다 |\n"
        "| 정규화 세기 $\\lambda$ | Noise가 증폭된다 | Blur가 풀리지 않는다 |\n"
        "| Model의 차수 $p$ | Signal의 굴곡을 못 따라간다 | Noise까지 따라간다 |\n\n"
        "어느 쪽으로 얼마나 가야 하는지는 **noise가 얼마나 큰지**에 달려 있었고, 그것을 판단하게 해 주는 것이 "
        "model과 statistics였습니다. 이 구조는 앞으로도 계속 나옵니다."
    )

    ui.heading("용어 정리")
    st.markdown(
        "| 용어 | 뜻 |\n|---|---|\n"
        "| Signal | 물리량이 시간이나 공간에 따라 변하는 모습. 독립 변수의 함수 |\n"
        "| Continuous-time / discrete-time | 모든 순간에 값이 있는 signal $x(t)$ / 정수 번호마다 값이 있는 signal $x[n]$ |\n"
        "| Sampling, sampling rate $f_s$ | 일정한 간격으로 값을 읽는 일, 1초에 읽는 횟수 |\n"
        "| System | Input signal을 output signal로 바꾸는 규칙 |\n"
        "| Noise | 측정에 끼어든, 예측할 수 없는 원치 않는 성분 |\n"
        "| White noise | Sample마다 독립이고 평균 0, 분산이 같은 noise |\n"
        "| SNR | Signal-to-noise ratio. Signal과 noise의 power 비율 (dB) |\n"
        "| Moving average | 이웃한 sample 여러 개의 평균으로 output을 만드는 system |\n"
        "| Distortion | Signal이 system을 지나며 규칙적으로 모양이 바뀐 것 |\n"
        "| Point spread function (PSF) | 점 하나가 blur 때문에 퍼지는 모양 |\n"
        "| 역필터 / 정규화 | Distortion의 규칙을 거꾸로 적용하는 처리 / 그때 noise 증폭을 막는 장치 |\n"
        "| Time delay, Doppler shift | Echo가 돌아오는 데 걸린 시간, 움직이는 표적 때문에 생긴 frequency 변화 |\n"
        "| Model | Signal, noise, distortion이 어떻게 생겼는지에 대한 가정. 사전 지식에서 나온다 |\n"
        "| Least squares | 측정값과의 차이의 제곱합이 가장 작도록 model의 계수를 정하는 방법 |\n"
        "| Inner product | 두 signal을 같은 자리끼리 곱해서 더한 값. 닮은 정도를 잰다 |\n"
        "| Orthogonal | Inner product가 0인 관계 |"
    )

    ui.heading("스스로 설명해 보기")
    st.markdown(
        "화면에서 눈을 떼고 아래 질문에 소리 내어 답해 보세요. 막히는 질문이 있으면 해당 section으로 돌아가 simulator를 "
        "다시 만져 보는 것이 가장 빠릅니다.\n\n"
        "1. Noise와 distortion은 무엇이 다른가요? 각각 예를 하나씩 들어 보세요.\n"
        "2. Moving average의 길이 $M$을 키우면 좋아지는 것과 나빠지는 것은 무엇인가요?\n"
        "3. Blur의 규칙을 정확히 아는데도 역필터가 실패하는 이유는 무엇인가요?\n"
        "4. Radar는 noise에 묻혀 보이지 않는 echo의 도착 시간을 어떻게 찾나요?\n"
        "5. 측정값에 더 잘 맞는 model이 더 좋은 model이 아닐 수 있는 이유는 무엇인가요?\n"
        "6. Inner product가 '닮은 정도'를 잰다는 말을 식으로 설명해 보세요."
    )

    ui.heading("다음 강의")
    nxt = course.lecture(2)
    st.markdown(
        f"다음은 **{nxt.number}강 {nxt.title}**, 그리고 **3강 {course.lecture(3).title}**로 이어집니다. "
        "두 강의 페이지는 준비 중입니다. 그 전에 마지막 section의 quiz로 이번 강의를 점검해 보세요."
    )
    ui.jump_button("Quiz 풀러 가기", cm.KEY, cm.QUIZ, "sum_go_quiz")

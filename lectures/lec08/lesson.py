"""Inspect Fourier properties with sampled DTFTs and short DFTs."""

import numpy as np
import streamlit as st

from sp import theme
from sp.lesson import Lesson, Topic
from sp.quiz import Choice, Numeric


def shift_spectra(delay):
    x = np.array([1.0, 2.0, 1.0])
    w = np.linspace(-np.pi, np.pi, 257)
    n = np.arange(x.size)
    X = np.exp(-1j * np.outer(w, n)) @ x
    Y = np.exp(-1j * np.outer(w, n + delay)) @ x
    return w, X, Y


def _shift():
    d = st.slider("지연 d (표본)", 0, 6, 2, key="l08a_d", persist_state="session")
    w, X, Y = shift_spectra(d)
    n = np.arange(9)
    fig = theme.figure(height=218, xtitle="표본 번호 n", ytitle="신호값")
    theme.stems(fig, n, np.pad([1, 2, 1], (0, 6)), "원래 신호", theme.SIG, size=12)
    theme.dots(fig, n, np.pad([1, 2, 1], (d, 6 - d)), "지연한 신호", theme.OUT, size=8, symbol="diamond")
    fig.update_xaxes(dtick=1)
    theme.show(fig, "l08a_time")
    st.caption(
        f"세 값 [1, 2, 1]의 위치는 {d}, {d + 1}, {d + 2}번입니다. 나머지 값은 0입니다. 아래에서 변환 결과를 비교합니다."
    )
    valid = np.abs(X) > 1e-9
    phase = np.full(w.size, np.nan)
    phase[valid] = np.angle(Y[valid] / X[valid]) / np.pi
    fig = theme.figure(height=438, rows=2, xtitle="각주파수 ω / π", row_titles=["크기", "위상차 / π"])
    theme.line(fig, w / np.pi, abs(X), "원래 크기", theme.SIG, width=4, row=1)
    theme.line(fig, w / np.pi, abs(Y), "지연 후 크기", theme.OUT, dash="dot", row=1)
    theme.dots(fig, w / np.pi, phase, "위상차", theme.AUX, size=5, row=2)
    theme.show(fig, "l08a_plot")
    k = int(np.argmin(abs(w - np.pi / 4)))
    phase_at_k = phase[k] if d else 0.0
    st.markdown(
        f"두 크기의 최대 차이는 **{np.max(abs(abs(Y) - abs(X))):.1e}**로 계산 오차 수준입니다. "
        f"각주파수 π/4에서 위상차는 {(-d) / 4:g}π이며, 그림에서는 **{phase_at_k:.2f}π**로 읽힙니다."
    )
    st.caption(
        "위상차는 −π부터 π 사이에서 표시합니다. 예를 들어 −5π/4에 한 바퀴인 2π를 더하면 3π/4가 됩니다. 경계를 지날 때 표시값이 뛰어도 방향은 이어집니다. 양 끝에서는 크기가 0이라 위상차를 표시하지 않습니다."
    )


N = 16


def modulated(m, real):
    n = np.arange(N)
    x = np.cos(2 * np.pi * 2 * n / N)
    carrier = np.exp(2j * np.pi * m * n / N)
    return np.fft.fft(x), np.fft.fft(x * (carrier.real if real else carrier))


def _modulation():
    m = st.slider("옮길 칸 수 m", 0, 15, 3, key="l08b_m", persist_state="session")
    real = st.toggle("실수 코사인을 곱하기", key="l08b_real", persist_state="session")
    X, Y = modulated(m, real)
    k = np.arange(N)
    fig = theme.figure(rows=2, height=415, row_titles=["원래 크기", "곱한 뒤 크기"], xtitle="주파수 칸 k", legend=False)
    theme.stems(fig, k, abs(X) / N, "원래 크기", theme.SIG, row=1)
    theme.stems(fig, k, abs(Y) / N, "곱한 뒤", theme.OUT, row=2)
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(range=[-0.04, 0.58])
    theme.show(fig, "l08b_plot")
    peaks = np.flatnonzero(abs(Y) > 1e-9)
    st.markdown("**결과**  " + " · ".join(f"{i}번 칸 {abs(Y[i]) / N:.2f}" for i in peaks))
    st.caption(
        "세로축은 비교를 위해 DFT 크기를 16으로 나눈 값입니다. "
        + (
            "양쪽으로 m만큼 옮긴 뒤 각각 절반을 더합니다. 겹치면 복소수끼리 먼저 더합니다."
            if real
            else f"2번은 {(2 + m) % N}번, 음의 주파수를 나타내는 14번은 {(14 + m) % N}번으로 갑니다. 16에서 0으로 돌아옵니다."
        )
    )


def convolve_fft(size):
    x = np.array([1.0, 2.0, 0.0, 1.0])
    h = np.array([1.0, -1.0, 2.0])
    y = np.convolve(x, h)
    z = np.fft.ifft(np.fft.fft(x, size) * np.fft.fft(h, size)).real
    return y, z


def _padding():
    size = st.slider("DFT 길이 N", 4, 9, 4, key="l08c_n", persist_state="session")
    y, z = convolve_fft(size)
    st.caption("입력 x = [1, 2, 0, 1]과 필터 h = [1, −1, 2]를 사용합니다. 첫 값의 번호는 0입니다.")
    fig = theme.figure(xtitle="표본 번호 n", ytitle="출력값")
    theme.stems(fig, np.arange(len(y)), y, "직접 계산", theme.SIG, size=12)
    theme.dots(fig, np.arange(size), z, "DFT로 계산", theme.OUT, size=8, symbol="diamond")
    fig.update_xaxes(dtick=1)
    theme.show(fig, "l08c_plot")
    if size < len(y):
        st.markdown("**끝부분이 앞으로 돌아옵니다.**")
        for k in range(size, len(y)):
            i = k - size
            st.markdown(f"{k}번 값이 {i}번으로 돌아옵니다. $y[{i}]+y[{k}]={y[i]:g}+({y[k]:g})={z[i]:.1f}$")
    else:
        err = np.max(abs(z - np.pad(y, (0, size - len(y)))))
        st.markdown(f"**겹치는 꼬리가 없습니다.** 길이를 맞춘 두 결과의 최대 차이는 {err:.1e}입니다.")
    st.caption(
        f"시간 영역 에너지 {np.sum(z * z):.3f} · 주파수 영역 에너지 합을 N으로 나눈 값 {np.sum(abs(np.fft.fft(z)) ** 2) / size:.3f}. 두 값이 같아도 선형 합성곱과 일치하는지는 별도로 확인해야 합니다."
    )


LESSON = Lesson(
    number=8,
    title="푸리에 변환의 성질로 결과 예측하기",
    lead="녹음 앞에 무음을 넣었는데 주파수별 크기가 그대로입니다. 녹음 시각에 대한 정보는 어디로 갔을까요?",
    topics=(
        Topic(
            title="시간 이동과 위상",
            idea="신호 전체를 늦추면 각 주파수의 크기는 유지되고 위상이 주파수에 비례해 회전합니다.",
            theory=r"유한한 이산 신호의 **이산 시간 푸리에 변환(DTFT)**은 $X(\omega)=\sum_n x[n]e^{-j\omega n}$입니다. 각 표본에 회전하는 복소수를 곱해 더합니다. 이 강의의 $\omega$는 5강의 $\Omega$와 같은 양입니다. 단위는 표본당 라디안이며 $2\pi$마다 변환값이 반복됩니다. 합이므로 입력의 선형 결합은 변환에도 그대로 적용됩니다.",
            formula=r"x[n-d]\ \longleftrightarrow\ e^{-j\omega d}X(\omega)",
            symbols={r"d": "정수 지연량", r"j": "제곱이 −1인 허수 단위", r"X(\omega)": "각주파수 ω에서의 복소수 계수"},
            steps=(
                r"변환식에 $x[n-d]$를 넣고 $m=n-d$로 바꿉니다.",
                r"$e^{-j\omega(m+d)}=e^{-j\omega d}e^{-j\omega m}$에서 첫 항을 합 밖으로 꺼냅니다.",
                r"밖으로 나온 항의 크기는 1입니다. 따라서 크기는 같고 원래 계수가 0이 아닌 곳에서 위상차는 $-\omega d$입니다. 이때 신호의 끝을 잘라 버리면 안 됩니다.",
            ),
            example=r"$x=[1,2,1]$의 첫 표본을 0번으로 둡니다. $\omega=\pi/2$에서 $X=1-2j-1=-2j$입니다. 두 칸 늦추면 $e^{-j\pi}=-1$을 곱해 $2j$가 되고 크기는 모두 2입니다.",
            lab_title="크기가 같은 두 스펙트럼의 위상차 읽기",
            lab=_shift,
            tasks=(
                "지연을 0에서 2로 바꿀 때 시간 신호와 주파수별 크기가 각각 어떻게 될지 예상하세요.",
                "지연을 5로 늘려 위상차가 경계를 몇 번 지나는지 확인하세요.",
            ),
            check=Numeric(
                "l08_ca",
                r"3칸 지연할 때 $\omega=\pi/6$에서 위상차를 π의 배수로 쓰면 계수는? 이 주파수의 크기는 양수입니다.",
                -0.5,
                0.001,
                r"$-3\pi/6=-0.5\pi$입니다.",
                hint="주파수에 지연량을 곱하고 부호를 바꾸세요.",
                fmt="%.3f",
            ),
        ),
        Topic(
            title="곱셈으로 주파수 옮기기",
            idea="복소 지수 하나를 곱하면 스펙트럼 전체가 이동합니다. 코사인을 곱하면 반대 방향으로 이동한 복사본 둘이 합쳐집니다.",
            theory=r"0번부터 길이 $N$인 신호의 **이산 푸리에 변환(DFT)**은 DTFT를 $\omega_k=2\pi k/N$에서 읽은 값입니다. 전방 변환에서는 나누지 않고 역변환에서 $N$으로 나눕니다. 실수 입력은 $X[(-k)\bmod N]=X[k]^*$이므로 양과 음의 주파수 크기가 같습니다. $N=8$에서 −1번 칸은 8을 더한 7번 칸입니다. 별표는 허수부 부호만 뒤집는 복소켤레입니다. 오일러 공식에서 각도를 뒤집으면 사인은 부호가 바뀌고 코사인은 그대로이므로 $X[1]=2-j$이면 $X[7]=2+j$입니다.",
            formula=r"x[n]e^{j2\pi mn/N}\ \longleftrightarrow\ X[(k-m)\bmod N]",
            symbols={"N": "변환 길이", "m": "이동량을 나타내는 정수", "k": "주파수 칸 번호", r"X^*": "복소켤레"},
            steps=(
                r"DFT의 합에서 곱해 놓은 지수와 분석 지수를 합치면 $e^{-j2\pi(k-m)n/N}$입니다.",
                r"출력의 k번에 원래 k−m번 값이 들어갑니다. 따라서 원래 봉우리는 m칸 오른쪽으로 옮겨갑니다.",
                r"$\cos\theta=(e^{j\theta}+e^{-j\theta})/2$를 쓰면 코사인의 경우 두 방향으로 이동한 값이 절반씩 더해집니다.",
            ),
            example=r"$N=16$에서 2번과 14번에 봉우리가 있습니다. 복소 지수로 3칸 옮기면 5번과 1번입니다. 코사인으로 바꾸면 반대쪽 이동으로 생긴 15번과 11번도 나타납니다.",
            lab_title="주파수 칸의 끝을 넘는 봉우리 추적하기",
            lab=_modulation,
            tasks=(
                "m을 3으로 두고 14번 칸이 어디로 갈지 예측하세요.",
                "코사인을 켜고 m을 2로 맞추세요. 0번에 겹치는 두 항의 합을 확인하세요.",
            ),
            check=Numeric(
                "l08_cb",
                "길이 16에서 복소 지수로 7칸 오른쪽으로 옮기면 원래 12번 성분은 몇 번에 보입니까?",
                3,
                0.001,
                "12+7=19이고 16으로 나눈 나머지는 3입니다.",
                hint="16번은 0번입니다.",
            ),
        ),
        Topic(
            title="합성곱과 변환 길이",
            idea="주파수별로 곱하고 역변환하면 한 주기 안에서 돌아오는 순환 합성곱이 됩니다. 0을 충분히 채워야 원래 꼬리를 보존합니다.",
            theory=r"시간 영역에서 한 신호를 옮기고 다른 신호의 값만큼 곱해 더하면 합성곱입니다. DTFT에서는 $Y=XH$가 됩니다. 유한한 $N$개 주파수만 쓸 때는 표본 번호가 $N$마다 반복된다는 점까지 고려해야 합니다.",
            formula=r"N\ge L_x+L_h-1",
            symbols={"L_x,L_h": "0번부터 시작하는 두 유한 신호의 길이", "N": "선형 합성곱 전체를 담기 위한 DFT 길이"},
            steps=(
                r"$y[n]=\sum_m x[m]h[n-m]$에서 시간 이동 성질을 쓰면 $Y(\omega)=\sum_m x[m]e^{-j\omega m}H(\omega)$입니다.",
                r"마지막으로 겹칠 수 있는 위치는 $(L_x-1)+(L_h-1)$입니다. 0번을 포함하면 총 $L_x+L_h-1$칸입니다.",
                r"이 길이까지 0을 채우면 겹침이 없습니다. 별도로 파르세발 등식 $\sum_n |y[n]|^2=\sum_k |Y[k]|^2/N$으로 변환 전후의 에너지를 검산할 수 있습니다.",
            ),
            example=r"$[1,2]$와 $[1,1]$의 선형 합성곱은 $[1,3,2]$입니다. 길이 2로 계산하면 마지막 2가 맨 앞에 더해져 $[3,3]$입니다. 길이 3부터 세 값을 모두 얻습니다.",
            lab_title="끝의 값이 앞으로 더해지는 순간 찾기",
            lab=_padding,
            tasks=(
                "N=4에서 5번 표본이 어느 칸으로 돌아올지 예측하세요.",
                "N을 5, 6, 7로 바꿔 두 결과가 처음 일치하는 길이를 찾으세요.",
            ),
            check=Numeric(
                "l08_cc",
                "길이가 5와 4인 두 신호의 선형 합성곱을 항상 보존할 최소 DFT 길이는?",
                8,
                0.001,
                "마지막 번호가 4+3=7이므로 8칸이 필요합니다.",
                hint="처음 번호는 0입니다.",
            ),
        ),
    ),
    questions=(
        Choice(
            "l08_q1",
            r"실수 입력에서 $N=8$, $X[2]=1+3j$라면 $X[6]$은?",
            ("1+3j", "1−3j", "−1+3j", "−1−3j"),
            1,
            "6은 −2와 같은 칸이므로 켤레입니다.",
            hint="실수부는 유지합니다.",
        ),
        Numeric(
            "l08_q2",
            r"정방향 DFT에서는 길이로 나누지 않습니다. $N=8$이고 $\sum_k|X[k]|^2=40$이면 시간 영역 에너지는?",
            5,
            0.001,
            "전방 DFT가 정규화되지 않았으므로 40을 8로 나눕니다.",
            hint="파르세발 등식을 적용하세요.",
        ),
        Choice(
            "l08_q3",
            "신호를 4칸 옮기면서 맨 끝의 값을 지웠습니다. 원래 크기 스펙트럼이 보존됩니까?",
            ("항상 보존", "항상 0", "일반적으로 보장할 수 없음", "반드시 두 배"),
            2,
            "표본을 잃은 경우 순수한 시간 이동의 가정이 깨집니다.",
            hint="마지막 한 점만 1인 신호를 생각하세요.",
        ),
        Numeric(
            "l08_q4",
            r"한 주파수에서 두 변환값이 $2+j$, $1-j$입니다. 두 입력을 합친 신호의 해당 계수 크기는?",
            3,
            0.001,
            "복소수를 먼저 더하면 3+0j입니다.",
            hint="크기끼리 더하기 전에 허수부를 더하세요.",
        ),
        Choice(
            "l08_q5",
            r"16점에서 $\cos(2\pi \cdot 2n/16)$을 제곱합니다. 0이 아닌 DFT 칸은?",
            ("2, 14", "4, 12", "0, 2, 14", "0, 4, 12"),
            3,
            r"$\cos^2\theta=(1+\cos 2\theta)/2$이므로 직류와 ±4가 남습니다.",
            hint="코사인의 두 이동이 겹치는 칸을 찾으세요.",
            level="상",
        ),
        Numeric(
            "l08_q6",
            "두 길이 3 신호의 선형 합성곱이 [2, 1, −3, 4, 5]입니다. 길이 3의 순환 합성곱에서 1번 값은?",
            6,
            0.001,
            "1번과 4번이 겹쳐 1+5=6입니다.",
            hint="각 번호를 3으로 나눈 나머지를 적으세요.",
            level="상",
        ),
    ),
    summary=(
        "시간 이동은 위상에 나타나며 스펙트럼의 크기만으로 지연을 알 수 없습니다.",
        "복소 지수와 코사인을 곱할 때 생기는 이동의 수가 다릅니다.",
        "DFT 곱으로 선형 합성곱을 계산할 때는 결과의 길이만큼 공간을 확보합니다.",
    ),
    references=(
        (
            "MIT OCW · 이산 시간 푸리에 변환",
            "https://ocw.mit.edu/courses/hst-582j-biomedical-signal-and-image-processing-spring-2007/6ce57106d5f443768543cbe3c6cc6b85_ch3_dtft.pdf",
        ),
        ("Julius O. Smith · DFT의 성질", "https://www.dsprelated.com/freebooks/mdft/Fourier_Theorems_DFT.html"),
    ),
)

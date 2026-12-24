"""Generate the printable first lecture and its separate worked solutions."""

from argparse import ArgumentParser
from urllib.parse import quote

import numpy as np
from PIL import Image
from reportlab.lib.utils import ImageReader

from lectures.lec01.guided import CHECKS
from sp import dsp, signals
from tools.notes.bridges import before_2d, before_echo, before_restoration
from tools.notes.layout import (
    BLUE,
    GRID,
    INK,
    ORANGE,
    PAPER,
    ROOT,
    SUB,
    TEAL,
    WHITE,
    Book,
    C,
    D,
    H,
    L,
    R,
    register_fonts,
)

SITE = "https://sigprocessing.streamlit.app/lecture-01"
GUIDE = SITE + "/subtitle?topic=intro"
NOTE_LABELS = "01 02 03 04 05 06A 06B 06 07A 07 08 09 10 11 12 13 14 15 16 17 18".split()


def lab(part):
    return SITE + "?lec01=" + quote(part)


def ecg_data():
    t, s, b = signals.ecg()
    x = s + 0.12 * np.random.default_rng(0).standard_normal(t.size)
    return t, s, b, x


def options(p, page, y, label, x=L):
    p.text(x, y, f"{label}    {CHECKS[page].bank()}", 9.7, TEAL, True, limit=R - x)


def intro(p):
    p.page(
        "Introduction to Signal Processing",
        "ECG에서 한 번의 박동을 찾아봅시다. 선을 더 매끈하게 만들면 박동도 더 잘 보일까요?",
        "VIDEO   00:00",
        watch=(1,),
    )
    p.fill(145, "Name", 216, "     Date", 134, sz=9.6)
    p.sub(185, "01    Read the waveform", "Synthetic ECG   /   360 Hz")
    p.body(207, "M은 한 번에 묶는 Sample 수입니다. 원래 R Peak 시각인 0.45 s의 점선과 각 파형의 교점에 ○를 치세요.")
    t, s, _, x = ecg_data()
    for i, (m, caption, color) in enumerate(
        [(1, "Input", SUB), (7, "Moving Average", BLUE), (41, "Moving Average", TEAL)]
    ):
        a = L + i * 176
        p.text(a, 237, f"M = {m}", 11, color, True)
        p.text(a + 156, 237, caption, 8.5, SUB, False, "right")
        u, v = p.axes(a, 251, 156, 99, (0.15, 0.75), (-0.55, 1.3), (0.2, 0.45, 0.7))
        p.line(a, v(0), a + 156, v(0))
        p.line(u(0.45), 251, u(0.45), 350, GRID, 0.7, True)
        y = dsp.moving_average(x, m)
        p.path([(u(t[j]), v(y[j])) for j in range(54, 271)], color, 1.05 if i == 0 else 1.65)
    p.text(C, 385, "Time (s)     /     Vertical scale   −0.55 to 1.30 mV", 9, SUB, False, "center")
    p.sub(424, "02    Measurement → Model", "First R Peak   /   n = 162")
    p.body(448, "0.45 s × 360 Hz = 162입니다. 이때 읽은 0.935 mV에는 남기려는 Signal과 Noise가 함께 들어 있습니다.")
    p.box(L, 464, D, 71)
    for i, (a, b) in enumerate(
        [("Measurement   x[162]", "0.935"), ("Clean Signal   s[162]", "0.999"), ("Noise   w[162]", "?")]
    ):
        cx = L + 85 + i * 170
        p.text(cx, 485, a, 9, SUB, True, "center")
        p.math(cx, 510, b, 16.5, BLUE if i == 0 else INK)
        if i < 2:
            p.text(cx + 85, 514, ["=", "+"][i], 16, TEAL, True, "center")
    p.body(559, "x[n] = s[n] + w[n]에서 w[n]만 남겨 보세요. 직접 만든 ECG라서 s[n]을 알고 있습니다.")
    p.fill(591, "w[n] =", 137, "     /     w[162] = 0.935 − 0.999 =", 81, "mV", sz=11)
    options(p, 1, 614, "w[162] 후보 (mV)")
    p.sub(643, "03    Make a prediction", "Return to page 05")
    p.body(666, "M = 7과 M = 41 중 어느 쪽으로 박동을 찾겠어요? 그림에서 근거를 하나 골라 적으세요.")
    p.write(689, 2)
    p.line(L, 735, R, 735)
    p.text(L, 754, "Preview  ↗", 9.5, BLUE, True)
    p.link(L, 738, L + 98, 761, GUIDE)
    p.text(
        L + 100,
        754,
        "VIDEO 옆 시간은 5분 20초 미리보기 기준입니다. Open lab으로 실험을, Watch로 강의를 엽니다.",
        9.2,
        SUB,
    )
    p.text(
        L,
        775,
        "01 - 12   Guided Notes (06A, 06B, 07A 포함)        13 - 16   Practice        17 - 18   Written Response",
        9,
        TEAL,
        True,
    )


def river(p):
    p.page(
        "Signal & Sample Index",
        "15분마다 강물의 온도를 기록했습니다. 첫날 오후 3시에 읽은 값은 몇 번 칸에 들어갈까요?",
        "VIDEO   00:42",
        lab("Signal"),
        watch=(2,),
    )
    p.sub(151, "01    River Temperature", "First 48 hours   /   Synthetic data")
    t, temp = signals.river_temperature()
    p.text(L, 176, "Temperature (°C)", 9, SUB, True)
    u, v = p.axes(L + 29, 192, D - 45, 145, (0, 48), (11, 19), (0, 6, 12, 18, 24, 30, 36, 42, 48), (12, 14, 16, 18))
    p.path([(u(t[i] * 24), v(temp[i])) for i in range(193)])
    for i, clr, offset in [(60, ORANGE, -36), (120, TEAL, 3)]:
        xx, yy = u(t[i] * 24), v(temp[i])
        p.line(xx, yy, xx, 337, clr, 1, True)
        left, top = xx + 18, yy + offset
        p.line(xx, yy, left, top + 11, clr, 1)
        p.dot(xx, yy, clr, 4)
        p.box(left, top, 140, 22, WHITE, clr, 4)
        p.text(
            left + 70,
            top + 15,
            f"A   x[{i}] ≈ {temp[i]:.2f} °C" if i == 60 else "B   x[120] = ? °C",
            10.7,
            clr,
            True,
            "center",
            130,
        )
    p.text(C, 371, "Elapsed Time (h)", 9, SUB, True, "center")
    p.sub(405, "02    Clock time → Sample Index", "A   /   Day 1, 15:00")
    p.body(429, "첫날 00:00을 n = 0으로 둡니다. 1 h에 4번 읽으니 15 h가 지나면 60칸 움직입니다.")
    p.eq(
        443,
        r"T_s=\frac{15}{60}\,\mathrm{h}=0.25\,\mathrm{h}\qquad n=\frac{t}{T_s}=\frac{15}{0.25}=60\qquad x[60]\approx17.71\,^{\circ}\mathrm{C}",
        16,
    )
    p.body(520, "x[60]의 60은 순서를, 17.71은 그때 읽은 온도를 뜻합니다. 처음부터 세어 보면 A는 61번째 점입니다.")
    p.sub(560, "03    Sample Index → Clock time", "B   /   n = 120")
    p.fill(591, "t = n × Tₛ = 120 ×", 78, "h =", 75, "h      /      Day 2,", 65, ": 00")
    p.body(610, "경과 시간이 맞는 기록을 골라 B를 채우고, 표시된 두 온도로 A − B를 구하세요.", sz=10)
    options(p, 2, 629, "측정 기록")
    p.fill(652, "x[120] ≈", 90, "°C                 x[60] − x[120] ≈", 90, "°C")
    p.sub(694, "04    Change the question", "Signal   /   Independent Variable")
    p.body(
        718, "온도계를 3곳에 놓으면 ‘언제’ 외에 무엇을 더 지정해야 하나요? x[   ,   ]의 두 자리에 넣을 값을 적으세요."
    )
    p.write(747, 2)


def sampling(p):
    p.page(
        "Sampling & Aliasing",
        "같은 2초를 촘촘히 읽은 뒤 드물게 읽어 봅니다. 두 그림에서 빠른 물결이 어디로 갔는지 찾아보세요.",
        "VIDEO   01:04",
        lab("Signal"),
        watch=(2,),
    )
    p.eq(133, r"x(t)=\sin(2\pi t)+0.5\sin(6\pi t+0.6)\qquad x[n]=x(nT_s),\quad T_s=1/f_s", 16, 45)
    p.body(200, "앞의 물결은 1초에 한 번, 뒤의 물결은 세 번 반복됩니다. 파란 선은 x(t), 주황색 점은 x[n]입니다.")

    def wave(t):
        return np.sin(2 * np.pi * t) + 0.5 * np.sin(6 * np.pi * t + 0.6)

    for idx, fs in enumerate((40, 4)):
        y = 239 + idx * 146
        p.text(L, y - 12, f"Sampling Rate   {fs} Hz", 10, BLUE, True)
        p.text(R, y - 12, f"Sampling Interval   {1000 / fs:g} ms", 9, SUB, True, "right")
        u, v = p.axes(
            L + 25, y, D - 41, 92, (0, 2), (-1.55, 1.55), [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2], [-1, 0, 1]
        )
        p.path([(u(t), v(wave(t))) for t in np.linspace(0, 2, 501)], BLUE, 1.15)
        points = [(u(j / fs), v(wave(j / fs))) for j in range(fs * 2 + 1)]
        if idx:
            p.path(points, ORANGE, 0.9, True)
        for a, b in points:
            p.dot(a, b, ORANGE, 3.4 if idx else 1.75)
    p.text(C, 512, "Time (s)", 9, SUB, True, "center")
    p.sub(541, "01    Sample Index → Amplitude", "4 Hz   /   n = 2")
    p.body(565, "4 Hz 그림에서 0.5 s의 점을 찾으세요. sin π = 0, sin(3π + u) = −sin u, sin(0.6) ≈ 0.5646입니다.")
    p.eq(577, r"t_2=\frac{2}{4}=0.5\,\mathrm{s}\qquad x[2]=\sin(\pi)+0.5\sin(3\pi+0.6)\approx-0.282", 16, 48)
    p.sub(654, "02    Time → Sample Index", "Same instant   /   40 Hz")
    p.fill(682, "x(0.5)와 같은 점은 40 Hz에서 x[", 60, "]입니다.  0 ≤ t ≤ 2의 점은 총", 62, "개입니다.", sz=10.6)
    options(p, 3, 704, "후보   n = 0부터 양 끝 포함")
    p.body(
        724,
        "4 Hz에서는 3 Hz와 −1 Hz가 겹칩니다. 두 Phase의 차이 2π × (3 − (−1)) × n/4를 간단히 하세요.",
        "sin은 2π마다 반복됩니다. 같은 초기 Phase에서 Aliasing이 생기는 이유를 쓰고 놓친 굴곡을 표시하세요.",
    )
    p.write(763, 1)


def moving(p):
    p.page(
        "Causal Moving Average",
        "최근 세 값을 묶어 하나의 점으로 만듭니다. 그 점을 어디에 찍고, 어떤 값이 빠져나가는지 따라가세요.",
        "VIDEO   01:39",
        lab("Signal processing"),
        watch=(3,),
    )
    p.sub(151, "01    Input → Window → Output", "x[n] = 0 for n < 0")
    for row in range(2):
        y = 177 + row * 114
        n = row + 2
        p.text(L, y + 36, f"n = {n}", 11.5, INK, True)
        for j, a in enumerate([1, 3, 2, 5, "?"]):
            x = L + 78 + 46 * j
            p.text(x, y + 2, f"x[{j}]", 8.6, SUB, False, "center")
            active = row <= j <= row + 2
            p.box(x - 19, y + 11, 38, 41, PAPER if active else WHITE, BLUE if active else GRID, 4)
            p.text(x, y + 37, a, 15, BLUE if active else SUB, True, "center")
        p.line(L + 59 + row * 46, y + 59, L + 189 + row * 46, y + 59, BLUE, 2)
        p.arrow(L + 291, y + 31, L + 321, y + 31, ORANGE)
        p.math(L + 422, y + 30, [r"y[2]=\frac{1+3+2}{3}=2", r"y[3]=\frac{3+2+5}{3}=\frac{10}{3}"][row], 16, ORANGE)
        if row == 0:
            p.text(L + 59, y + 81, "현재 위치 x[2]에서 왼쪽으로 두 칸 더 포함합니다.", 10.1, SUB)
        else:
            p.line(L + 170, y + 61, L + 155, y + 75, TEAL, 1.1)
            p.line(L + 216, y + 61, L + 231, y + 75, ORANGE, 1.1)
            p.text(L + 156, y + 87, "Centered   y[2]", 9.3, TEAL, True, "right")
            p.text(L + 228, y + 87, "Causal   y[3]", 9.3, ORANGE, True)
            p.text(R, y + 87, "x[0] = 1이 빠지고 x[3] = 5가 들어옵니다.", 9.4, SUB, False, "right")
    p.sub(411, "02    Turn the rule into a formula", "Window Length   M = 3")
    p.eq(
        427,
        r"y[n]=\frac{1}{M}\sum_{k=0}^{M-1} x[n-k]\qquad\Longrightarrow\qquad y[n]=\frac{x[n]+x[n-1]+x[n-2]}{3}",
        16,
        62,
    )
    p.body(515, "k는 현재 위치에서 왼쪽으로 몇 칸 가는지 나타냅니다. n = 2에 k = 0, 1, 2를 넣으면 2, 3, 1을 읽습니다.")
    p.fill(545, "n = 0에서는 y[0] = (1 +", 52, "+", 52, ") / 3 =", 68, "입니다.", sz=10.5)
    p.sub(585, "03    Output → Missing Input", "y[4] = 11 / 3")
    p.body(608, "첫 줄은 기호로 쓰고 다음 줄에서 값을 구하세요. 오른쪽에 n = 3과 4의 Output을 찍으세요.")
    p.fill(645, "3 × y[4] = x[2] + x[3] +", 70, sz=10.7)
    p.fill(683, "x[4] = 11 −", 45, "−", 45, "=", 58, sz=10.7)
    options(p, 4, 705, "x[4] 후보")
    p.write(726, 2, 25, end=L + 253)
    u, v = p.axes(L + 311, 635, 183, 115, (-0.25, 4.25), (0, 4), range(5), range(5))
    for j, a in enumerate([1 / 3, 4 / 3, 2]):
        p.line(u(j), v(0), u(j), v(a), ORANGE, 1.6)
        p.dot(u(j), v(a), ORANGE, 3.3)
    p.text(R - 10, 631, "y[n]", 9, ORANGE, True, "right")


def noise(p):
    p.page(
        "Noise Reduction & Peak Retention",
        "SNR은 전체 파형이 원래와 가까울수록 커집니다. R Peak도 잘 남는지 첫 장의 예상과 비교하세요.",
        "VIDEO   02:16",
        lab("① Noise 제거"),
        watch=(4,),
    )
    p.sub(149, "01    Shift the Window", "Causal vs. Centered")
    p.body(
        172,
        "3, 2, 5로 똑같이 10/3을 만들어도 Causal은 끝의 n = 3에, Centered는 가운데 n = 2에 표시합니다.",
        "중심 양쪽에서 L = (M − 1) / 2개씩 읽습니다. mV는 소수 셋째 자리로 반올림하세요.",
    )
    p.eq(204, r"y[n]=\frac{1}{2L+1}\sum_{k=-L}^{L}x[n-k]\qquad y[162]=\frac{x[159]+\cdots+x[165]}{7}", 16.5, 61)
    _, s, beats, x = ecg_data()
    p.table(278, [["Index n", *range(159, 166)], ["x[n] (mV)", *[f"{j:.3f}" for j in x[159:166]]]], [1.6] + [1] * 7, 31)
    p.fill(365, "y[162] ≈", 85, "mV       /       M = 41이면 x[", 56, "]부터 x[", 55, "]까지 읽습니다.", sz=10.5)
    p.sub(398, "02    Noise SD", "σ = 0.12 mV    /    √41 ≈ 6.40")
    p.body(
        419,
        "독립이면 Var(A + B) = Var(A) + Var(B)입니다. Variance가 σ²인 Noise M개의 합은 분산이 Mσ²입니다.",
        "그 합을 M으로 나누면 Variance는 M²으로 나뉩니다. Standard Deviation (SD)은 그 값의 제곱근입니다.",
    )
    p.eq(
        448,
        r"\mathrm{Var}(\bar{w})=\frac{M\sigma^2}{M^2}=\frac{\sigma^2}{M}\qquad \mathrm{SD}(\bar{w})=\frac{\sigma}{\sqrt{M}}\qquad \mathrm{SD}_7=\frac{0.12}{\sqrt{7}}\approx0.045\,\mathrm{mV}",
        15,
        53,
    )
    p.sub(522, "03    Peak Retention", "Clean Signal   /   7 R Peaks")
    p.body(
        543,
        "각 R Peak의 기준 시각을 중심으로 s[n]을 M개씩 더합니다. 일곱 묶음의 총합 T는 아래 표에 있습니다.",
        "Mean 높이 H = T ÷ (7 × M)입니다. H를 소수 셋째 자리까지 구하고 H ÷ 0.995 × 100을 정수로 반올림하세요.",
        sz=10,
        dy=16,
    )
    rows = [["M", "T (mV)", "H (mV)", "Noise SD (mV)", "SNR (dB)", "Peak Retention"]]
    idx = np.rint(beats * signals.ECG_FS).astype(int)
    for m in [1, 7, 41]:
        y = dsp.moving_average(x, m)
        total = dsp.moving_average(s, m)[idx].sum() * m
        rows.append(
            [
                str(m),
                f"{total:.3f}",
                "6.963 / 7 ≈ 0.995" if m == 1 else None,
                f"{0.12 / np.sqrt(m):.3f}" if m != 41 else None,
                f"{dsp.snr_db(s[20:-20], y[20:-20]):.1f}",
                "100%" if m == 1 else None,
            ]
        )
    p.table(569, rows, [0.5, 0.87, 1.55, 1.35, 0.9, 1.42], 27, 9.4)
    options(p, 5, 697, "계산 후 검산   M = 7, 41 순서")
    p.body(719, "Peak Retention이 80% 이상인 후보 중 SNR이 가장 큰 M은 무엇인가요? 왜 둘을 함께 봐야 할까요?")
    p.write(744, 2)


def restoration(p):
    p.page(
        "Image Restoration",
        "흐려진 글자의 가는 획을 얼마나 키워야 할까요? 같은 위치의 글자와 바탕을 비교하세요.",
        "VIDEO   02:32",
        lab("② Distortion 보정"),
        watch=(5,),
    )
    p.sub(151, "01    Study the same pixels", "Gaussian Blur   2 px    /    Noise SD   0.002")
    f = signals.eyechart()
    h = dsp.gaussian_psf(f.shape, 2)
    g = dsp.blur(f, h) + 0.002 * np.random.default_rng(1).standard_normal(f.shape)
    for i, (name, z) in enumerate(
        [("Observation", g), ("Inverse Filter", dsp.restore(g, h)), ("Regularized Inverse", dsp.restore(g, h, 0.001))]
    ):
        a = L + i * 175
        img = np.clip(z, 0, 1)
        p.text(a, 179, name, 10.1, INK, True)
        tile = Image.fromarray(np.rint(img * 255).astype("uint8"))
        p.cv.drawImage(ImageReader(tile), a, H - 299, 159, 111.3)
        score = dsp.psnr_db(f, img)
        p.text(a, 318, f"PSNR   {score:.1f} dB", 10, ORANGE if i == 1 else TEAL, True)
    p.body(
        347,
        "점 하나의 빛이 퍼지면 가는 획의 대비가 줄어듭니다. PSNR이 높을수록 사진이 원본과 비슷합니다.",
        "위의 Noise SD는 사진 전체에 더한 잡음의 표준편차입니다. 아래의 W는 한 무늬에 섞인 잡음입니다.",
    )
    p.sub(401, "02    One frequency at a time", "이 예에서 H는 양의 실수입니다 (H > 0)")
    p.body(425, "한 무늬의 대비 F = 0.6이 H = 0.01배로 줄고, 여기에 잡음 W = 0.002가 더해졌습니다.")
    p.eq(438, r"G=HF+W=0.01\times 0.6+0.002=0.008\qquad \hat F=\frac{G}{H}=0.8", 16.2, 50)
    p.fill(518, "Noise도 1/H =", 72, "배가 되어 0.002에서", 72, "로 커집니다.", sz=10.8)
    p.sub(560, "03    Limit the gain", "Regularization   /   λ = 0.001")
    p.eq(
        577,
        r"\mathrm{Gain}=\frac{H}{H^2+\lambda}=\frac{0.01}{0.01^2+0.001}\qquad\hat F=\mathrm{Gain}\times 0.008",
        16.8,
        58,
    )
    p.body(
        654, "관측값 전체를 복원하면 Output = Gain × G입니다. 그중 잡음만 계산하면 남은 Noise = Gain × W입니다.", sz=10
    )
    options(p, 6, 673, "Output, Noise 후보")
    p.fill(694, "Gain ≈", 70, "      /      Output ≈", 70, "      /      남은 Noise ≈", 75, sz=10.5)
    p.body(729, "위 한 무늬의 크기는 0.6보다 훨씬 작아집니다. 그런데도 전체 PSNR은 왜 높아질 수 있을까요?")
    p.write(755, 2, 23)


def echo(p):
    p.page(
        "Echo & Inverse System",
        "한 번 낸 소리가 0.25 s 뒤에 작게 섞입니다. 어느 칸에서 무엇을 빼야 처음 소리만 남을까요?",
        "LAB   /   DISTORTION",
        lab("② Distortion 보정"),
        watch=(5,),
    )
    p.sub(151, "01    Time Delay → Sample Delay", "Sampling Rate   fₛ = 8,000 Hz")
    p.body(
        171,
        "지연 시간 τ의 단위는 초입니다. 메아리가 250 ms = 0.25초 뒤에 원음의 0.6배로 돌아옵니다.",
        "지연 D는 원음과 메아리 사이의 표본(Sample) 칸 수입니다. 1초에 읽는 표본 수 fₛ에 τ를 곱합니다.",
        dy=16,
    )
    p.eq(198, r"D=f_s\tau=8{,}000\times0.25=2{,}000\qquad y[n]=x[n]+0.6\,x[n-2{,}000]", 16, 45)
    p.sub(272, "02    Follow a single pulse", "Short example   /   D = 2,  a = 0.6")
    p.body(296, "손으로 계산하도록 D를 2로 줄입니다. n = 0에서만 크기 1인 Pulse를 넣습니다. n < 0의 값은 0입니다.")
    for i, (label, arr, color) in enumerate(
        [
            ("Input  x[n]", [1, 0, 0, 0, 0], BLUE),
            ("Echo  a x[n−2]", [0, 0, 0.6, 0, 0], TEAL),
            ("Output  y[n]", [1, 0, 0.6, 0, 0], ORANGE),
        ]
    ):
        xx = L + i * 179
        p.text(xx, 326, label, 10, color, True)
        u, v = p.axes(xx + 8, 346, 126, 68, (-0.25, 4.25), (0, 1.2), range(5))
        for j, a in enumerate(arr):
            p.line(u(j), v(0), u(j), v(a), color, 1.6)
            p.dot(u(j), v(a), color, 3)
            if a:
                p.text(u(j), v(a) - 8, f"{a:g}", 9, color, True, "center")
        if i < 2:
            p.text(xx + 161, 392, ["+", "="][i], 15, INK, True, "center")
    p.sub(469, "03    Output → Input", "Recursive Inverse")
    p.body(493, "녹음값에서 두 칸 전 복원값의 0.6배를 빼세요. x 위의 기호는 원음의 추정값(Estimate)을 뜻합니다.")
    p.eq(506, r"\hat x[n]=y[n]-a\,\hat x[n-D]\qquad\hat x[2]=0.6-0.6\times\hat x[0]=0", 16, 50)
    p.table(
        572,
        [["n", "0", "1", "2", "3", "4"], ["y[n]", "1", "0", "0.6", "0", "0"], ["Estimate", "1", "0", "0", "0", None]],
        [1.5] + [1] * 5,
        29,
    )
    p.body(677, "위 표는 이전 Estimate로 채우세요. 아래 식은 그 대신 y[2]를 사용합니다. 두 결과를 비교하세요.")
    options(p, 7, 696, "y[4] − 0.6 × y[2] 후보")
    p.fill(717, "y[4] − 0.6 × y[2] =", 70, "     /     올바른 식과 결과가 다른 이유", sz=10.5)
    p.write(746, 2)


def radar(p):
    p.page(
        "Radar Range & Doppler Shift",
        "반사되어 돌아온 Pulse가 몇 칸 늦었는지 세고, 그 숫자를 비행기까지의 거리로 바꿔 봅니다.",
        "VIDEO   03:10",
        lab("③ 정보 추출"),
        watch=(6,),
    )
    p.sub(150, "01    Round trip → Range", "Propagation Speed   c = 3 × 10⁸ m/s")
    for x, name, tm in [(L + 38, "Transmit", "0 μs"), (C, "Reflect", "200 μs"), (R - 38, "Receive", "400 μs")]:
        p.text(x, 185, name, 10, INK, True, "center")
        p.dot(x, 207, BLUE, 4)
        p.text(x, 232, tm, 10, SUB, True, "center")
    for a, b, txt in [(L + 47, C - 9, "Outward   R"), (C + 9, R - 47, "Return   R")]:
        p.arrow(a, 207, b, 207)
        p.text((a + b) / 2, 199, txt, 8.6, BLUE, True, "center")
    p.eq(
        254,
        r"2R=c\tau\qquad R=\frac{c\tau}{2}=\frac{3\times10^8\times400\times10^{-6}}{2}\,\mathrm{m}=60\,\mathrm{km}",
        17,
        59,
    )
    p.body(338, "400 μs에는 가는 길과 돌아오는 길이 모두 들어 있습니다. 한쪽만 묻는다면 전체 120 km를 둘로 나눕니다.")
    p.sub(377, "02    Range → Correlation Peak", "Sampling Rate   2 MHz")
    p.body(
        401, "송신한 모양을 한 칸씩 옮겨 보세요. 가장 잘 겹치는 곳의 Lag가 지연된 칸 수입니다. 한 칸은 0.5 μs입니다."
    )
    fs = 2e6
    template = dsp.chirp_pulse(np.arange(200) / fs, 100e-6, 50e3, 350e3)
    corr = dsp.matched_filter(np.pad(template, (800, 600)), template)
    corr = corr / corr.max()
    u, v = p.axes(L + 29, 439, 192, 92, (775, 825), (-1, 1.1), (780, 790, 800, 810, 820), (-1, 0, 1))
    p.path([(u(j), v(corr[j])) for j in range(775, 826)], TEAL, 1.4)
    p.dot(u(800), v(1), ORANGE, 3.5)
    p.text(L + 120, 427, "Normalized Score", 9, SUB, True, "center")
    p.text(L + 120, 565, "Lag (samples)", 9, SUB, True, "center")
    p.math(L + 371, 444, r"\ell=f_s\tau=\frac{2Rf_s}{c}", 17)
    p.body(484, "60 km라면 400 μs ÷ 0.5 μs = 800칸입니다.", "Noise가 없을 때 왼쪽 Peak와 맞습니다.", x=L + 260, sz=10.1)
    p.fill(539, "45 km라면 Lag =", 64, "칸", x=L + 260, sz=10.5)
    options(p, 8, 563, "Lag 후보", x=L + 260)
    p.body(
        591,
        "실험의 기본 Noise를 켜면 Peak 주변까지 이용한 Estimate는 약 59.97 km입니다. 그림은 Noise를 뺀 경우입니다.",
        sz=9.7,
        color=SUB,
    )
    p.sub(630, "03    Frequency Shift → Radial Velocity", "Carrier Frequency   10 GHz")
    p.eq(
        644,
        r"f_d=\frac{2vf_c}{c}\qquad v=\frac{cf_d}{2f_c}=\frac{3\times10^8\times8\times10^3}{2\times10^{10}}=120\,\mathrm{m/s}",
        16.8,
        59,
    )
    p.body(729, "이 실험에서는 접근할 때 v가 양수입니다. 비행기가 같은 빠르기로 멀어지면 부호가 어떻게 바뀔까요?")
    p.fill(762, "v =", 90, "m/s                 Doppler Shift =", 85, "kHz")


def models(p):
    p.page(
        "Model Selection",
        "측정한 점들을 더 가깝게 지나는 선을 그리면, 우리가 찾던 Signal에도 더 가까워질까요?",
        "VIDEO   03:36",
        lab("Model"),
        watch=(7,),
    )
    p.sub(149, "01    Choose what to keep", "ECG   /   Moving Average")
    p.body(
        174,
        "ECG에서 x[n] = 0.94 mV이고 주변 일곱 값을 묶은 결과가 0.81 mV라고 합시다. 천천히 변하는 부분을",
        "남기려면 0.81 mV를 택합니다. 빠른 변화는 Residual = Measurement − Moving Average로 봅니다.",
    )
    p.fill(224, "Residual =", 65, "−", 65, "=", 67, "mV     /     여기에 R Peak도 남을까요?", sz=10.5)
    p.sub(267, "02    Compare two fits", "Least Squares   /   N = 30,  σ = 0.15")
    p.body(291, "Least Squares는 예측한 값과 측정한 값의 차이를 각각 제곱해 더한 값이 가장 작아지도록 선을 맞춥니다.")

    def truth(t):
        return np.exp(-2 * t) * np.sin(3 * np.pi * t) + 0.3 * t

    t = np.linspace(0, 1, 30)
    s = truth(t)
    x = s + np.random.default_rng(100).standard_normal(30) * 0.15
    tf = np.linspace(0, 1, 301)
    for i, degree in enumerate((5, 15)):
        a = L + 268 * i
        p.text(a, 322, f"Degree   p = {degree}", 10.4, BLUE, True)
        u, v = p.axes(a + 7, 339, 217, 110, (0, 1), (-0.75, 1.12), (0, 0.5, 1))
        p.line(a + 7, v(0), a + 224, v(0))
        design = dsp.legendre_design(t, degree)
        coeff = dsp.ls_fit(design, x)
        p.path([(u(ti), v(z)) for ti, z in zip(tf, truth(tf))], TEAL, 1.4, True)
        p.path([(u(ti), v(z)) for ti, z in zip(tf, np.polynomial.legendre.legval(2 * tf - 1, coeff))], BLUE, 1.45)
        for ti, z in zip(t, x):
            p.dot(u(ti), v(z), ORANGE, 2)
        p.text(a, 488, f"Data RMSE   {dsp.rmse(design @ coeff, x):.3f}", 9, INK, True)
        p.text(a + 123, 488, f"True RMSE   {dsp.rmse(design @ coeff, s):.3f}", 9, INK, True)
    p.text(
        C,
        514,
        "●   Data                 Solid   Fit                 Dashed   Clean Signal                 Time   0 to 1",
        9,
        SUB,
        False,
        "center",
    )
    p.body(536, "같은 30개 시점에서 측정값과의 차이는 Data RMSE, Clean Signal과의 차이는 True RMSE로 봅니다.", sz=10)
    options(p, 9, 553, "더 작은 쪽의 p 후보   (Data, True)")
    p.fill(572, "측정한 점에 더 가까운 p =", 56, "     /     Clean Signal에 더 가까운 p =", 58, sz=10.5)
    p.sub(615, "03    Predict the cost of complexity", "Bias & Variance")
    p.eq(630, r"\mathrm{Expected\ MSE}=\mathrm{Bias}^2+\mathrm{Variance}=b_p^2+\frac{\sigma^2(p+1)}{N}", 16.5, 55)
    p.body(
        708,
        "p를 키우면 구부리기 쉬워져 Bias가 줄 수 있지만 Noise까지 따라갈 수 있습니다. 이를 Overfitting이라 합니다.",
        "N = 30, σ = 0.15인 독립적인 Zero-Mean Noise에서 p = 5, 15의 마지막 항을 구하세요.",
        sz=10.4,
    )
    p.fill(762, "p = 5", 118, "     /     p = 15", 118)


def inner(p):
    p.page(
        "Inner Product & Correlation",
        "화살표 두 개를 비교한 계산을 그대로 써서, 돌아온 Pulse가 어디에 숨어 있는지 찾아봅니다.",
        "VIDEO   04:00",
        lab("수학"),
        watch=(8,),
    )
    p.sub(150, "01    Coordinates → Inner Product", "x = (3, 1)")
    for i, b in enumerate([2, -1]):
        ox = L + 60 + 270 * i
        oy = 307
        for j in range(-1, 4):
            p.line(ox + j * 33, oy + 4, ox + j * 33, oy - 111)
            p.text(ox + j * 33, oy + 18, str(j), 8.5, SUB, False, "center")
        for j in range(4):
            p.line(ox - 42, oy - 33 * j, ox + 120, oy - 33 * j)
            if j:
                p.text(ox - 48, oy - 33 * j + 3, j, 8.5, SUB, False, "center")
        p.line(ox - 42, oy, ox + 120, oy, SUB)
        p.line(ox, oy, ox, oy - 111, SUB)
        p.arrow(ox, oy, ox + 99, oy - 33, BLUE, 1.9)
        p.arrow(ox, oy, ox + b * 33, oy - 99, ORANGE, 1.9)
        p.text(ox + 108, oy - 35, "x", 11, BLUE, True)
        p.text(ox + b * 33, oy - 112, f"y = ({b}, 3)", 10, ORANGE, True, "center")
        p.math(ox + 44, 351, [r"3\times2+1\times3=9", r"3\times(-1)+1\times3=0"][i], 16)
    p.eq(373, r"\langle x,y\rangle=\sum_n x[n]y[n]=\Vert x\Vert\,\Vert y\Vert\cos\theta", 17, 58)
    p.body(
        455,
        "같은 자리끼리 곱해 더한 값이 0이면 Orthogonal입니다. 두 길이가 모두 0보다 크면 각도는 90°입니다.",
        "길이는 각 성분의 제곱합의 제곱근입니다. Zero Vector에는 방향이 없어 각도를 구할 수 없습니다.",
    )
    p.fill(505, "x = (3, 1)과 y = (a, 6)이 Orthogonal이라면 3a +", 56, "= 0 이므로 a =", 62, sz=10.6)
    p.sub(550, "02    Slide a template", "Matched Filter   /   Radar")
    p.body(575, "Template p = [1, 2, −1]을 r = [0, 1, 2, −1, 0] 위로 옮깁니다. 한 칸마다 같은 계산을 합니다.")
    p.table(
        592,
        [
            ["Lag ℓ", "r[ℓ : ℓ+3]", "Inner Product", "Score c[ℓ]"],
            ["0", "0, 1, 2", "0 × 1 + 1 × 2 − 2", "0"],
            ["1", "1, 2, −1", "1 × 1 + 2 × 2 + 1", None],
            ["2", "2, −1, 0", None, None],
        ],
        [0.7, 1.05, 1.8, 1],
        30,
    )
    options(p, 10, 727, "Score가 최대인 위치")
    p.fill(745, "가장 큰 Score의 Lag =", 70, "     /     2 MHz에서 이 Lag는", 65, "μs입니다.", sz=10.4)
    p.text(
        L,
        772,
        "c[ℓ] = Σ r[n+ℓ] p[n]에서 n은 0, 1, 2입니다. Time Delay = ℓ / fₛ이고 1 MHz는 1 μs당 한 칸입니다.",
        9.5,
        SUB,
    )


def calculus(p):
    p.page(
        "Accumulation & Uncertainty",
        "차가 얼마나 빨라졌는지 작은 변화를 더해 구합니다. 같은 빠르기를 여러 번 재면 얼마나 정확할까요?",
        "LAB   /   MATH",
        lab("수학"),
        watch=(8,),
    )
    p.sub(150, "01    Acceleration → Velocity", "Left Endpoint Rule   /   Δt = 2 s")
    p.body(176, "정지한 차가 8초 동안 2.5 m/s²로 빨라집니다. 직사각형 하나는 2초 동안 늘어난 Velocity입니다.")
    u, v = p.axes(L + 30, 205, 184, 95, (0, 8), (0, 3), (0, 2, 4, 6, 8), (0, 2.5))
    for j in range(4):
        p.box(u(j * 2) + 1, v(2.5), 44, v(0) - v(2.5) - 1, PAPER, BLUE, r=0)
        p.text(u(2 * j + 1), v(1.2), "5", 10.5, BLUE, True, "center")
    p.text(L + 120, 337, "Time (s)", 9, SUB, True, "center")
    p.text(L + 120, 197, "Acceleration (m/s²)", 9, SUB, True, "center")
    p.math(L + 371, 222, r"v[n+1]=v[n]+a[n]\Delta t", 16)
    p.math(L + 371, 256, r"d[n+1]=d[n]+v[n]\Delta t", 16)
    p.body(292, "각 구간이 시작하는 순간의 값을 씁니다.", "첫 2초 동안 v는 0에서 5 m/s로 바뀝니다.", x=L + 270, sz=10.4)
    p.table(
        359,
        [
            ["Time (s)", "0", "2", "4", "6", "8"],
            ["Velocity (m/s)", "0", "5", "10", None, None],
            ["Distance (m)", "0", "0", "10", None, None],
        ],
        [1.7, 1, 1, 1, 1, 1],
        31,
    )
    p.body(
        474,
        "d[0] = 0입니다. 일정한 Acceleration으로 8초 동안 이동한 실제 Distance는 ½ × 2.5 × 8² = 80 m입니다.",
        "위 표의 값과 차이가 나는 이유를 적고, Δt를 더 줄이면 그 차이가 어떻게 될지 예상하세요.",
        sz=10.4,
    )
    p.write(523, 2)
    p.sub(585, "02    Repeated measurements → Standard Error", "Independent Gaussian Noise")
    p.body(609, "이번에는 일정한 120 m/s를 N번 잽니다. 각각의 Noise는 Mean이 0이고 SD가 10 m/s입니다.")
    p.eq(
        626,
        r"\mathrm{SD}(\bar{x})=\frac{\sigma}{\sqrt{N}}\qquad N=16\quad\Longrightarrow\quad\frac{10}{\sqrt{16}}=2.5\,\mathrm{m/s}",
        16.5,
        53,
    )
    p.body(698, "이 실험을 여러 번 하면 Mean의 약 95%는 120 ± 1.96 × 2.5 m/s 안에 들어옵니다.")
    options(p, 11, 717, "SD를 2.5 m/s의 절반으로 줄일 때")
    p.fill(739, "95% 범위", 78, "~", 78, "m/s      /      SD를 다시 절반으로 줄일 N =", 65, sz=10.4)
    p.text(L, 772, "같은 방향으로 매번 3 m/s씩 치우치는 Bias가 있다면 N을 늘려도 그만큼의 차이는 남습니다.", 9.7, SUB)


def review(p):
    p.page(
        "From a formula back to the lab",
        "05, 08, 06쪽 식을 적용하세요. Noise는 독립이고 σ는 같습니다. c와 |H| > 0은 고정합니다.",
        "VIDEO   04:25",
        lab("정리"),
        watch=(9,),
    )
    p.sub(152, "01    What changes on screen?", "One change at a time")
    p.table(
        171,
        [
            ["Control", "Rule", "Prediction"],
            ["Sampling Rate × 2", "Tₛ = 1 / fₛ", "점 사이의 간격이 절반이 된다"],
            ["M × 9 → Noise SD", None, None],
            ["Range × 2 → Delay", None, None],
            ["λ ↑ → |Gain|", None, None],
        ],
        [1.23, 1.35, 1.68],
        38,
        9.7,
    )
    options(p, 12, 379, "M을 9배로 할 때 Noise SD의 배수")
    p.sub(399, "02    What counts as a good result?", "Signal-to-Noise Ratio")
    p.body(419, "남기려는 s[n]과 처리한 y[n]의 차이를 Error로 봅니다. 두 신호를 같은 구간에서 비교합니다.")
    p.eq(
        428,
        r"\mathrm{SNR}=10\log_{10}\frac{\sum_n s[n]^2}{\sum_n(y[n]-s[n])^2}\qquad 10\log_{10}\frac{20}{2}=10\,\mathrm{dB}",
        16,
        60,
    )
    p.body(515, "Signal Energy는 20입니다. Error Energy만 2에서 0.2로 줄이세요. log₁₀(10의 k제곱) = k입니다.")
    p.fill(547, "SNR =", 72, "dB     /     SNR만으로 R Peak를 판단하기 어려운 이유", sz=10.6)
    p.write(578, 2)
    p.sub(647, "03    Image → Movie", "VIDEO   04:44")
    p.body(672, "Row m, Column n, Frame Index k 중에서 고르세요. 한 장의 Image는 f[m, n]으로 씁니다.")
    p.fill(708, "f[m, n,", 57, "]     /     같은 Pixel에서 밝기가 변하는 모습을 보려면", sz=10.5)
    p.fill(743, "고정할 값", 119, "      바꿀 값", 105, sz=10.5)
    p.text(
        L,
        773,
        "다음 쪽부터는 새 예제를 풉니다. 별도 Solutions에는 앞의 빈칸과 뒤의 연습문제 풀이가 모두 있습니다.",
        9.7,
        TEAL,
        True,
    )


CHOICE = [
    (
        "Sliding Window",
        "M = 4인 Causal Moving Average에서 y[6] = 2.5, y[7] = 4입니다.",
        "Window를 옮길 때 빠지는 x[3]이 −1이면 새로 들어오는 x[7]은 얼마인가요?",
        ["1.5", "5", "6", "7"],
    ),
    (
        "Aliasing",
        "x(t) = cos(2π · 7t)를 10 Hz로 0 ≤ t ≤ 0.5 s에서 기록합니다. t = 0을 포함합니다.",
        "cos(2πn − θ) = cos θ입니다. 같은 Sample을 만드는 0 ~ 5 Hz의 Frequency와 점의 수를 고르세요.",
        ["3 Hz,  5 samples", "7 Hz,  6 samples", "2 Hz,  5 samples", "3 Hz,  6 samples"],
    ),
    (
        "Shared Noise",
        "한 번의 실험 안에서 w[n] = b + e[n]입니다. b는 모든 n에 공통이고 실험마다 바뀝니다.",
        "b, e[0], …, e[8]은 모두 독립입니다. Var(b) = 4, Var(e[n]) = 9일 때 9개를 묶은 Mean의 Variance는?",
        ["5", "13 / 9", "1", "13"],
    ),
    (
        "Regularized Inverse",
        "한 무늬에서 H = 0.02, G = 0.010입니다. λ = 0일 때와 λ = 0.0004일 때를 비교하세요.",
        "두 경우의 Estimate를 순서대로 고르세요. H는 양의 실수입니다.",
        ["0.25,  0.50", "0.50,  0.50", "0.50,  0.25", "0.50,  0.125"],
    ),
    (
        "Expected MSE",
        "N = 20, σ = 0.20입니다. p = 2에서 Bias² = 0.006이고 p = 7에서 Bias² = 0.001입니다.",
        "09쪽의 가정에서 Expected MSE가 더 작은 Degree와 그때의 Expected MSE는?",
        ["p = 2,  0.006", "p = 2,  0.012", "p = 7,  0.001", "p = 7,  0.017"],
    ),
    (
        "Matched Filter",
        "p = [2, −1, 1], r = [0, 1, −1, 2, 0, −1]입니다. p가 r 안에 완전히 들어가는 Lag만 사용합니다.",
        "가장 큰 Inner Product를 주는 Lag와 Radar Range는? fₛ = 1 MHz, c = 3 × 10⁸ m/s입니다.",
        ["Lag 2,  300 m", "Lag 1,  300 m", "Lag 3,  450 m", "Lag 1,  150 m"],
    ),
]
SHORT = [
    (
        "Two clocks",
        "A, B는 일정한 간격으로 매초 8번, 12번씩 읽습니다. 두 장치 모두 t = 0에서 n = 0으로 시작합니다.",
        "A의 x[14]와 같은 시각의 B의 Index와 0 ≤ t < 2 s에서 두 장치가 동시에 읽는 횟수를 구하세요.",
        ["Index", 94, "      Count", 94],
    ),
    (
        "Echo recovery",
        "y[n] = x[n] + 0.5x[n−2]이고 n < 0에서 x[n] = 0입니다. y = [2, 1, 4, 0, 3]입니다.",
        "x[4]를 구하세요. 그다음 x[4] 대신 y[4] − 0.5y[2]를 썼을 때의 Error를 구하세요.",
        ["x[4]", 85, "      Error  (shortcut − correct)", 90],
    ),
    (
        "Noise budget",
        "일정한 Signal에 독립인 Zero-Mean Noise가 섞였습니다. 각 Sample의 Noise SD는 0.3 mV입니다.",
        "Centered Moving Average의 Noise SD를 0.08 mV 이하로 만드는 가장 작은 홀수 M과 L은?",
        ["M", 92, "      L", 92],
    ),
    (
        "Range & velocity",
        "Peak Lag는 640, Sampling Rate는 2 MHz, Carrier Frequency는 10 GHz입니다. 접근하면 v > 0입니다.",
        "Doppler Shift가 −6 kHz일 때 거리와 Radial Velocity, 이동 방향을 구하세요. c = 3 × 10⁸ m/s입니다.",
        ["Range", 78, "km      Velocity", 78, "m/s     Direction", 92],
    ),
    (
        "Orthogonality",
        "x = (2, −1, 2), y = (1, a, −2)입니다. 두 Vector의 Inner Product가 0입니다.",
        "a를 구하고, y의 마지막 값만 −2에서 0으로 바꾸었을 때 새로운 cos θ를 구하세요.",
        ["a", 95, "      cos θ", 118],
    ),
    (
        "Reverse the update",
        "Δt = 0.5 s이고 v[0], v[1], v[2], v[3]은 2, 5, 5, 3 m/s입니다. d[0] = 0입니다.",
        "각 구간의 평균 Acceleration을 순서대로 적고, Left Endpoint Rule로 d[3]을 구하세요.",
        ["Acceleration", 142, "m/s²      d[3]", 85, "m"],
    ),
]


def practice(p):
    for batch in (0, 1):
        p.page(
            "Multiple Choice",
            "각 문항에서 답을 하나만 고르고 아래에 근거가 되는 식을 적으세요. Index는 0부터 시작합니다.",
            f"PRACTICE   /   {batch + 1:02d} of 06",
            watch=(11,),
        )
        for j in range(3):
            n = batch * 3 + j
            y = 155 + 215 * j
            name, a, b, choices = CHOICE[n]
            p.sub(y, f"{n + 1:02d}    {name}", "INTERMEDIATE" if n < 3 else "UPPER INTERMEDIATE")
            p.body(y + 28, a, b, sz=10.5, dy=19)
            for k, option in enumerate(choices):
                x = L + 256 * (k % 2)
                yy = y + 80 + 29 * (k // 2)
                p.box(x, yy - 12, 15, 15, WHITE, SUB, 3)
                p.text(x + 7.5, yy - 1, "ABCD"[k], 8.7, SUB, True, "center")
                p.text(x + 24, yy, option, 10.5)
            p.write(y + 146, 2, 26)
    for batch in (0, 1):
        p.page(
            "Short Answer",
            "단위가 있는 값에는 단위를 적으세요. 계산에 쓴 식과 마지막 답을 구분하고 각 문항의 조건을 확인하세요.",
            f"PRACTICE   /   {batch + 3:02d} of 06",
            watch=(12,),
        )
        for j in range(3):
            n = batch * 3 + j
            y = 155 + 215 * j
            name, a, b, parts = SHORT[n]
            p.sub(y, f"{n + 7:02d}    {name}", "INTERMEDIATE" if n < 3 else "UPPER INTERMEDIATE")
            p.body(y + 28, a, b, sz=10.5, dy=19)
            p.write(y + 83, 3, 26)
            p.fill(y + 173, *parts, sz=10.4)
    p.page(
        "Written Response",
        "선택한 방법의 근거를 식으로 보이고, 결과가 실제 그림에서 어떻게 보일지 설명하세요.",
        "PRACTICE   /   05 of 06",
        watch=(13,),
    )
    p.sub(151, "13    ECG design constraint", "ADVANCED")
    p.body(
        177,
        "M = 7과 9만 비교합니다. Expected MSE는 Clean Signal이 변해서 생기는 D와 남은 Noise의",
        "Variance를 더한 D + σ²/M입니다. 독립인 Zero-Mean Noise입니다. σ는 근호로 두어도 됩니다.",
    )
    p.table(
        208,
        [
            ["M", "D (mV²)", "T (mV)   /   7 R Peaks", "Peak Retention"],
            ["7", "0.0004125", "40.748", None],
            ["9", "0.0009886", "47.109", None],
        ],
        [0.6, 1.3, 1.6, 1.3],
        26,
    )
    p.body(
        304,
        "05쪽처럼 H = T ÷ (7 × M)을 소수 셋째 자리까지 구하고 H ÷ 0.995 × 100을 정수로 반올림해 표를 채우세요.",
        "(a) 두 Expected MSE가 같아지는 σ를 구하고 σ = 0.12, 0.20 mV에서 각각 더 나은 M을 고르세요.",
        "(b) Peak Retention이 80% 이상이어야 한다면 σ = 0.20 mV에서 선택이 어떻게 바뀌나요?",
        sz=10.5,
    )
    p.write(362, 5, 25)
    p.sub(503, "14    Image restoration under a gain limit", "ADVANCED")
    p.body(
        530,
        "H = 0.01인 무늬에서만 Gain = H / (H² + λ) ≤ 20, λ ≥ 0입니다. Estimate = Gain × (HF + W)입니다.",
        "(a) 가능한 가장 작은 λ를 구하세요. 그때 F = 0.8이고 Noise가 없다면 Estimate는 얼마인가요?",
        "(b) 06쪽처럼 Noise가 있다면 λ = 0일 때와 바탕 및 가는 획을 비교하고, 원본이 있을 때 쓸 지표를 제안하세요.",
        sz=10.5,
        dy=19,
    )
    p.write(604, 7, 26)
    p.page(
        "Written Response",
        "새로운 조건을 읽고 필요한 가정을 직접 정하세요. 결론을 바꿀 수 있는 조건도 한 가지씩 찾아보세요.",
        "PRACTICE   /   06 of 06",
        watch=(13,),
    )
    p.sub(150, "15    Is the smoothest fit the best?", "UPPER INTERMEDIATE")
    p.body(
        177,
        "두 Model을 같은 Training Set에 맞추고, 별도의 Validation Set에서 확인했습니다.",
        "두 자료의 Noise는 서로 독립이며 크기가 같습니다. 같은 조건에서 새로 얻을 값을 예측하려 합니다.",
    )
    p.table(
        208,
        [["Degree", "Training RMSE", "Validation RMSE"], ["3", "0.16", "0.19"], ["12", "0.07", "0.28"]],
        [1, 1.5, 1.5],
        26,
    )
    p.body(
        311,
        "(a) 어떤 Degree를 선택하나요? 각각의 RMSE 차이를 숫자로 비교해 원인을 설명하세요.",
        "(b) Validation Set이 Training Set의 복사본이었다면 무엇이 잘못되나요? 더 나은 실험을 설계하세요.",
        sz=10.6,
    )
    p.write(362, 5, 25)
    p.sub(503, "16    Which echo is closer?", "ADVANCED")
    p.body(
        530,
        "Radar가 p = [1, −1, 2]를 보냈고 r = [0, 1, −1, 2, 0, 2, −2, 4]를 받았습니다. fₛ = 2 MHz입니다.",
        "(a) p가 r 안에 있는 모든 Lag에서 c[ℓ]를 구하고, 가장 큰 Score의 거리와 첫 Echo의 거리를 구하세요.",
        "(b) Lag 3에도 큰 값이 나오는 이유를 밝히고, 두 물체를 구별할 방법을 제안하세요.",
        "c = 3 × 10⁸ m/s이고, r은 겹치지 않는 두 Echo의 합입니다. 두 Echo는 각각 p의 양의 배수입니다.",
        sz=10.2,
        dy=19,
    )
    p.write(623, 6, 28)


GUIDED = [
    (
        "Measurement & Model",
        r"w[162]=x[162]-s[162]\approx0.935-0.999=-0.064\,\mathrm{mV}",
        "M을 바꿔도 이미 기록한 x[n]과 원래 s[n]은 각각 변하지 않습니다. 달라지는 것은 Output y[n]입니다.",
        "M = 7에서는 0.45 s 부근의 뾰족한 R Peak가 보입니다. M = 41에서는 주변과 비슷하게 낮아집니다.",
        "박동마다 생기는 꼭짓점을 찾는 목적이라면 두 후보 중 M = 7을 고릅니다.",
    ),
    (
        "River Temperature",
        r"t=120\times0.25\,\mathrm{h}=30\,\mathrm{h}\qquad x[120]\approx13.49\,^{\circ}\mathrm{C}",
        "24 h를 한 번 빼면 둘째 날 06:00입니다. A와 B의 차이는 약 17.71 − 13.49 = 4.22 °C입니다.",
        "세 기록에서 경과 시간이 30 h인 행을 찾으면 x[120]은 13.49 °C입니다. 30은 시간이므로 단위가 다릅니다.",
        "위치도 달라지면 예를 들어 x[j, n]으로 씁니다. j는 Sensor 번호, n은 Sample Index입니다.",
    ),
    (
        "Sampling & Aliasing",
        r"n=0.5\times40=20\qquad N=2\times40+1=81",
        "x[20]은 40 Hz에서 0.5 s의 값입니다. 2초 끝점까지 세면 81개이고 끝점을 빼면 80개입니다.",
        "4 Hz에서는 n/4초마다 읽습니다. 3 Hz와 −1 Hz의 Phase 차이가 2πn이라 매번 같은 값이 됩니다.",
        "예를 들어 0.25 s와 0.5 s 사이에서 파란 선이 솟아도 점을 잇는 선에는 그 굴곡이 없습니다.",
    ),
    (
        "Causal Moving Average",
        r"y[0]=\frac{1+0+0}{3}=\frac{1}{3}\qquad x[4]=3y[4]-x[2]-x[3]=11-2-5=4",
        "처음 두 칸에 Zero Padding을 적용합니다. 첫 Sample도 같은 M으로 나눕니다.",
        "마지막 묶음은 2, 5, x[4]입니다. 3 × y[4]는 이 묶음의 합이므로 나머지 두 값을 빼면 됩니다.",
        "찍을 점은 (3, 10/3), (4, 11/3)입니다. 모두 3보다 크고 4보다 작습니다.",
    ),
    (
        "Noise Reduction",
        r"y[162]\approx0.814\,\mathrm{mV}\qquad L=\frac{41-1}{2}=20\qquad \frac{0.12}{\sqrt{41}}\approx0.019\,\mathrm{mV}",
        "x[142]부터 x[182]까지입니다. H는 40.748 ÷ 49 ≈ 0.832, 36.996 ÷ 287 ≈ 0.129 mV입니다.",
        "0.832와 0.129를 각각 0.995로 나누면 약 84%, 13%입니다. 80% 조건을 통과한 M = 1과 7 중",
        "SNR이 10.6 dB로 더 큰 M = 7을 고릅니다. Noise가 줄어도 Peak가 무너지면 박동을 찾기 어렵습니다.",
    ),
    (
        "Image Restoration",
        r"\frac{1}{H}=100\qquad\frac{0.01}{0.0001+0.001}\approx9.09\qquad 9.09\times0.008\approx0.0727",
        "Inverse Filter에서 Noise는 100 × 0.002 = 0.2입니다. Regularization 후에는 약 0.0182입니다.",
        "이 무늬는 원래 크기를 잃습니다. 그러나 수많은 다른 무늬에서 Noise가 크게 커지는 일을 막습니다.",
        "전체 Pixel의 Error를 합치면 이득일 수 있습니다. 화면에서 PSNR은 3.2 dB에서 19.4 dB로 높아집니다.",
    ),
    (
        "Echo & Inverse System",
        r"\hat x[4]=0-0.6\times0=0\qquad y[4]-0.6\,y[2]=0-0.6\times0.6=-0.36",
        "y[2]에 들어 있던 Echo는 이미 x[0]이 늦게 도착한 것입니다. 복원한 x[2]는 0입니다.",
        "y[2]를 그대로 쓰면 이전 Echo가 한 번 더 빠지며 n = 4에 음의 Pulse가 생깁니다.",
        "이전 Estimate를 쓰는 이유는 그 시점에 실제로 보낸 양만 빼기 위해서입니다.",
    ),
    (
        "Radar Range & Doppler Shift",
        r"\tau=\frac{2\times45{,}000}{3\times10^8}=300\,\mu\mathrm{s}\qquad \ell=2\times10^6\times300\times10^{-6}=600",
        "45 km에서 Lag는 600입니다. 1칸은 0.5 μs이고 Range로 바꾸면 75 m입니다.",
        "멀어지면 v = −120 m/s, Doppler Shift = −8 kHz입니다. 크기는 그대로이고 부호만 바뀝니다.",
        "Time Delay는 거리, Doppler Shift는 접근하거나 멀어지는 빠르기를 알려 줍니다.",
    ),
    (
        "Model Selection",
        r"0.94-0.81=0.13\,\mathrm{mV}\qquad \frac{0.15^2\times6}{30}=0.0045\qquad \frac{0.15^2\times16}{30}=0.012",
        "Residual에 R Peak의 빠른 변화도 남을 수 있습니다. Residual을 전부 Noise로 보면 놓치는 부분입니다.",
        "Data RMSE는 p = 15에서, True RMSE는 p = 5에서 더 작습니다. 두 수치는 비교 대상이 다릅니다.",
        "p를 높이면 Bias가 줄어도 Variance가 커져 새로 관찰한 자료에서 불리할 수 있습니다.",
    ),
    (
        "Inner Product & Correlation",
        r"3a+6=0\quad\Longrightarrow\quad a=-2\qquad c[1]=1+4+1=6",
        "Lag 2에서 2 × 1 + (−1) × 2 + 0 × (−1) = 0입니다. 세 Score는 순서대로 0, 6, 0입니다.",
        "Lag 1에서 Template이 딱 맞습니다. 2 MHz로 읽으면 1칸이 1 / 2,000,000 s = 0.5 μs입니다.",
        "Lag를 시각으로 바꿀 때는 Sampling Rate로 나눕니다. 반대로 시각을 칸 수로 바꿀 때는 곱합니다.",
    ),
    (
        "Accumulation & Uncertainty",
        r"v[3]=15,\quad v[4]=20\ \mathrm{m/s}\qquad d[3]=30,\quad d[4]=60\ \mathrm{m}",
        "구간마다 시작할 때의 낮은 Velocity를 써서 80 − 60 = 20 m를 놓쳤습니다. Δt를 줄이면 차이가 작아집니다.",
        "95% 범위는 120 ± 4.9이므로 115.1 ~ 124.9 m/s입니다. SD를 절반으로 줄이려면 N = 64입니다.",
        "이는 독립인 Noise에 대한 계산입니다. 모든 측정에 공통으로 섞인 값은 반복해도 없어지지 않습니다.",
    ),
    (
        "Predictions & Movie",
        r"\mathrm{SD}=\frac{\sigma}{\sqrt{M}}\qquad\tau=\frac{2R}{c}\qquad\mathrm{Gain}=\frac{|H|}{|H|^2+\lambda}",
        "M이 9배면 Noise SD는 1/3, Range가 2배면 Delay는 2배입니다. λ가 커지면 |H| > 0에서 Gain이 줄어듭니다.",
        "SNR = 10 log₁₀(20 / 0.2) = 20 dB입니다. 짧은 R Peak가 낮아져도 전체 Error Energy는 작을 수 있습니다.",
        "Movie는 f[m, n, k]로 씁니다. Row m과 Column n을 고정하고 Frame Index k만 바꿉니다.",
    ),
]


def guided_key(p):
    for group, title in enumerate(["Signals & systems", "Noise, distortion & radar", "Models & interpretation"]):
        p.page(
            title,
            "각 항목 번호는 필기 노트의 쪽수입니다. 빈칸의 값과 함께 그 값이 화면의 무엇을 가리키는지 확인하세요.",
            f"GUIDED NOTES   /   {group * 4 + 1:02d} - {group * 4 + 4:02d}",
            watch=((1, 2, 3), (4, 5, 6), (7, 8, 9))[group],
        )
        for j in range(4):
            k = group * 4 + j
            name, eq, *lines = GUIDED[k]
            y = 151 + j * 163
            p.sub(y, f"{k + 1:02d}    {name}")
            p.eq(y + 11, eq, 15.6, 52)
            p.body(y + 85, *lines, sz=10.05, dy=18)


KEY = [
    (
        "B    /    5",
        "두 묶음의 합은 4 × 2.5 = 10, 4 × 4 = 16입니다. 두 합의 차이는 들어온 값에서 빠진 값을 뺀 것입니다.",
        "x[7] − x[3] = 6입니다. x[3] = −1을 넣으면 x[7] = 6 + (−1) = 5입니다.",
    ),
    (
        "D    /    3 Hz,  6 samples",
        "cos(2π · 7n/10) = cos(2πn − 2π · 3n/10) = cos(2π · 3n/10)입니다.",
        "t = n/10에서 0 ≤ n ≤ 5이므로 0, 1, 2, 3, 4, 5를 모두 포함합니다.",
    ),
    (
        "A    /    5",
        "9개의 Mean은 b와 e들의 Mean을 합한 값입니다. b는 아홉 번 더해도 9로 나누면 하나가 남습니다.",
        "서로 독립이므로 Variance는 4 + 9/9 = 5입니다. 13/9는 b까지 매번 새로 뽑는 경우의 답입니다.",
    ),
    (
        "C    /    0.50,  0.25",
        "처음은 0.010 / 0.02 = 0.50입니다. λ = 0.0004일 때 Gain은 0.02 / (0.0004 + 0.0004) = 25입니다.",
        "25 × 0.010 = 0.25입니다. λ가 H²과 같으면 Gain이 원래의 절반이 됩니다.",
    ),
    (
        "B    /    p = 2,  MSE = 0.012",
        "p = 2이면 0.006 + 0.04 × 3/20 = 0.012, p = 7이면 0.001 + 0.04 × 8/20 = 0.017입니다.",
        "p가 커지면서 Bias²가 0.005 줄었지만 Variance는 0.010만큼 늘었습니다.",
    ),
    (
        "D    /    Lag 1,  150 m",
        "Lag 0부터 3까지 Score는 [−2, 5, −4, 3]입니다. 예를 들어 Lag 1에서 2 × 1 + 1 + 2 = 5입니다.",
        "1 MHz에서 한 칸은 1 μs입니다. R = 3 × 10⁸ × 10⁻⁶ / 2 = 150 m입니다.",
    ),
    (
        "Index 21    /    8 readings",
        "A의 14번은 14/8 = 1.75 s이고 B의 1.75 × 12 = 21번과 일치합니다.",
        "동시에 읽으려면 n/8 = m/12이어야 하므로 n = 2k, m = 3k입니다. t = k/4에서 k는 0부터 7입니다.",
    ),
    (
        "1.5    /    −0.5",
        "x[0] = 2, x[2] = 4 − 0.5 × 2 = 3, x[4] = 3 − 0.5 × 3 = 1.5입니다.",
        "y[2]를 쓰면 3 − 0.5 × 4 = 1입니다. 따라서 Error는 1 − 1.5 = −0.5입니다.",
    ),
    (
        "M = 15    /    L = 7",
        "0.30 / √M ≤ 0.08을 풀면 M ≥ (0.30 / 0.08)² = 14.0625입니다. 가장 작은 홀수는 15입니다.",
        "M = 2L + 1에서 L = 7입니다. 이때 Noise SD는 약 0.0775 mV입니다.",
    ),
    (
        "48 km    /    −90 m/s,  receding",
        "τ = 640 / (2 × 10⁶) = 320 μs입니다. R = 3 × 10⁸ × 320 × 10⁻⁶ / 2 = 48,000 m입니다.",
        "v = (3 × 10⁸) × (−6,000) / (2 × 10¹⁰) = −90 m/s입니다. 음수이므로 멀어집니다.",
    ),
    (
        "a = −2    /    cos θ = 4 / (3√5)",
        "처음에는 2 − a − 4 = 0에서 a = −2입니다. 바꾼 y = (1, −2, 0)과 x의 Inner Product는 4입니다.",
        "두 길이는 각각 3과 √5입니다. 따라서 cos θ = 4 / (3√5) ≈ 0.596입니다.",
    ),
    (
        "[6, 0, −4] m/s²    /    6 m",
        "연속한 Velocity의 차이는 3, 0, −2입니다. 각각 0.5 s로 나누어 [6, 0, −4] m/s²를 얻습니다.",
        "각 구간의 첫 값을 쓰면 d[3] = (2 + 5 + 5) × 0.5 = 6 m입니다. 마지막 값 3은 쓰지 않습니다.",
    ),
]


def practice_key(p):
    for group, title in enumerate(["Multiple Choice", "Short Answer"]):
        p.page(
            title,
            "답이 다르면 먼저 Index, 단위, 적용한 가정을 확인하세요. 그다음 식에 숫자를 대입한 순서를 비교하세요.",
            ["PRACTICE   /   01 - 06", "PRACTICE   /   07 - 12"][group],
            watch=(11 + group,),
        )
        for j in range(6):
            k = group * 6 + j
            ans, *lines = KEY[k]
            y = 159 + j * 108
            p.sub(y, f"{k + 1:02d}    {(CHOICE + SHORT)[k][0]}")
            p.text(R, y, ans, 10.5, TEAL, True, "right")
            p.body(y + 28, *lines, sz=10.3, dy=21)
            if j < 5:
                p.line(L, y + 76, R, y + 76)
    p.page(
        "Written Response",
        "식과 계산, 실제 의미를 연결했는지 확인하세요. 다른 방법을 썼다면 아래 조건을 만족하는지 비교하세요.",
        "PRACTICE   /   13 - 16",
        watch=(13,),
    )
    p.sub(151, "13    ECG design constraint", "Threshold   σ ≈ 0.1347 mV")
    p.eq(
        165,
        r"\sigma^2\left(\frac{1}{7}-\frac{1}{9}\right)=0.0009886-0.0004125\qquad \sigma=\sqrt{0.0005761\times\frac{63}{2}}",
        15.4,
        56,
    )
    p.body(
        244,
        "σ = 0.12 mV에서 M = 7, 9의 Expected MSE는 약 0.002470, 0.002589 mV²입니다. M = 7이 낫습니다.",
        "σ = 0.20 mV이면 약 0.006127, 0.005433 mV²로 M = 9가 낫습니다. 하지만 75%는 80%에 못 미칩니다.",
        "H는 40.748 ÷ 49 ≈ 0.832, 47.109 ÷ 63 ≈ 0.748입니다. 0.995로 나눠 84%, 75%이므로 M = 7만 남습니다.",
        sz=10.15,
        dy=19,
    )
    p.sub(326, "14    Image restoration under a gain limit", "λ ≥ 0.0004")
    p.eq(
        340,
        r"\frac{0.01}{0.01^2+\lambda}\leq20\quad\Longrightarrow\quad\lambda\geq\frac{0.01}{20}-0.0001=0.0004",
        15.5,
        54,
    )
    p.body(
        419,
        "λ = 0.0004이면 Gain은 20입니다. G = 0.01 × 0.8 = 0.008이므로 Estimate는 20 × 0.008 = 0.16입니다.",
        "바탕의 Noise는 덜 커지지만 이 가는 무늬의 대비는 원래의 20%만 남습니다. 원본이 있다면 PSNR 또는",
        "MSE로 전체를 비교하고 가는 획이 있는 작은 구역만 따로 비교하면 두 효과를 구분할 수 있습니다.",
        sz=10.2,
        dy=18,
    )
    p.sub(499, "15    Training vs. validation", "Degree   3")
    p.body(
        524,
        "p = 12는 Training RMSE가 0.09 작고 Validation RMSE는 0.09 큽니다. 두 RMSE의 차이도 0.03에서",
        "0.21로 커집니다. 이는 Overfitting의 징후입니다. 새 자료를 예측할 목적이므로 p = 3을 선택합니다.",
        "같은 자료를 복사하면 이미 맞춘 Noise까지 평가에 들어갑니다. 별도로 얻은 관측을 미리 분리해 두고",
        "Model을 맞출 때는 쓰지 않습니다. 최종 성능은 선택에도 쓰지 않은 Test Set에서 확인합니다.",
        sz=10.3,
        dy=19,
    )
    p.sub(640, "16    Two echoes", "최대 Score    375 m     /     첫 Echo    75 m")
    p.body(
        668,
        "Lag 0부터 5까지 Score는 [−3, 6, −3, 6, −6, 12]입니다. 한 칸은 75 m이므로 Lag 5는 375 m입니다.",
        "Lag 3의 [2, 0, 2]에서는 첫 Echo의 끝과 둘째 Echo의 시작이 섞여 2 + 0 + 4 = 6이 됩니다.",
        "p의 Energy는 6입니다. Lag 5에 놓인 12/6 = 2배의 p를 r에서 빼면 [0, 1, −1, 2, 0, 0, 0, 0]입니다.",
        "다시 계산한 최대 Score는 Lag 1에서 6입니다. 가까운 Echo는 75 m이고 Lag 3은 물체가 아닙니다.",
        sz=10.3,
        dy=20,
    )


def main(*, notes_only=False):
    register_fonts(ROOT / "tmp" / "pdfs")
    notes = Book(1, "notes", len(NOTE_LABELS), SITE, page_labels=NOTE_LABELS)
    for section in (
        intro,
        river,
        sampling,
        moving,
        noise,
        before_restoration,
        before_2d,
        restoration,
        before_echo,
        echo,
        radar,
        models,
        inner,
        calculus,
        review,
        practice,
    ):
        section(notes)
    notes.close()
    if notes_only:
        return
    key = Book(1, "solutions", 6, SITE)
    guided_key(key)
    practice_key(key)
    key.close()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--notes-only", action="store_true", help="Leave the separate solutions PDF unchanged.")
    main(notes_only=parser.parse_args().notes_only)

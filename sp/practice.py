"""Small standalone NumPy experiments for the lesson download buttons."""

import json
from dataclasses import dataclass
from textwrap import dedent


@dataclass(frozen=True)
class _Practice:
    question: str
    idea: str
    inputs: str
    experiment: str
    check: str
    transfer: str
    reasoning: str


_PRACTICE = {
    2: _Practice(
        "1 Hz와 3 Hz 코사인파를 표본만 보고 구별할 수 있을까요?",
        r"1초를 $f_s$등분하고 $t=n/f_s$초에서 $\cos(2\pi ft)$를 읽습니다. 다음 1초의 첫 점은 제외합니다.",
        "fs = 4  # 초당 표본 수를 8로 바꿔 보세요.",
        """
        t = np.arange(fs) / fs
        slow = np.cos(2 * np.pi * t)
        fast = np.cos(6 * np.pi * t)
        different = np.flatnonzero(abs(slow - fast) > 1e-12)
        print("시각 (초)", t.round(3))
        print("1 Hz 표본", slow.round(3))
        print("3 Hz 표본", fast.round(3))
        if different.size:
            print(f"두 값이 처음 달라지는 시각은 {t[different[0]]:.3f}초입니다.")
        else:
            print("두 파형의 표본이 모두 겹칩니다.")
        """,
        """
        # cos(A) − cos(B) = −2 sin((A+B)/2) sin((A−B)/2)
        gap = 2 * np.sin(4 * np.pi * t) * np.sin(2 * np.pi * t)
        np.testing.assert_allclose(slow - fast, gap, atol=1e-12)
        """,
        "4 Hz로 읽을 때 5 Hz 코사인파도 1 Hz처럼 보일까요?",
        r"네. 두 파형의 회전 수 차이는 $4t$입니다. $t=n/4$초마다 정확히 $n$바퀴 차이가 나므로 코사인값이 같습니다.",
    ),
    3: _Practice(
        "센서의 비트 수를 늘리면 잘린 봉우리를 되찾을 수 있을까요?",
        r"−1 V부터 1 V까지를 $2^b$칸으로 나누고 각 칸의 가운데 값을 기록합니다. 범위를 벗어나면 가장 가까운 끝 칸을 씁니다.",
        """
        bits = 3  # 8로 바꾼 뒤 최대 오차를 비교하세요.
        gain = 2  # 다음에는 입력 이득을 1로 낮추세요.
        """,
        """
        t = np.arange(25) / 24
        x = gain * 0.6 * np.cos(4 * np.pi * t)
        levels = 2**bits
        step = 2 / levels
        code = np.clip(np.floor((x + 1) / step), 0, levels - 1)
        out = -1 + (code + 0.5) * step
        outside = abs(x) > 1
        print(f"입력 최댓값 {x.max():.4f} V → 기록 최댓값 {out.max():.4f} V")
        print(f"범위를 넘은 표본 {outside.sum()}개, 최대 절대 오차 {max(abs(out - x)):.4f} V")
        """,
        """
        # 입력이 범위 안에 있으면 오차가 한 칸의 절반을 넘지 않습니다.
        assert np.all(abs(out - x)[~outside] <= step / 2 + 1e-12)
        np.testing.assert_allclose(abs(out[outside]), 1 - step / 2)
        """,
        "최대 절댓값이 0.6 V인 입력에 이득을 최대 몇 배로 설정할 수 있을까요?",
        r"범위를 넘지 않으려면 $0.6G\le 1$이어야 합니다. 따라서 이득은 최대 $5/3$배입니다. 비트 수는 이 한계를 바꾸지 않습니다.",
    ),
    4: _Practice(
        "네 칸짜리 무늬를 두 칸 옮기면 모든 값이 겹칠까요?",
        r"블록 [2, 1, 2, −1]을 양쪽으로 반복합니다. 한 곳이라도 $x[n+N]-x[n]\ne 0$이면 $N$은 주기가 아닙니다.",
        """
        shift = 2  # 4 또는 8로 바꿔 보세요.
        defect = False  # True로 바꾸면 11번 표본만 1만큼 커집니다.
        """,
        """
        def signal(n):
            block = np.array([2, 1, 2, -1])
            return block[n % 4] + int(defect) * (n == 11)

        n = np.arange(-3, 17)
        gap = signal(n + shift) - signal(n)
        print("비교한 번호", n)
        print("이동 후 차이", gap)
        print("값이 다른 번호", n[gap != 0])
        """,
        """
        # 정상 블록은 4의 배수만큼 옮기면 일치합니다. 11번만 바꾸면 그 자리에서 어긋납니다.
        assert shift > 0
        assert bool(np.all(gap == 0)) == (shift % 4 == 0 and not defect)
        """,
        "11번을 바꾸지 않았을 때 12가 주기라면 기본 주기도 12일까요?",
        "기본 주기는 4입니다. −1은 네 칸마다 한 번 나와서 1, 2, 3칸 이동은 실패합니다. 12칸 이동은 블록 세 개를 건너뜁니다.",
    ),
    5: _Practice(
        "진폭 1인 두 진동을 더했는데 진폭이 그대로일 수 있을까요?",
        r"같은 2 Hz 파형 두 개의 시작 각도가 $\phi$만큼 다르면 합성 진폭은 $|1+A e^{j\phi}|$입니다. $A$는 둘째 파형의 진폭입니다.",
        """
        degrees = 120  # 위상 차이를 0도와 180도로 바꿔 보세요.
        amplitude = 1.0  # 둘째 진폭을 0.5로 줄여 보세요.
        """,
        """
        phi = np.deg2rad(degrees)
        vector = 1 + amplitude * np.exp(1j * phi)
        angle = 4 * np.pi * np.arange(8) / 8
        wave = np.cos(angle) + amplitude * np.cos(angle + phi)
        print(f"합성 진폭 {abs(vector):.3f}")
        print("두 파형을 직접 더한 표본", wave.round(3))
        """,
        """
        # 먼저 벡터를 더하고 회전시켜도 같은 표본을 얻습니다.
        predicted = (vector * np.exp(1j * angle)).real
        np.testing.assert_allclose(wave, predicted, atol=1e-12)
        """,
        "둘째 진폭이 0.5라면 위상만 바꿔서 완전히 상쇄할 수 있을까요?",
        "두 벡터가 정반대인 180도에서 합의 길이가 가장 짧습니다. 이때도 1 − 0.5 = 0.5가 남으므로 완전히 상쇄할 수 없습니다.",
    ),
    6: _Practice(
        "두 계단을 빼면 마지막으로 남는 표본은 몇 번일까요?",
        r"$u[n]$은 0번부터 1이고 그 앞은 0입니다. $w[n]=u[n-k]-u[n-k-L]$에서 둘째 계단이 켜지는 순간을 찾아보세요.",
        """
        start = 1  # 시작 번호를 −2로 바꿔 보세요.
        length = 4  # 길이를 1로 줄여 보세요.
        """,
        """
        n = np.arange(start - 2, start + length + 2)
        on = (n >= start).astype(int)
        off = (n >= start + length).astype(int)
        window = on - off
        print("표본 번호", n)
        print("두 계단의 차이", window)
        print("창에 남은 번호", n[window == 1])
        """,
        """
        assert length > 0
        np.testing.assert_array_equal(n[window == 1], np.arange(start, start + length))
        assert window.sum() == length
        """,
        "−2번부터 2번까지 양 끝을 모두 남기려면 둘째 계단을 어디서 켤까요?",
        "−2, −1, 0, 1, 2의 다섯 칸이 필요합니다. 첫 계단은 −2번에서, 둘째 계단은 −2 + 5 = 3번에서 켭니다.",
    ),
    7: _Practice(
        "두 녹음을 합치는 순서가 포화 장치의 출력을 바꿀까요?",
        r"장치 $T$는 ±1을 넘는 부분을 잘라 냅니다. 선형 장치라면 항상 $T(au+bv)=aT(u)+bT(v)$여야 합니다.",
        """
        a = 1.0  # 두 계수를 모두 0.25로 낮춰 보세요.
        b = 1.0
        """,
        """
        u = np.array([0, 1, 2, 1, 0, -1, 0]) / 2
        v = np.array([0, 0, 1, 2, 1, 0, 0]) / 2
        mix = a * u + b * v
        first = np.clip(mix, -1, 1)
        second = a * np.clip(u, -1, 1) + b * np.clip(v, -1, 1)
        print("합친 뒤 처리", first)
        print("처리한 뒤 합친 값", second)
        print("결과가 다른 번호", np.flatnonzero(~np.isclose(first, second)))
        """,
        """
        # 두 원본은 ±1 이내이므로 합친 뒤 한계를 넘은 만큼만 차이가 납니다.
        np.testing.assert_allclose(abs(first - second), np.maximum(abs(mix) - 1, 0))
        """,
        "두 계수가 모두 0.25일 때 결과가 같으면 선형이라고 결론 내릴 수 있을까요?",
        "한 쌍의 일치로는 부족합니다. 두 계수가 모두 1이면 2번에서 1 + 0.5를 먼저 자른 값은 1이고 따로 처리한 합은 1.5입니다. 이 반례 하나로 선형성이 깨집니다.",
    ),
    8: _Practice(
        "FFT로 합성곱을 계산하면 끝의 값이 왜 앞으로 올까요?",
        r"길이가 $L_x,L_h$인 두 배열의 선형 합성곱은 $L_x+L_h-1$칸입니다. 길이 $N$의 DFT에서는 번호를 $N$으로 나눈 나머지가 같은 항이 더해집니다.",
        "size = 4  # 변환 길이를 5, 6, 7로 늘려 보세요. 최소 길이는 4입니다.",
        """
        x = np.array([1, 2, 0, 1])
        h = np.array([1, -1, 2])
        linear = np.convolve(x, h)
        product = np.fft.fft(x, size) * np.fft.fft(h, size)
        circular = np.fft.ifft(product).real
        print("선형 합성곱", linear)
        print("FFT로 얻은 결과", circular.round(4))
        print("앞으로 돌아오는 값", linear[size:])
        """,
        """
        # N번부터는 첫 칸으로 돌아가 더합니다.
        folded = np.zeros(size)
        for n, value in enumerate(linear):
            folded[n % size] += value
        np.testing.assert_allclose(circular, folded, atol=1e-12)
        """,
        "변환 길이가 5라면 첫 칸은 얼마일까요?",
        "선형 합성곱의 0번 값은 1이고 마지막 5번 값은 2입니다. 두 번호를 5로 나눈 나머지가 0이므로 첫 칸은 3입니다. 길이를 6으로 늘리면 둘이 분리됩니다.",
    ),
    9: _Practice(
        "서로 다른 두 메아리 장치를 어떤 입력으로 구별할까요?",
        r"$y[n]=x[n]+0.5x[n-d]$에서 장치 A의 지연은 한 칸입니다. 장치 B의 지연을 바꾸며 교대 신호와 한 점짜리 신호를 시험합니다.",
        "delay = 3  # 장치 B의 지연을 2칸으로 바꿔 보세요. 1~8 사이의 정수를 씁니다.",
        """
        n = np.arange(-4, 9)

        def compare(x):
            a = x(n) + 0.5 * x(n - 1)
            b = x(n) + 0.5 * x(n - delay)
            return np.flatnonzero(a != b)

        # 음의 번호에서도 교대 신호는 계속 이어집니다.
        alternating = n[compare(lambda k: (-1.0)**k)]
        impulse = n[compare(lambda k: (k == 0).astype(float))]
        print("교대 신호에서 두 출력이 다른 번호", alternating)
        print("한 점 신호에서 두 출력이 다른 번호", impulse)
        """,
        """
        # 교대 신호의 주기는 2입니다. 지연이 홀수이면 두 반사음의 부호가 같습니다.
        assert alternating.size == (0 if delay % 2 else len(n))
        np.testing.assert_array_equal(impulse, [] if delay == 1 else [1, delay])
        """,
        "두 장치에 음의 시각부터 계속 1을 넣으면 지연을 알 수 있을까요?",
        "어느 시각에서나 원래 값은 1이고 지연된 값도 1입니다. 출력이 항상 1.5여서 반사음의 도착 시각을 알아낼 수 없습니다.",
    ),
    10: _Practice(
        "처음 저장된 값은 입력이 끝난 뒤에도 남을까요?",
        r"$y[n]=x[n]+ay[n-1]$을 두 번 계산합니다. 같은 입력을 넣고 시작 직전의 출력 $y[-1]$만 바꾸면 초기값의 영향을 분리할 수 있습니다.",
        """
        a = 0.8  # −0.8과 1로도 실험하세요.
        initial = 2.0  # 시작 직전의 출력
        """,
        """
        n = np.arange(17)
        x = (n < 3).astype(float)

        def run(previous):
            y = np.zeros(len(x))
            for k, value in enumerate(x):
                y[k] = value + a * previous
                previous = y[k]
            return y

        effect = run(initial) - run(0)
        print("처음 다섯 칸에 남은 초기값의 영향", effect[:5].round(4))
        print(f"16번에 남은 영향 {effect[-1]:.5f}")
        """,
        """
        # 0번을 계산할 때도 이미 a를 한 번 곱합니다.
        np.testing.assert_allclose(effect, initial * a**(n + 1), atol=1e-12)
        """,
        "처음 저장한 값이 2이고 a가 −0.5이면 2번 출력에 얼마가 남을까요?",
        r"0번, 1번, 2번까지 세 번 곱합니다. 영향은 −1, 0.5, −0.25 순서입니다. 부호가 번갈아 바뀌고 절댓값은 매번 절반이 됩니다.",
    ),
    11: _Practice(
        "합성곱의 한 칸에 입력 표본들은 각각 얼마나 기여할까요?",
        r"$y[n]=\sum_k x[k]h[n-k]$에서 $k$가 커지면 $h$를 읽는 번호는 작아집니다. 배열 밖의 값은 0으로 둡니다.",
        "n = 2  # 출력 번호를 0부터 5까지 바꿔 보세요.",
        """
        x = np.array([1, 2, -1, 3])
        h = np.array([2, 1, -1])
        k = np.arange(len(x))
        valid = (0 <= n - k) & (n - k < len(h))
        weights = np.zeros_like(x)
        weights[valid] = h[n - k[valid]]
        terms = x * weights
        print("입력 번호 k", k)
        print("대응하는 h[n−k]", weights)
        print("각 항의 기여", terms)
        print(f"y[{n}] = {terms.sum()}")
        """,
        """
        full = np.convolve(x, h)
        assert terms.sum() == full[n]
        print("전체 출력", full)
        """,
        "마지막 출력이 5번인 이유는 무엇이고 그 값은 얼마일까요?",
        "마지막 입력 번호 3과 응답의 마지막 번호 2를 더하면 5입니다. 이때는 한 쌍만 남아 3 × (−1) = −3입니다.",
    ),
    12: _Practice(
        "이동 평균으로 주기 4인 진동만 지울 수 있을까요?",
        r"주기 16과 4인 코사인파를 더합니다. 각 성분의 진폭 배율은 $M$개 벡터를 평균한 뒤 구한 길이 $|\frac{1}{M}\sum_{k=0}^{M-1} e^{-j\omega k}|$입니다.",
        "m = 4  # 평균에 넣을 표본 수를 3이나 8로 바꿔 보세요. 범위는 1~12입니다.",
        """
        n = np.arange(33)
        omega = 2 * np.pi / np.array([16, 4])
        response = np.array([np.exp(-1j * w * np.arange(m)).mean() for w in omega])
        x = np.cos(omega[0] * n) + np.cos(omega[1] * n)
        # 0번 이전의 입력은 0으로 둡니다.
        y = np.convolve(x, np.ones(m) / m)[:len(n)]
        steady = (np.exp(1j * np.outer(n, omega)) @ response).real
        print("주기 16과 4의 진폭 배율", abs(response).round(4))
        print("실제 출력의 첫 다섯 값", y[:5].round(4))
        print("처음부터 진동이 이어졌을 때의 예측", steady[:5].round(4))
        """,
        """
        # 과거 표본이 모두 채워진 뒤부터 주파수 응답으로 예측한 값과 비교합니다.
        np.testing.assert_allclose(y[m-1:], steady[m-1:], atol=1e-12)
        """,
        "8개씩 평균을 내면 주기 4인 성분과 주기 16인 성분이 모두 사라질까요?",
        "주기 4인 성분은 두 바퀴를 채워 합이 0입니다. 주기 16인 성분의 벡터는 반 바퀴에 걸쳐 있어 서로 완전히 상쇄되지 않습니다.",
    ),
    13: _Practice(
        "50 Hz 간섭을 줄이면서 55 Hz 성분을 얼마나 남길 수 있을까요?",
        r"초당 200개를 읽습니다. $\omega_0=2\pi f_0/200$에서 영점은 $e^{\pm j\omega_0}$, 극점은 $r e^{\pm j\omega_0}$입니다. 진폭 배율은 영점까지의 거리 곱을 극점까지의 거리 곱으로 나눈 값입니다.",
        """
        center = 50  # 제거할 주파수 (10~90 Hz)
        radius = 0.85  # 극점 반지름을 0.5, 0.95, 0.99로 바꿔 보세요.
        """,
        """
        angle = 2 * np.pi * center / 200
        zeros = np.exp(1j * np.array([angle, -angle]))
        poles = radius * zeros
        freq = np.array([center, center + 5])
        z = np.exp(2j * np.pi * freq / 200)
        gain = np.array([abs(point - zeros).prod() / abs(point - poles).prod() for point in z])
        for f, g in zip(freq, gain):
            print(f"{f} Hz의 진폭 배율 {g:.4f}")
        print("통과 대역의 배율을 따로 조정하지 않았습니다.")
        """,
        """
        # 같은 전달함수를 다항식으로 계산합니다.
        top = z**2 - 2 * np.cos(angle) * z + 1
        bottom = z**2 - 2 * radius * np.cos(angle) * z + radius**2
        np.testing.assert_allclose(gain, abs(top / bottom), atol=1e-12)
        assert gain[0] < 1e-12
        """,
        "반지름을 0.5에서 0.95로 늘리면 필터의 진동은 더 빨리 사라질까요?",
        r"오히려 오래 남습니다. 진동 크기의 포락선은 $r^n$에 비례합니다. 10칸 뒤에 $0.5^{10}$은 약 0.001이지만 $0.95^{10}$은 약 0.60입니다.",
    ),
    14: _Practice(
        "방향 하나로 신호를 근사할 때 오차가 가장 작은 계수는 무엇일까요?",
        r"방향 $u$의 배수 중 $x$와 가장 가까운 점은 $c_* u$입니다. $c_*=(u^T x)/(u^T u)$이면 잔차 $x-c_* u$는 $u$와 직교합니다. 코드의 `@`는 두 벡터의 내적입니다.",
        """
        u = np.array([1, 1, 1, 1])  # [1, 1, -1, -1]로도 실험하세요.
        delta = 0.5  # 최적 계수에서 벗어난 양을 0과 −0.5로 바꿔 보세요.
        """,
        """
        x = np.array([4, 2, 1, 1])
        c = (u @ x) / (u @ u)
        residual = x - c * u
        changed = x - (c + delta) * u
        print(f"최적 계수 {c:g}, 근사 신호", c * u)
        print(f"잔차와 방향의 내적 {residual @ u:g}")
        print(f"제곱오차 합은 {residual @ residual:g}에서 {changed @ changed:g}로 바뀝니다.")
        """,
        """
        # 직교하기 때문에 제곱오차 합의 증가분은 이동 거리의 제곱입니다.
        np.testing.assert_allclose(residual @ u, 0, atol=1e-12)
        increase = changed @ changed - residual @ residual
        np.testing.assert_allclose(increase, delta**2 * (u @ u), atol=1e-12)
        """,
        "방향 벡터를 두 배로 늘리면 최적 근사 신호도 두 배가 될까요?",
        "내적 공식의 분자는 2배, 분모는 4배가 되어 계수가 절반으로 줄어듭니다. 계수와 방향 벡터를 곱하면 처음과 같은 근사 신호가 됩니다.",
    ),
}


def notebook(number: int) -> bytes:
    """Build an unexecuted nbformat 4.5 notebook, without importing the app."""
    if number not in _PRACTICE:
        raise ValueError("Python practice is available for lectures 2–14.")
    lab = _PRACTICE[number]
    cells = []

    def add(name, source, kind="markdown"):
        cell = {
            "cell_type": kind,
            "id": f"lec{number:02d}-{name}",
            "metadata": {"name": name},
            "source": source.strip().splitlines(keepends=True),
        }
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
        cells.append(cell)

    add(
        "question",
        f"# {number}강 · {lab.question}\n\n{lab.idea}\n\n"
        "먼저 결과를 예상하세요. Python 3과 NumPy가 설치된 환경에서 위에서 아래로 실행한 뒤, "
        "첫 코드 셀의 값을 바꾸고 다시 실행하세요.",
    )
    add("inputs", "import numpy as np\n\n" + dedent(lab.inputs).strip(), "code")
    add("experiment", dedent(lab.experiment), "code")
    add("check", dedent(lab.check).strip() + '\nprint("검산을 통과했습니다.")', "code")
    add("transfer", f"## 한 걸음 더\n\n{lab.transfer}")
    add("reasoning", f"**풀이**\n\n{lab.reasoning}")
    book = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "cells": cells,
    }
    return json.dumps(book, ensure_ascii=False, indent=1).encode("utf-8")


def all_practice() -> bytes:
    """Bundle the same independent exercises as a single, runnable workbook."""
    books = [json.loads(notebook(n)) for n in sorted(_PRACTICE)]
    cells = [
        {
            "cell_type": "markdown",
            "id": "start",
            "metadata": {},
            "source": [
                "# 신호 처리 실험 · 2~14강\n\n",
                "각 강의에서 한 가지 실험을 골랐습니다. Python 3과 NumPy로 실행할 수 있습니다. "
                "결과를 예상하고 그 강의의 코드 셀 세 개를 순서대로 실행하세요. "
                "첫 코드 셀에서 설정을 바꿀 때는 같은 강의의 세 셀을 모두 다시 실행하세요. "
                "다른 강의에서 같은 변수 이름을 쓸 수 있습니다.\n",
            ],
        }
    ]
    for book in books:
        for cell in book["cells"]:
            cell["metadata"]["name"] = cell["id"]
            cells.append(cell)
    return json.dumps({**books[0], "cells": cells}, ensure_ascii=False, indent=1).encode("utf-8")


if __name__ == "__main__":
    from pathlib import Path

    dest = Path(__file__).resolve().parents[1] / "output" / "signal-processing-practice.ipynb"
    dest.parent.mkdir(exist_ok=True)
    dest.write_bytes(all_practice())

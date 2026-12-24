"""Shared question data for the first lecture's labs, print notes and video pauses."""

from typing import NamedTuple

from sp import signals


class Check(NamedTuple):
    question: str
    given: str
    choices: tuple[str, ...]
    correct: int
    hint: str

    labels: str = "ABCD"

    def bank(self):
        return "      ".join(f"{letter}   {choice}" for letter, choice in zip(self.labels, self.choices))


def _readings():
    days, temperature = signals.river_temperature()
    return tuple(f"{days[n] * 24:g} h → {temperature[n]:.2f} °C" for n in (124, 116, 120))


PAGES = ((1,), (2, 3), (4,), (5,), (6, 7), (8,), (9,), (10, 11), (12,), ())
CHECKS = {
    1: Check(
        "첫 R Peak에서 Noise w[162]는 몇 mV일까요?",
        "x = s + w,   x[162] = 0.935 mV,   s[162] = 0.999 mV",
        ("+0.064", "−0.064", "1.934"),
        1,
        "x에서 s를 빼세요. 측정한 값과 원래 값 중 어느 쪽이 큰지 보세요.",
    ),
    2: Check(
        "B의 x[120]에 해당하는 기록은 어느 것일까요?",
        "첫날 00:00에 n = 0입니다. 15분마다 한 번씩 기록합니다.",
        _readings(),
        2,
        "15분을 시간 단위로 바꾸고 120을 곱하세요. 경과 시간이 같은 기록을 찾으세요.",
        labels="①②③",
    ),
    3: Check(
        "0.5 s의 Index n과 전체 Sample 수 N은 얼마일까요?",
        "40 Hz로 0 s부터 2 s까지 양 끝을 포함해 읽습니다. 첫 Index는 0입니다.",
        ("n = 20, N = 81", "n = 20, N = 80", "n = 19, N = 80"),
        0,
        "시간에 Sampling Rate를 곱하면 Index입니다. 점의 개수에는 첫 점도 포함하세요.",
    ),
    4: Check(
        "가려진 마지막 Input x[4]는 얼마일까요?",
        "Causal Moving Average에서 M = 3, x[2] = 2, x[3] = 5, y[4] = 11/3입니다.",
        ("3", "4", "6", "9"),
        1,
        "세 수의 합은 평균의 세 배입니다. 알고 있는 두 Input을 합에서 빼세요.",
    ),
    5: Check(
        "M = 7, 41 순으로 Peak Retention은 각각 몇 %일까요?",
        "일곱 R Peak에서 Clean Signal의 합 T는 M = 7, 41 순으로 40.748, 36.996 mV입니다. 먼저 H = T ÷ (7 × M)을 소수 셋째 자리까지 구한 뒤 H ÷ 0.995 × 100을 정수로 반올림하세요.",
        ("84%, 13%", "83%, 13%", "13%, 84%"),
        0,
        "M = 7에서는 49개, M = 41에서는 287개를 평균 냅니다. 원래 높이는 6.963 ÷ 7 ≈ 0.995 mV입니다.",
    ),
    6: Check(
        "Regularization 후 Output과 남은 Noise는 각각 얼마일까요?",
        "H = 0.01, λ = 0.001, G = 0.008, W = 0.002입니다. Gain = H / (H² + λ)입니다.",
        ("0.0182, 0.0727", "0.8000, 0.2000", "0.0727, 0.0182"),
        2,
        "같은 Gain을 G와 W에 각각 곱하세요. G는 W의 네 배입니다.",
    ),
    7: Check(
        "이전 Estimate 대신 측정값을 빼면 어떤 값이 남을까요?",
        "y[4] = 0, y[2] = 0.6일 때 y[4] − 0.6 × y[2]를 구하세요.",
        ("0", "−0.36", "+0.36"),
        1,
        "y[2]에는 Echo가 들어 있습니다. 복원한 값과 구별해서 계산하세요.",
    ),
    8: Check(
        "45 km에서 돌아온 Echo의 이론상 Lag는 몇 칸일까요?",
        "c = 3 × 10⁸ m/s, Sampling Rate = 2 MHz입니다. Noise는 없습니다.",
        ("300", "1,200", "600"),
        2,
        "왕복 거리를 c로 나눈 뒤 1초에 읽는 Sample 수를 곱하세요.",
    ),
    9: Check(
        "Data RMSE와 True RMSE를 각각 최소로 하는 p는 무엇일까요?",
        "Data, True 순으로 p = 5는 0.126, 0.097이고 p = 15는 0.114, 0.103입니다.",
        ("5, 15", "15, 5", "15, 15"),
        1,
        "Data는 측정한 점, True는 Clean Signal과의 차이입니다. 각 기준에서 작은 수를 찾으세요.",
    ),
    10: Check(
        "가장 큰 Inner Product를 주는 Lag는 어느 것일까요?",
        "p = [1, 2, −1], r = [0, 1, 2, −1, 0]입니다. Lag 0부터 한 칸씩 옮겨 매번 세 값을 읽습니다.",
        ("Lag 1", "Lag 0", "Lag 2"),
        0,
        "각 구간에서 같은 위치의 두 수를 곱하고 세 결과를 더하세요.",
    ),
    11: Check(
        "Mean의 SD를 지금의 절반으로 줄이려면 몇 번 재야 할까요?",
        "독립인 Noise의 SD는 10 m/s입니다. 지금 N = 16이고 Mean의 SD는 2.5 m/s입니다.",
        ("N = 8", "N = 32", "N = 64"),
        2,
        "Mean의 SD는 10 / √N입니다. 분모가 두 배가 되는 N을 찾으세요.",
    ),
    12: Check(
        "M이 9배가 되면 Noise SD는 원래의 몇 배가 될까요?",
        "서로 독립이고 SD가 같은 Noise에 Moving Average를 적용합니다.",
        ("1/9", "1/3", "3"),
        1,
        "Variance와 SD를 구별하세요. 5쪽에서 SD 식에 M과 9M을 각각 대입하세요.",
    ),
}

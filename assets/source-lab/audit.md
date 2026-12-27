# Source Lab · 01–14

영문 자동 자막의 발화 시작 시각을 기준으로 구간을 나눴습니다. 이전 범위는 배포본 9a05ec4 기준입니다. 각 행의 개념과 식을 같은 번호의 웹 실험, Python, PDF, 한국어 해설 화면에서 확인할 수 있습니다. 자막에 없는 판서나 실제 녹음의 표본은 복원하지 않았습니다.

## 대조 방법과 해석

웹 본문·실습과 기존 Python, 강의 노트·풀이, 한국어 영상 자막을 원 강의의 설명 순서와 대조했습니다. 아래 표의 한 행은 여러 발화를 묶은 학습 단위입니다. 원본 첫 발화와 마지막 발화 사이는 cue-index.csv에서 개별 시작 시각과 실습 번호로 추적할 수 있습니다. 항목 수는 누락 건수가 아닙니다.

- 4강의 2.1~2.2 ms와 7.2 ms는 녹음에서 읽은 근삿값입니다. 314와 323은 ms 단위입니다.
- 7·10·11강에서 자동 자막이 1/2 등을 붙여 쓴 부분은 앞뒤의 출력 수열 또는 다른 강의의 같은 식과 대조했습니다. 10강의 0.05는 0.95와 합쳐 1이 되고 12강의 저역 DC 배율 1과 맞습니다.
- 13강의 두 근을 더하면 3/8, 곱하면 −7/16입니다. 분모의 부호를 전개해 확인했습니다.
- 14강 약 5분의 자동 자막에는 Canonical Component Analysis라는 표현이 있습니다. 정확한 이름을 확정하기 어려워 PCA·ICA와 함께 언급된 통계 기반 기저의 사례로만 기록합니다.
- 14강은 분석식에서 N으로 나눕니다. NumPy의 기본 fft 결과와 비교할 때 같은 정규화가 필요합니다.

## [01 · Introduction to Signal Processing](https://www.youtube.com/watch?v=YmSvQe2FDKs&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · 시간·공간 함수와 ECG, 영상 복원, Radar
보강 범위 · Accelerator, EEG와 전용 회로, 속도와 오차의 수치 비교
발화 298개 · 첫 시작 1.04 s · 마지막 시작 776.839 s · 영상 12:59

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–02:53](https://www.youtube.com/watch?v=YmSvQe2FDKs&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 65 | Signal Dimensions | River Temperature는 햇빛과 기온에 따라 변한다. Air Pressure, TV·Radio 전파, ECG, 월별 Sunspot 수, Accelerator 위치도 시간의 함수다. 사진은 두 위치에서 빛과 색을 읽고 Movie는 Frame까지 지정한다. x(t) → I(u,v) → I(u,v,t)  ·  count = rows × cols × frames |
| [02:53–04:36](https://www.youtube.com/watch?v=YmSvQe2FDKs&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=173s) | 41 | Implementation | Analog Circuit, 전용 ASIC, 프로그램을 바꿀 수 있는 DSP와 Computer를 비교하자. 휴대전화, GPS, 항공기 추적, EEG·ECG, 군용 Radar, 천문 영상 모두 반복 계산을 한다. 채널마다 초당 250개씩 기록한다. rate = channels × samples per second |
| [04:36–06:15](https://www.youtube.com/watch?v=YmSvQe2FDKs&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=276s) | 38 | Noise and Distortion | ECG의 빠른 흔들림을 줄이려다 실제 Peak까지 깎을 수 있다. 사진의 Blur와 전화의 Echo는 이웃 값의 혼합이다. G=HF+W에서 H는 한 공간 주파수의 Gain, W는 더해진 Noise다. F=8, W=1로 고정한다. G = H × 8 + 1   ·   G − 1 = 8H |
| [06:15–07:52](https://www.youtube.com/watch?v=YmSvQe2FDKs&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=375s) | 36 | Delay and Doppler | Radar 왕복 시간 τ로 거리 R을 구한다. 속도는 별도 관측량이다. 파장 λ=0.06 m인 단일 송수신 Radar에서 접근을 양으로 두면 주파수 변화가 왕복으로 두 배다. R = cτ/2   ·   fD = 2v/λ   →   v = 0.06 fD/2 |
| [07:52–11:18](https://www.youtube.com/watch?v=YmSvQe2FDKs&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=472s) | 80 | Model Mismatch | 물리와 생리 지식으로 Signal과 Noise를 구분한다. 매끈한 부분 대신 빠른 차이만 남기면 오히려 Noise를 꺼낼 수 있다. 실제 값이 10인 구간에 9, m, 11이 보일 때 복잡한 보간이 관측을 그대로 따라가면 오차는 m−10이다. estimate = (9 + m + 11)/3   ·   error = estimate − 10 |
| [11:18–12:59](https://www.youtube.com/watch?v=YmSvQe2FDKs&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=678s) | 38 | Inner Product and Uncertainty | Calculus는 연속 변화, Linear Algebra는 벡터 계산, Probability와 Statistics는 불확실성 판단에 쓰인다. 빠른 Inner Product 회로로 Doppler 추정 세 개에 같은 무게를 준다. 평균이 같아도 흩어진 정도를 확인해야 한다. w = [1,1,1]/3   ·   w·x = (90 + m + 110)/3 |

## [02 · Brief History of Signal Processing](https://www.youtube.com/watch?v=6Fw8K9LKRN4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · 수치 근사와 FFT 계산 규모
보강 범위 · 전쟁기 Radar부터 1975년 교재와 DSP Chip, 센서망까지 연표
발화 120개 · 첫 시작 1.439 s · 마지막 시작 371.96 s · 영상 6:13

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–00:52](https://www.youtube.com/watch?v=6Fw8K9LKRN4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 20 | Numerical Methods | Newton, Euler, Gauss, Fourier의 시대부터 복잡한 방정식을 수치로 푸는 도구가 발달했다. 예를 들어 높이가 2인 직사각형 u개의 폭이 각 0.5라면 작은 넓이를 더해 적분을 계산할 수 있다. area = Σ height × width = u × 2 × 0.5 |
| [00:52–01:30](https://www.youtube.com/watch?v=6Fw8K9LKRN4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=52s) | 10 | Radar and Spread Spectrum | 1930~40년대 항공기 탐지와 통신 수요가 Analog Processing을 키웠다. Radar는 반사 시간, Spread Spectrum은 넓은 대역에 걸친 전송을 이용한다. 전파가 1 μs에 약 300 m를 가는 조건이다. R = 300 × delay in μs / 2 |
| [01:30–02:12](https://www.youtube.com/watch?v=6Fw8K9LKRN4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=90s) | 14 | Early Digital Computing | 초기 Digital Computer가 비싸던 1960년대에는 통신, 석유 탐사, 달 탐사처럼 큰 조직이 계산을 맡았다. 관측 지점 하나당 1,000개씩 16 bit로 기록하는 가상 실험이다. bytes = stations × 1000 × 16 / 8 |
| [02:12–04:00](https://www.youtube.com/watch?v=6Fw8K9LKRN4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=132s) | 33 | FFT and Filter Design | 1965년 Cooley와 Tukey의 FFT는 Gauss의 앞선 발상과 이어진다. 1970년대 FFT 변형과 Digital Filter 설계, 1975년 Oppenheim·Schafer 교재로 이어졌다. 아래는 연산 규모의 비다. 2⁴=16이므로 log₂16=4다. N² / (N log₂ N) = N / log₂ N |
| [04:00–05:30](https://www.youtube.com/watch?v=6Fw8K9LKRN4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=240s) | 29 | DSP Chipsets | 1980년대 CD, Medical Imaging, Remote Sensing과 전용 DSP Chip이 보급되고 대학의 연구·교육도 확대됐다. 1990년대 가전으로 확산됐다. CD 예제에서 채널마다 초당 44,100개에 계수 여섯 개를 곱한다. products/s = 44100 × 6 × channels |
| [05:30–06:13](https://www.youtube.com/watch?v=6Fw8K9LKRN4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=330s) | 14 | Sensor Networks | 2000년대 이후 Smartphone, 자동차, Web, Sensor Network로 범위가 넓어졌다. 센서마다 1초에 10회, 한 번에 4 bytes를 전송한다고 하자. 통신 부가 정보는 제외한다. payload = devices × 10 × 4 |

## [03 · Signal Processing Framework](https://www.youtube.com/watch?v=vGMIFqbXLjI&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · 세 가지 문제와 ADC
보강 범위 · Pilot을 쓰는 기지국, Hubble의 두 단계 복원, MP3 재생 경로
발화 272개 · 첫 시작 0.32 s · 마지막 시작 794.24 s · 영상 13:17

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–01:05](https://www.youtube.com/watch?v=vGMIFqbXLjI&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 22 | Microphone and Filter | Microphone에 목소리와 배경 소음이 함께 들어온다. 목표 대역에서 배율이 0.5라면 그 대역의 소음 크기도 절반이다. 같은 대역의 목소리까지 줄어드는 점에 주의하자. y = Hx   ·   H = 0.5 |
| [01:05–03:30](https://www.youtube.com/watch?v=vGMIFqbXLjI&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=65s) | 51 | Three Unknowns | 입력 x, 장치 H, 출력 y 중 둘을 안다. x와 y에서 H를 찾으면 System Identification, x와 H에서 y를 구하면 Filtering, H와 y에서 x를 찾으면 Equalization이다. 한 개의 0이 아닌 배율만 가정한다. H=y/x  ·  y=Hx  ·  x=y/H   (H=3) |
| [03:30–05:50](https://www.youtube.com/watch?v=vGMIFqbXLjI&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=210s) | 47 | Pilot Sequence | 휴대전화가 기지국에 알려진 Pilot 4를 보내니 2가 왔다. 전파 경로의 배율을 먼저 추정하고 같은 경로에서 받은 데이터를 복원한다. RF Filter는 다른 통신 대역을 걸러 내는 별도 단계다. H = 2/4   →   x = y/(2/4) |
| [05:50–08:20](https://www.youtube.com/watch?v=vGMIFqbXLjI&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=350s) | 50 | Hubble and Image Restoration | 손떨림, 초점 오류, Hubble 거울 결함은 서로 다른 Blur를 만든다. 한 Pixel과 왼쪽 Pixel의 평균을 찍는 모형을 쓰자. 왼쪽 값 4를 알아야 현재 값도 역산할 수 있다. y[r,c] = (x[r,c]+4)/2   →   x[r,c] = 2y[r,c]−4 |
| [08:20–10:40](https://www.youtube.com/watch?v=vGMIFqbXLjI&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=500s) | 47 | Physical and Designed Systems | 물리 경로 H 뒤에 설계한 복원기 G를 붙인다. H=0.5, G=2면 원래 크기를 회복하지만 경로 뒤에서 더해진 Noise도 커진다. ADC는 x(t)를 x[n]으로, DAC는 처리된 y[n]을 연속 출력으로 바꾼다. z = G(Hx+w)   ·   x=8, H=0.5, G=2 |
| [10:40–13:17](https://www.youtube.com/watch?v=vGMIFqbXLjI&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=640s) | 55 | Array and Playback | 영상은 위치, Phased Array는 안테나 번호까지 붙인다. 음성은 Microphone → ADC → Encoding → MP3 → Decoding → DAC → Amplifier → Speaker 순이다. 아래는 복호화 후 채널당 초당 44,100개인 CD 수준의 표본 수다. count = 44100 × seconds × 2 |

## [04 · Notation and Basic Signal Properties](https://www.youtube.com/watch?v=2_Pl25nFhr4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · Sampling과 Period
보강 범위 · 점을 잇는 표시법, Saxophone 두 음과 six의 구간별 표본 수
발화 429개 · 첫 시작 1.24 s · 마지막 시작 1296.08 s · 영상 21:40

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–03:25](https://www.youtube.com/watch?v=2_Pl25nFhr4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 72 | Independent Variable | Microphone은 t, 달 사진은 (u,v), Movie는 (u,v,t)가 Independent Variable이다. 선택에 따라 바뀌는 x가 Dependent Variable이다. x(t)는 실수 시각도 되지만 수열 x[n]에서 x[1/2]는 정의하지 않는다. x[n] = 2n + 1   (integer n) |
| [03:25–06:46](https://www.youtube.com/watch?v=2_Pl25nFhr4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=205s) | 69 | Sampling and Display | 마이크는 시간, 디지털 카메라는 공간을 Sampling한다. MATLAB stem은 점을 따로, plot은 선으로 잇는다. 5만 점을 이어 그려도 새 측정값이 생기지 않는다. 여기서는 간격을 0.1초로 둔다. x[n] = xc(nT)   ·   t = n × 0.1 s |
| [06:46–09:38](https://www.youtube.com/watch?v=2_Pl25nFhr4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=406s) | 57 | Fundamental Period | [1,1,0,0]을 계속 반복하면 N=4,8,12가 모두 Period다. 평탄부와 상승·하강 구간이 2초마다 반복되는 연속 예는 T=2,4,6초가 된다. 가장 작은 양수가 Fundamental Period다. x[n+N]=x[n] for all n   ·   z(t+T)=z(t) |
| [09:38–12:35](https://www.youtube.com/watch?v=2_Pl25nFhr4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=578s) | 57 | Saxophone A | 44,100 samples/s로 약 2.5초를 기록하면 110,250점이다. 500~570 ms만 확대해 A의 간격을 약 2.1~2.2 ms로 읽었다. 원본의 근삿값을 쓰며 음정의 표준값과 구별한다. samples per cycle ≈ 44100 × Tms / 1000 |
| [12:35–15:25](https://www.youtube.com/watch?v=2_Pl25nFhr4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=755s) | 49 | Saxophone D-flat | D-flat의 같은 모양 두 지점은 약 531.0 ms와 538.2 ms다. 주기가 길면 초당 반복이 적어 낮게 들린다. 시작 전과 끝난 뒤까지 보면 반복이 끊긴다. T = 538.2 − 531 = 7.2 ms   ·   f = 1000/Tms |
| [15:25–21:40](https://www.youtube.com/watch?v=2_Pl25nFhr4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=925s) | 125 | Speech and Local Periodicity | six의 약 0.7초를 32 kHz로 읽으면 약 22,400점이다. s와 끝의 마찰음은 난류가 강하고 모음은 성도의 Resonance로 반복된다. 음의 Peak 두 개로 구한 주기는 해당 구간에만 적용한다. Δt = second peak − 314 ms   ·   N ≈ 32 Δt |

## [05 · Sinusoidal Signals](https://www.youtube.com/watch?v=fCAZ7jcO-vc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · 위상, 주파수, 이산 주기
보강 범위 · 반음비와 Taper, 8개 Harmonic, π/5와 11π/5 비교
발화 458개 · 첫 시작 0.03 s · 마지막 시작 1223.96 s · 영상 20:27

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–02:50](https://www.youtube.com/watch?v=fCAZ7jcO-vc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 64 | Amplitude and Phase | 빛·Microwave, 진자, 스프링, 자동차 현가 장치의 진동을 Sinusoid로 근사한다. A는 크기, φ는 시작 각도다. 합으로 복잡한 파형을 만들 수 있다. 0초에서는 시간 항이 사라진다. cos(60°)=1/2이다. x(t)=A cos(ωt+φ)   ·   x(0)=2 cos φ |
| [02:50–06:00](https://www.youtube.com/watch?v=fCAZ7jcO-vc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=170s) | 67 | Cycles and Radians | 연속 시간은 f=1/T Hz와 ω=2πf rad/s를 쓴다. 수열 A cos(Ωn+φ)는 ΩN=2πm인 양의 정수 N과 정수 m이 있어야 반복한다. N칸에 한 바퀴라면 m=1이다. cycles/sample = m/N   ·   Ω/π = 2m/N |
| [06:00–07:58](https://www.youtube.com/watch?v=fCAZ7jcO-vc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=360s) | 49 | Frequency Conversion | 연속식에 t=nTs를 대입하고 n 앞의 계수만 읽는다. Ts는 Sampling Interval이다. 초당 8회일 때 2 Hz는 한 칸에 1/4회전이다. cos(ωnTs+φ) → Ω=ωTs=2πf/fs   ·   fs=8 Hz |
| [07:58–11:00](https://www.youtube.com/watch?v=fCAZ7jcO-vc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=478s) | 65 | Octave and Taper | Octave는 진동수 두 배다. 열두 반음의 공비는 2의 1/12승이며 Major Scale은 그중 일부를 쓴다. 강의의 C 약 523.28 Hz와 A 880 Hz를 각각 20 ms로 확대한다. 끝을 완만히 줄이는 Taper는 경계 점프를 줄인다. f(k)=523.28 × 2^(k/12)   ·   cycles in 20 ms = 0.02 f |
| [11:00–15:22](https://www.youtube.com/watch?v=fCAZ7jcO-vc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=660s) | 100 | Harmonic Approximation | Saxophone의 Peak에 위상을 맞춘 뒤 기본 진동수의 2, 3배 성분을 더하고 6, 7, 8개일 때 어깨와 봉우리를 비교한다. 실습은 원음 대신 각 성분 크기가 1/k인 합성 파형을 0초에서 계산한다. x(t)=Σ cos(2πkft)/k   →   x(0)=Σ 1/k, k=1…K |
| [15:22–20:27](https://www.youtube.com/watch?v=fCAZ7jcO-vc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=922s) | 113 | Frequency Equivalence | 정수 n에서 cos(2πmn)=1, sin(2πmn)=0이다. 덧셈 공식으로 sin((Ω+2πm)n)=sin(Ωn)이 되고 cos도 같다. t=0.5에서 cos(π/10)≈0.95106, cos(11π/10)≈−0.95106이다. 한 구간 [0,2π)만 살펴도 된다. d(t) = cos(πt/5) − cos(11πt/5) |

## [06 · Exponential, Step, and Impulse Signals](https://www.youtube.com/watch?v=josvb9JUGzk&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · 감쇠, 스위치, Impulse
보강 범위 · 두 Envelope를 맞추는 이유와 연속 극한·면적 검산
발화 283개 · 첫 시작 0.24 s · 마지막 시작 806.16 s · 영상 13:29

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–03:10](https://www.youtube.com/watch?v=josvb9JUGzk&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 67 | Exponential Growth and Decay | 감쇠와 성장에는 Exponential, 스위치에는 Step, 짧은 충격에는 Impulse를 쓴다. exp(−bt)에서 b가 양수면 줄고 음수면 커진다. 1초마다 읽으면 α=exp(−b)다. x[n]=α^n   ·   x[3]=α × α × α |
| [03:10–05:25](https://www.youtube.com/watch?v=josvb9JUGzk&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=190s) | 48 | Damped Sinusoid | 감쇠하는 Envelope에 진동을 곱한다. 기타의 G를 튕긴 약 0.5초 이후와 2초 근처를 비교하면 짧은 구간은 비슷하나 전체 진폭은 작아진다. 아래의 한 주기는 네 칸이고 cos(π)=−1이다. x(t)=exp(−bt) cos(ωt)   ·   x[n]=0.5^n cos(πn/2) |
| [05:25–08:25](https://www.youtube.com/watch?v=josvb9JUGzk&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=325s) | 65 | Two Envelopes | 절댓값을 취해 흔들림을 평균내면 Envelope를 근사한다. 초반은 빠르고 후반은 느리게 줄어 한 가지 비율로 맞추기 어렵다. 두 감쇠의 합을 예로 든다. 주기와 외곽만 맞춰도 Harmonic이 없으면 세부 모양은 다르다. E[n] = 0.6(0.5)^n + 0.4(0.9)^n |
| [08:25–10:06](https://www.youtube.com/watch?v=josvb9JUGzk&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=505s) | 34 | Step and Impulse | 연속 Step의 0에서 값은 관례를 명시한다. 이산 Step s[n]은 0부터 1, 이전은 0이다. 현재와 한 칸 전의 차이를 구하면 켜진 순간만 1인 Impulse가 된다. δ[n] = s[n] − s[n−1]   ·   s[n]=1 for n≥0 |
| [10:06–12:28](https://www.youtube.com/watch?v=josvb9JUGzk&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=606s) | 51 | Unit Area Limit | 연속 Impulse의 화살표 옆 수는 면적이다. −Δ부터 Δ까지 폭 2Δ인 직사각형을 좁히면서 높이를 키운다. 면적은 항상 1이다. 극한은 적분 안에서 해석한다. width × height = 2Δ × 1/(2Δ) = 1 |
| [12:28–13:29](https://www.youtube.com/watch?v=josvb9JUGzk&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=748s) | 18 | Sifting Property | t=a 이외의 기여가 없고 면적이 1이므로 함수의 그 위치 값만 남는다. 면적을 10으로 바꾸면 적분 결과도 열 배다. f(t)=t²+1로 검산한다. ∫ f(t)δ(t−a) dt = f(a) = a² + 1 |

## [07 · Review of Linear Time Invariant Systems](https://www.youtube.com/watch?v=PD6jLrOGZbY&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · 선형성·지연·안정성
보강 범위 · 건물 반사 경로, 잔여 Echo의 부호, 초기 정지 재귀식
발화 360개 · 첫 시작 0.12 s · 마지막 시작 1145.679 s · 영상 19:08

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–02:46](https://www.youtube.com/watch?v=PD6jLrOGZbY&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 53 | System Map | System H는 입력을 출력으로 보낸다. 연속 신호는 괄호, 이산 신호는 대괄호와 Stem을 쓴다. 연속에서 이산으로 바꾸거나 그 반대도 가능하다. 여기서는 0.5초마다 x(t)=2t를 읽는다. y[n] = x(nT) = 2 × n × 0.5 |
| [02:46–04:45](https://www.youtube.com/watch?v=PD6jLrOGZbY&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=166s) | 34 | Reflected Path | 기지국에서 온 직접파에 건물 반사파가 τ만큼 늦게, b배로 도착한다. 지금 직접파가 2이고 τ 전에는 4였다. 이 상자는 물리 현상의 모형이다. y(t)=x(t)+b x(t−τ) = 2 + 4b |
| [04:45–08:18](https://www.youtube.com/watch?v=PD6jLrOGZbY&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=285s) | 66 | Echo Cancellation | 받은 값에서 b배 늦춘 복사본을 빼면 첫 Echo가 지워지고 −b²만 남는다. 다음에는 b²배를 더한다. K항까지 사용하면 잔여 계수는 −(−b)^K다. 절댓값이 1 미만이어야 줄어든다. zK(t)=Σ(−b)^k y(t−kτ), k=0…K−1   ·   b=0.5 |
| [08:18–11:05](https://www.youtube.com/watch?v=PD6jLrOGZbY&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=498s) | 55 | Superposition and Delay | Linearity는 H[ax₁+bx₂]=ay₁+by₂, Time Invariance는 입력을 늦춘 만큼만 출력이 늦어지는 성질이다. 증폭기의 Saturation과 장기간의 노화는 가정의 한계다. 출력 상한을 1로 둔다. H(x)=min(2x,1)   ·   error=H(2x)−2H(x) |
| [11:05–15:12](https://www.youtube.com/watch?v=PD6jLrOGZbY&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=665s) | 80 | Impulse Response and Stability | h=H[δ]를 알면 y[n]=Σx[k]h[n−k]=Σh[k]x[n−k]이다. 연속형은 적분이다. Causality는 음의 시점에서 h=0, BIBO Stability는 Σ abs(h[k])가 유한한 조건이다. h[k]=r^k, k≥0을 쓰자. 1 + r + r² + … = 1/(1−r),   0 ≤ r < 1 |
| [15:12–19:08](https://www.youtube.com/watch?v=PD6jLrOGZbY&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=912s) | 72 | Difference Equation | 현가 장치 모형이나 필터 구현에 상수 계수 식 Σaₖy[n−k]=Σbₖx[n−k]을 쓴다. 처음에는 정지, y[−1]=0이다. δ 입력에서 첫 값은 1, 그 뒤에는 절반씩 감소한다. y[n]=0.5 y[n−1]+δ[n]   →   h[n]=0.5^n, n≥0 |

## [08 · Properties of Fourier Transforms](https://www.youtube.com/watch?v=84NMeosnj5c&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · Shift와 Window, Impulse Train
보강 범위 · 주기 적분의 계수, Fourier Series에서 선 면적 유도
발화 276개 · 첫 시작 0.28 s · 마지막 시작 835.959 s · 영상 13:57

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–03:13](https://www.youtube.com/watch?v=84NMeosnj5c&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 65 | Convolution Theorem | LTI 출력 y=x∗h를 변환하면 연속 FT와 이산 DTFT 모두 같은 주파수끼리 곱한다. H는 h의 변환이다. 커피 필터가 입자를 가르듯 Low Pass는 높은 주파수의 성분을 약하게 한다. y=x∗h   ↔   Y(ω)=X(ω)H(ω)   ·   X=4 |
| [03:13–04:37](https://www.youtube.com/watch?v=84NMeosnj5c&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=193s) | 29 | Windowing | 시간에서 z=xw로 관찰 구간을 자르면 연속 주파수에서는 Z=(X∗W)/(2π)다. 사각 Window의 sinc 모양이 경계를 번지게 하고 Ripple을 만든다. 길이 L의 이산 창에서 상수 2를 더한 DC를 확인한다. z[n]=x[n]w[n]   ·   Z(0)=Σ z[n]=2L |
| [04:37–06:35](https://www.youtube.com/watch?v=84NMeosnj5c&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=277s) | 37 | Periodic Convolution | DTFT는 2π마다 반복하므로 적분은 한 주기만 한다. 이산 격자 세 칸에서는 간격 2π/3과 앞의 1/(2π)가 합쳐져 1/3이 된다. X=[1,2,3], W=[1,1,0]에서 인덱스를 원형으로 감는다. Z(Ω)=∫[−π,π] X(ν)W(Ω−ν)dν/(2π)   ·   Z[k]=(X[k]+X[k−1])/3 |
| [06:35–09:12](https://www.youtube.com/watch?v=84NMeosnj5c&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=395s) | 50 | Linear Phase | 재생을 늦춰도 같은 소리인 이유는 Delay가 크기를 그대로 두기 때문이다. 연속형은 exp(−jωt₀), 이산형은 exp(−jΩd)를 곱한다. 감지 않은 위상의 기울기는 −d다. arg Y = arg X − Ωd   ·   Ω=π/4, arg X=0 |
| [09:12–10:46](https://www.youtube.com/watch?v=84NMeosnj5c&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=552s) | 32 | Periodic Signal Spectrum | 주기 T인 신호는 Fourier Series 계수 cₖ=∫[0,T]x(t)exp(−jkω₀t)dt/T로 쓴다. FT로 보면 선마다 면적 2πcₖ의 Impulse다. 비주기 성분과 함께 나타낼 때도 쓴다. X(ω)=2π Σ cₖ δ(ω−kω₀)   ·   ω₀=2π/T |
| [10:46–13:57](https://www.youtube.com/watch?v=84NMeosnj5c&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=646s) | 63 | Impulse Train | s(t)=Σδ(t−lT). −T/2부터 T/2까지 적분하면 가운데 하나만 들어간다. 지수 함수의 0초 값은 1이라 모든 cₖ=1/T다. 주파수에서 선 간격과 각 면적이 모두 2π/T다. S(ω)=(2π/T) Σ δ(ω−2πk/T) |

## [09 · Introduction to Linear Time Invariant System Descriptions](https://www.youtube.com/watch?v=m0EQT_ivOek&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · Multipath와 시스템 표현
보강 범위 · 4항 소거, 녹음과 실시간의 차이, 네 관점의 연결
발화 270개 · 첫 시작 0.719 s · 마지막 시작 722.48 s · 영상 12:08

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–02:15](https://www.youtube.com/watch?v=m0EQT_ivOek&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 52 | Two Roles of Systems | 회로, Thermostat, 자동 매매, Digital Filter 모두 입력에 출력을 대응시킨다. Sampling과 재생은 신호의 표현도 바꾼다. 물리 경로와 설계한 처리를 구분한다. 직접파 5와 건물 반사 전 값 2를 쓴다. y(t)=x(t)+αx(t−τ)=5+2α |
| [02:15–04:00](https://www.youtube.com/watch?v=m0EQT_ivOek&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=135s) | 36 | Fourth Echo | y를 한 번씩 더 늦추며 1, −α, α², −α³을 곱해 더한다. 중간 항이 이웃 항과 상쇄된다. 네 번째 지연에만 −α⁴이 남는다. 원래 값이 1인 단일 Pulse로 비교한다. z(t)=x(t)−α⁴x(t−4τ)   ·   error magnitude=α⁴ |
| [04:00–06:10](https://www.youtube.com/watch?v=m0EQT_ivOek&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=240s) | 47 | Linearity and Time Invariance | H[ax₁+bx₂]=ay₁+by₂와 H[x[n−d]]=y[n−d]는 독립된 조건이다. 포화와 노화로 실제 유효 범위가 제한된다. 예로 시간에 따라 변하는 H[x][n]=n x[n]에 상수 입력 1을 준다. H[x delayed][n] − y[n−d] = n−(n−d), n=5 |
| [06:10–07:45](https://www.youtube.com/watch?v=m0EQT_ivOek&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=370s) | 37 | Causal and Offline | 현재와 과거의 평균은 실시간 계산이 가능하다. 현재와 미래의 평균은 Noncausal이지만 이미 저장한 녹음에는 쓸 수 있다. 과거 2, 현재 4, 다음 값 u를 비교한다. past mean=(2+4)/2   ·   future mean=(4+u)/2 |
| [07:45–10:40](https://www.youtube.com/watch?v=m0EQT_ivOek&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=465s) | 65 | Four Descriptions | Difference Equation은 구현, Impulse Response는 충격의 흔적, Frequency Response는 진동의 크기와 각도, System Function은 Pole과 Zero를 보는 데 유용하다. 같은 두 점 평균의 계수는 각각 절반이다. y[n]=(x[n]+x[n−1])/2   ·   h=[0.5,0.5]   ·   H(z)=(1+1/z)/2 |
| [10:40–12:08](https://www.youtube.com/watch?v=m0EQT_ivOek&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=640s) | 33 | Eigenfunction | 복소 지수 z^n을 넣으면 수렴하는 범위에서 H(z) z^n이 된다. z=exp(jΩ)에서는 같은 주파수가 유지되고 크기와 위상만 바뀐다. 두 점 평균에서 Ω=π면 출력이 0이라 위상은 정의되지 않는다. exp(−jπ/2)=−j, √2≈1.41421이다. H(exp(jΩ))=(1+exp(−jΩ))/2   ·   Ω=qπ |

## [10 · Difference Equation Descriptions for Systems](https://www.youtube.com/watch?v=MtHpbGUIGaA&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · 재귀식과 초기 상태
보강 범위 · 13/16까지 전개, 4개 필터와 3개 입력 교차 비교
발화 261개 · 첫 시작 0.3 s · 마지막 시작 711.698 s · 영상 11:55

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–02:10](https://www.youtube.com/watch?v=MtHpbGUIGaA&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 46 | Coefficient Count | Σaₖy[n−k]=Σbₖx[n−k]에서 모든 항을 a₀로 나눠 a₀=1로 둔다. 과거 출력 N개와 현재를 포함한 입력 M+1개에 계수가 붙는다. 계산할 때 과거 출력 항의 부호를 바꿔 이항한다. y[n]=Σbₖx[n−k]−Σ(k≥1)aₖy[n−k]   ·   M=2 |
| [02:10–04:25](https://www.youtube.com/watch?v=MtHpbGUIGaA&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=130s) | 45 | Initial Rest | y[n]−y[n−1]/2=(x[n]+x[n−1])/4. x[−1]=0이고 0부터 입력은 1이다. MATLAB filter에서는 b=[1/4,1/4], a=[1,−1/2]다. y[−1]은 저장되어 있던 상태다. y[0]=y[−1]/2+1/4+0/4 |
| [04:25–05:04](https://www.youtube.com/watch?v=MtHpbGUIGaA&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=265s) | 12 | Step Response by Hand | 첫 출력 1/4을 다시 넣으면 y[1]=1/8+1/4+1/4=5/8이다. 그다음은 y[2]=5/16+4/16+4/16이다. 마지막 분자를 더해 보자. 두 입력 모두 1인 시점부터 적용한다. y[n]=y[n−1]/2+1/4+1/4, n≥1 |
| [05:04–06:40](https://www.youtube.com/watch?v=MtHpbGUIGaA&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=304s) | 36 | Six-Point FIR | 최근 여섯 값에 모두 +1/6을 곱하면 Average, +와 −를 번갈아 쓰면 Difference다. 상수는 평균에서 남고 교대 입력은 차분에서 남는다. 입력이 20번부터 1이면 25번에 창이 찬다. y±[n]=Σ(±1)^k x[n−k]/6, k=0…5   ·   x[n]=1 for n≥20 |
| [06:40–07:45](https://www.youtube.com/watch?v=MtHpbGUIGaA&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=400s) | 23 | Recursive Filters | 같은 입력이라도 과거 출력에 곱하는 부호로 Low Pass와 High Pass가 바뀐다. 상수 1에 대한 정상 상태에서는 현재와 직전 출력이 같다. 아래 가운데 값은 비교용으로 되먹임을 끈 경우다. y[n]=r y[n−1]+0.05 x[n]   →   y=0.05/(1−r) |
| [07:45–11:55](https://www.youtube.com/watch?v=MtHpbGUIGaA&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=465s) | 99 | Four Filters, Three Inputs | Step at 20과 cos(πn/8), cos(7πn/8)을 네 장치에 넣는다. 축 눈금이 다르면 봉우리만 비교하지 말고 Gain을 읽는다. 여기서는 여섯 점 평균의 정상 상태를 구한다. q=1이면 sin(3π/8)≈0.92388, sin(π/16)≈0.19509를 쓴다. Gain = abs(Σ exp(−jπqk/8)/6) = sin(3π/8)/(6 sin(π/16)) for q=1 |

## [11 · Impulse Response Descriptions for Systems](https://www.youtube.com/watch?v=TsLvC_pQBa4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · Impulse와 FIR·IIR
보강 범위 · 네 가지 h, Cascade 순서와 연속 충격의 근사
발화 326개 · 첫 시작 0.32 s · 마지막 시작 905.92 s · 영상 15:09

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–02:30](https://www.youtube.com/watch?v=TsLvC_pQBa4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 51 | Shifted Impulses | x[n]=Σx[k]δ[n−k]로 각 표본을 분리한다. Time Invariance로 δ를 옮긴 만큼 h도 옮기고 Linearity로 가중합을 만든다. 입력 [2,3], h=[1,0.5]에서 두 번째 입력만 바꾼다. y[n]=Σ x[k]h[n−k]   →   y[1]=2h[1]+x[1]h[0] |
| [02:30–04:33](https://www.youtube.com/watch?v=TsLvC_pQBa4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=150s) | 43 | Causality Test | y[n]=Σh[k]x[n−k]에서 k=−1이면 x[n+1], k=−2이면 x[n+2]다. 모든 음수 k에서 h[k]=0이어야 미래 입력이 사라진다. 다음 값만 4만큼 바꾸고 현재 출력의 차이를 본다. Δy[n]=h[−1] Δx[n+1] |
| [04:33–06:30](https://www.youtube.com/watch?v=TsLvC_pQBa4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=273s) | 42 | FIR and IIR | 인과적인 길이 N인 FIR은 k=0부터 N−1까지 더한다. 두 점 평균은 h=[1/2,1/2]다. 반면 h[n]=(1/2)^n은 작아져도 끝나지 않는 IIR이다. 유한 개 항을 더해 차이를 관찰한다. sum of K taps = 1 + 1/2 + … + (1/2)^(K−1) |
| [06:30–09:35](https://www.youtube.com/watch?v=TsLvC_pQBa4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=390s) | 68 | Impulse Recursion | x[n]=δ[n]을 차분식에 넣는다. 되먹임이 없으면 b₀부터 bM까지 최대 M+1개의 위치에만 남는다. y[n]=0.5y[n−1]+x[n]은 정지 상태에서 h[0]=1, h[1]=1/2이다. 되먹임이 있어도 약분 여부를 확인한다. h[n]=0.5h[n−1]+δ[n]   →   h[n]=0.5^n for n≥0 |
| [09:35–11:09](https://www.youtube.com/watch?v=TsLvC_pQBa4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=575s) | 31 | Four Impulse Responses | 여섯 점 평균은 0~5번에 1/6, 차분은 같은 구간에 (−1)^n/6이다. 두 Recursive Filter는 첫 값 0.05에 매번 ±0.95를 곱한다. 음수 쪽은 부호가 교대한다. h±[n]=0.05 (±0.95)^n, n≥0 |
| [11:09–15:09](https://www.youtube.com/watch?v=TsLvC_pQBa4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=669s) | 91 | Cascade and Integral | LTI 두 장치의 Cascade는 h₁∗h₂=h₂∗h₁이다. [1,2]와 [1,−1]을 겹쳐 보자. 연속형은 y(t)=∫h(τ)x(t−τ)dτ로 합이 적분이 된다. 면적 1의 짧고 큰 Pulse로 이상적 충격을 근사한다. h = [1,2] ∗ [1,−1]   ·   h[1]=1×(−1)+2×1 |

## [12 · Frequency Response Descriptions for LTI Systems](https://www.youtube.com/watch?v=E3QfYXscsCc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · 진폭과 위상, 저역·고역
보강 범위 · 반각 전개, 대역 필터, 계수비와 ±0.95의 응답
발화 325개 · 첫 시작 0.16 s · 마지막 시작 913.959 s · 영상 15:17

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–02:58](https://www.youtube.com/watch?v=E3QfYXscsCc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 63 | Magnitude and Phase | 복소 진동 x[n]=exp(jΩn)에 상수 H를 곱하면 주파수는 그대로다. 크기는 곱하고 위상은 더한다. 주파수가 둘이면 각각 H₁과 H₂를 곱한 뒤 더한다. 첫 성분의 배율은 2, 위상 변화는 30°다. H=A exp(jφ)   ·   y[n]=A exp(j(Ωn+φ)) |
| [02:58–04:12](https://www.youtube.com/watch?v=E3QfYXscsCc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=178s) | 26 | From Convolution to DTFT | x[n−k]=exp(jΩn)exp(−jΩk)에서 k에 무관한 부분을 밖으로 꺼낸다. 남은 합이 h의 DTFT다. h=[1,0.5]에 대해 반 바퀴씩 돌 때 둘째 항의 부호가 바뀐다. y[n]=exp(jΩn) Σ h[k]exp(−jΩk)   ·   Ω=qπ |
| [04:12–07:35](https://www.youtube.com/watch?v=E3QfYXscsCc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=252s) | 71 | Half-Angle Identities | 두 점 평균과 차분의 h는 [1/2, ±1/2]. Euler 식으로 중간 각도를 묶으면 H+=exp(−jΩ/2)cos(Ω/2), H−=j exp(−jΩ/2)sin(Ω/2)다. 크기는 각각 cos와 sin의 절댓값이다. sin(π/4)=√2/2, √2≈1.41421이다. H±=(1±exp(−jΩ))/2   ·   Ω=qπ |
| [07:35–09:30](https://www.youtube.com/watch?v=E3QfYXscsCc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=455s) | 44 | Ideal Filters | Y=XH. 커피 필터가 입자를 거르듯 Low Pass와 High Pass는 경계의 한쪽을, Band Pass는 안쪽을, Band Stop은 바깥쪽을 남긴다. 아래에서는 0.25π부터 0.75π까지 통과시키고 입력 크기를 3으로 둔다. Y=3H   ·   H=1 if 0.25≤q≤0.75 else 0   ·   Ω=qπ |
| [09:30–12:46](https://www.youtube.com/watch?v=E3QfYXscsCc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=570s) | 70 | Coefficient Ratio | 차분식 양변에 복소 지수를 넣고 공통 exp(jΩn)을 약분한다. exp(−jπ)=−1이다. a₀=1일 때 H=Σbₖexp(−jΩk)/Σaₖexp(−jΩk)다. 여섯 점 평균과 교대 차분의 위상은 영점 사이에서 선형이고 부호가 바뀌면 π만큼 뛴다. H=0.05/(1−0.95 exp(−jΩ))   ·   Ω=qπ |
| [12:46–15:17](https://www.youtube.com/watch?v=E3QfYXscsCc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=766s) | 51 | Recursive Pair and Continuous Time | 되먹임 부호를 바꾸면 최대 응답이 0에서 π로 옮겨간다. exp(−jπ)=−1이다. 연속 회로에서도 exp(jωt)를 넣으면 H(ω)exp(jωt)가 나오고 시간 Convolution이 주파수 곱으로 바뀐다. ω는 rad/s, Ω는 rad/sample이다. H=0.05/(1+0.95 exp(−jΩ))   ·   Ω=qπ |

## [13 · Introduction to Poles, Zeros, and the System Function](https://www.youtube.com/watch?v=DUYL6Gl8G9E&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · 수렴 영역과 거리
보강 범위 · 원점 Pole, 원본의 2차식에서 ±j와 7/8, −1/2 도출
발화 316개 · 첫 시작 0.18 s · 마지막 시작 807.539 s · 영상 13:32

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–01:55](https://www.youtube.com/watch?v=DUYL6Gl8G9E&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 48 | Complex Plane | 실수축과 허수축 위 점 z의 길이가 r, 각도가 Ω다. z^n은 회전에 포락선 r^n을 곱한 입력이다. 반지름 1이면 일정하고 1보다 작으면 점점 줄어든다. z=r exp(jΩ)   →   z^n=r^n exp(jΩn) |
| [01:55–03:55](https://www.youtube.com/watch?v=DUYL6Gl8G9E&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=115s) | 46 | Unit Circle and Convergence | Convolution에 z^(n−k)를 넣고 z^n을 꺼내면 H(z)=Σh[k]z^(−k)다. 합이 수렴하는 곳에서만 쓰며 단위원이 수렴 영역 안에 있으면 Frequency Response를 읽는다. 실수축에서 두 항을 계산한다. y[n]=z^n H(z)   ·   h=[1,0.5]   →   H(z)=1+0.5/z |
| [03:55–05:47](https://www.youtube.com/watch?v=DUYL6Gl8G9E&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=235s) | 44 | Poles, Zeros and Gain | H=Σbₖz^(−k)/Σaₖz^(−k). 공통 인수를 약분한 뒤 분모의 근은 Pole(×), 분자의 근은 Zero(○)다. b₀가 0이면 지연을 따로 꺼내 원점 Pole 여부도 확인한다. 1/z의 크기는 원점에 다가갈수록 솟는다. H(z)=1/z   ·   magnitude=1/r, r>0 |
| [05:47–07:30](https://www.youtube.com/watch?v=DUYL6Gl8G9E&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=347s) | 40 | Factored Form | a₀와 b₀가 0이 아닐 때 각 다항식은 선두 계수와 (1−c/z)의 곱으로 쓴다. 원점은 차수 차이도 확인한다. (1−7/(8z))(1+1/(2z))를 전개하면 일차항은 1/2−7/8, 이차항은 −7/16이다. D(z) = 1 − 3/(8z) − 7/(16z²) |
| [07:30–09:56](https://www.youtube.com/watch?v=DUYL6Gl8G9E&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=450s) | 54 | Second-Order Example | y[n]−3y[n−1]/8−7y[n−2]/16=x[n]+x[n−2]. 빠진 x[n−1]의 계수는 0이다. q=0.5이면 z=j이다. z²을 곱하면 분자는 (z−j)(z+j), 분모는 (z−7/8)(z+1/2). 실수 계수의 비실수 근은 켤레 쌍이다. H(z)=(z²+1)/((z−7/8)(z+1/2))   ·   z=exp(jπq) |
| [09:56–13:32](https://www.youtube.com/watch?v=DUYL6Gl8G9E&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=596s) | 84 | Transient and Distance | 인과적인 유리 시스템은 약분 뒤 모든 Pole의 반지름이 1 미만이면 안정하다. 단순 Pole의 과도항 Σαₖpₖ^n은 정상 상태에 더해진다. 단위원 위 배율은 상수 크기에 Zero까지의 거리 곱을 곱하고 Pole까지의 거리 곱으로 나눈다. transient magnitude = r^n   ·   n=3 |

## [14 · Signal Representation Using Bases](https://www.youtube.com/watch?v=a4Atmssz8-A&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)

기존 범위 · 기저와 직교 투영
보강 범위 · 간섭 제거와 세 종류의 기저, 켤레 전치와 DFT 정규화
발화 272개 · 첫 시작 0.12 s · 마지막 시작 779.36 s · 영상 13:02

| 구간 | 발화 | Topic | 연결한 식과 예제 |
|---|---:|---|---|
| [00:00–01:25](https://www.youtube.com/watch?v=a4Atmssz8-A&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=0s) | 28 | Basis Expansion | 신호를 미리 정한 파형의 가중합으로 쓴다. DFT는 exp(j2πkn/N)을 부품으로 사용한다. 간단한 예로 일정한 [1,1]과 교대하는 [1,−1]을 이용해 첫 값을 만들어 본다. x[n]=Σaₖsₖ[n]   ·   x=3[1,1]+u[1,−1] |
| [01:25–03:57](https://www.youtube.com/watch?v=a4Atmssz8-A&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=85s) | 57 | Compression and Interference | Compression은 큰 계수 몇 개로 저장하고 복원한다. Filtering은 Noise로 판단한 계수를, Interference Reduction은 간섭에 해당하는 계수를 제거한다. 작은 값이 항상 잡음인 것은 아니다. 위치 저장 비용을 제외한 비율이다. ratio = original count / retained count |
| [03:57–06:38](https://www.youtube.com/watch?v=a4Atmssz8-A&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=237s) | 61 | Choosing a Basis | Fixed Basis는 DFT·Wavelet처럼 미리 정한다. Data Adaptive는 PCA, ICA처럼 통계로 찾는다. Parametric은 Sinusoid의 주파수나 Impulse의 시작 위치를 추정한다. 모든 신호에 최선인 한 가지는 없다. s[n]=δ[n−d]   ·   s[2]=1 if d=2 else 0 |
| [06:38–08:42](https://www.youtube.com/watch?v=a4Atmssz8-A&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=398s) | 43 | Basis Matrix and Rank | N개 표본과 각 기저를 열로 세운다. 정사각 S의 열이 독립이면 역행렬이 있다. S=[[1,1],[1,−1]]에서 두 식 x₀=a₀+a₁, x₁=a₀−a₁을 더하면 두 번째 계수가 사라진다. x=Sa   ↔   a=S⁻¹x   ·   a₀=(x₀+x₁)/2, x₁=2 |
| [08:42–10:49](https://www.youtube.com/watch?v=a4Atmssz8-A&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=522s) | 39 | Orthogonal Projection | 서로 다른 열은 sₗᴴsₖ=0이다. H는 켤레 전치다. S의 역행렬 각 행은 sₖᴴ/(sₖᴴsₖ)이다. [1,−1]을 [4,2]에 내적해 두 번째 계수만 뽑는다. aₖ=(sₖᴴx)/(sₖᴴsₖ)   ·   s=[1,−1], x=[4,u] |
| [10:49–13:02](https://www.youtube.com/watch?v=a4Atmssz8-A&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr&t=649s) | 44 | DFT Normalization | DFT 열의 내적은 주파수가 다르면 회전합이 0, 같으면 1이 N개라 N이다. 강의는 분석식에 1/N을 둔다. NumPy는 기본적으로 역변환 쪽에서 나누므로 fft(x)/N으로 맞춘다. k=0의 네 가중치는 모두 1이다. aₖ=Σ x[n] exp(−j2πkn/N)/N   ·   x=[4,2,4,u] |

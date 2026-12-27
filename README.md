# Signal Processing 학습 사이트

Signal processing을 **개념, 수식, 예제, simulator, quiz**로 공부하는 Streamlit 앱입니다.
강의 순서는 Barry Van Veen 교수의 공개 강의 시리즈
[Introduction and Background](https://www.youtube.com/playlist?list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)를 따르고,
설명과 예제, simulator는 같은 주제를 직접 실험하며 공부할 수 있도록 새로 구성했습니다.

[Streamlit 강의 목록](https://sigprocessing.streamlit.app) · [2강부터 시작하기](https://sigprocessing.streamlit.app/lecture-02?part=overview) · [14강 핵심 정리](https://sigprocessing.streamlit.app/lecture-14?part=summary)

## 지금 들어 있는 것

| 페이지 | 내용 |
|---|---|
| Home | 사이트 소개, 바로 만져 보는 ECG simulator, 강의 목록 |
| 1강 Introduction to Signal Processing | 10개 section: 큰 그림, Signal, Signal processing, ① Noise 제거, ② Distortion 보정, ③ 정보 추출, Model, 수학, 정리, Quiz |
| 2~14강 | 강마다 개요, 실험 3개, 핵심 정리, 연습 문제 16개와 서술형 1개. 노트와 풀이 PDF, 파이썬 노트북, 자막이 있는 영상 13편을 제공합니다. |
| [푸리에 변환을 처음부터 발견하기](https://sigprocessing.streamlit.app/fourier-discovery) | 네 표본에서 출발해 푸리에 급수, 변환, DFT를 유도하는 72분 3초 강의. 21–30쪽에서 측정 횟수와 직사각형의 관계를 실험하고 계수의 합을 적분으로 바꿉니다. 장면별 자막과 본문 76장과 손계산 보충 30장, 필기노트와 풀이 100쪽, 브라우저 메모와 텍스트 내보내기. |
| 특별 시뮬레이터: 퓨리에 변환 (`/fourier`) | 신호를 원에 감는 simulator와 수학 유도 14개 section. [영상 해설](https://sigprocessing.streamlit.app/fourier-subtitle)은 `/fourier/subtitle`에서도 열립니다 |

1강의 simulator: signal gallery(온도, 소리, ECG, sunspot, image, movie), sampling, system 맛보기,
ECG noise 제거와 M의 trade-off, moving average 창 animation, σ²/M 확인, echo 넣고 지우기(소리 재생),
image blur 복원(역필터와 정규화), radar 거리와 속도 추정, model 차수와 오차, inner product 탐색기,
누적 합(가속도에서 거리까지), 평균의 불확실성. 확인 문제 14개와 quiz 16문제가 있습니다.

### 학습 화면

[1강 표본화 실험](https://sigprocessing.streamlit.app/lecture-01?lec01=Signal)에서 **4 Hz로 비교하기**를 누르면 원 신호와 1 Hz 비교 신호의 표본 9개가 겹칩니다. [2강 두 번째 실험](https://sigprocessing.streamlit.app/lecture-02?part=2)에서는 서로 다른 코사인 두 개를 4 Hz와 8 Hz로 관찰합니다.

2~14강은 각 강의 개요에서 실험으로 들어갑니다. 각 실험의 예측과 확인 문제를 합해 14개, 연습 문제는 16개입니다. 개요와 핵심 정리에서 현재 탭의 채점 현황을 확인할 수 있습니다. 필기 문제는 답을 고르고 **선택 확인**을 누르면 풀이가 열립니다.

기존 강의 주소는 첫 실험으로 연결됩니다. 주소 뒤에 `?part=overview`, `?part=1`, `?part=2`, `?part=3`, `?part=summary`, `?part=4`를 붙여 각각 개요, 세 실험, 정리, 연습 문제로 이동합니다. 영상 주소는 `?watch=1`부터 `?watch=13`까지입니다.

### 1강 인쇄 자료

[강의 노트](output/pdf/lecture-01-notes.pdf)는 기존 18쪽과 보충 설명 3쪽을 합쳐 총 21쪽입니다.
사진 복원은 06A와 06B를 읽은 뒤 06쪽에서, 메아리 제거는 07A를 읽은 뒤 07쪽에서 직접 계산해 보세요.
영상과 [정답 및 풀이](output/pdf/lecture-01-solutions.pdf)에서 안내하는 번호는 각 장 하단과 PDF 목차에 표시됩니다.
[노트 다시 만들기](tools/notes/README.md)에 인쇄 자료를 만드는 절차가 있습니다.

## 실행

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Python 3.12 또는 3.13에서 확인했습니다 (Streamlit 1.69는 Python 3.11 이상이 필요합니다).

## Streamlit Community Cloud에 배포

1. <https://share.streamlit.io>에 GitHub 계정으로 로그인하고 **Create app**을 누른 뒤 "Yup, I have an app"을 고릅니다.
2. Repository `wscrony/signalprocessing`, Branch `main`, Main file path `streamlit_app.py`를 넣습니다.
3. 기존 앱의 주소는 `sigprocessing.streamlit.app`입니다.
4. Advanced settings의 Python version은 기본값(3.12)을 그대로 두거나 3.13을 고릅니다.
5. **Deploy**를 누릅니다.

배포한 뒤에는 `main` branch에 push할 때마다 자동으로 다시 배포됩니다.

## 구조

```
streamlit_app.py        entry point: page 설정, navigation
.streamlit/config.toml  light / dark theme, font, chart 색
sp/                     모든 강의가 함께 쓰는 library
  course.py             강의 목록 (여기에 page를 연결하면 menu에 나타남)
  ui.py, style.css      강의 header, 핵심 box, simulator panel, section tab
  theme.py              Plotly chart 양식과 색 규칙
  diagram.py            block diagram (inline SVG)
  quiz.py               객관식, 숫자 입력 문제와 채점
  dsp.py                계산 함수 (moving average, blur 복원, radar, least squares ...)
  signals.py            signal 생성기와 data loader
lectures/
  home.py               Home
  lec01/                1강: page.py와 section별 module (s0 ~ s9), common.py
  fourier/              퓨리에 변환 simulator (simulator.html)와 영상 해설 페이지
assets/, data/          test image, logo, sunspot data
tools/make_assets.py    assets를 다시 만드는 script
tests/                  계산, quiz 정답, 모든 page 렌더링 검사
```

## 새 강의를 추가하는 방법

1. `lectures/lec01/`을 본떠 `lectures/lecNN/`을 만들고, section마다 `render()` 함수가 있는 module을 씁니다.
2. `lectures/lecNN/page.py`에서 `ui.lecture_header(...)`와 `ui.sections(key, [(label, render), ...])`를 부릅니다.
3. `sp/course.py`의 해당 `Lecture`에 `page="lectures/lecNN/page.py"`, `short`, `topics`를 채웁니다. Menu와 Home의 강의 목록에 자동으로 나타납니다.
4. Quiz의 숫자 답은 `tests/test_content.py`처럼 본문과 따로 다시 계산해서 검사합니다.

Section 안에서 쓰는 조각들:

| 함수 | 쓰임 |
|---|---|
| `ui.key_idea` | section의 핵심 한두 문장 |
| `ui.heading(text, kind)` | 제목. `kind`는 개념, 수식, Simulator, 예제, 확인 |
| `ui.formula(latex, key, symbols)` | 식과 기호 풀이 |
| `ui.step(n, title, key)` | 유도의 한 단계 (글, 식, 그림을 함께) |
| `ui.sim(title, key)` | simulator panel. 안의 함수는 `@st.fragment`로 만들어 그 부분만 다시 계산 |
| `ui.try_it([...], key)` | simulator에서 해 볼 실험 안내 |
| `ui.example(title)` | 접을 수 있는 예제 |
| `theme.figure`, `theme.line`, `theme.stems`, `theme.show` | chart |
| `quiz.ask(q)`, `quiz.quiz(questions, key)` | 확인 문제, quiz |

## 설계 메모

- **Section tab은 열린 것만 실행됩니다.** `st.tabs(..., on_change="rerun", bind="query-params")`를 써서
  열린 tab의 함수만 돌고, 주소에 `?lec01=Signal`처럼 남아 section을 바로 공유할 수 있습니다.
- **Chart 색은 역할로 정합니다.** 파랑은 실제(깨끗한) signal, 주황은 처리 결과, 청록은 세 번째 계열,
  회색은 noise 낀 측정값입니다. 색은 Streamlit의 Plotly placeholder(`#000001` ...)로 적어 두고 browser가
  현재 theme의 `chartCategoricalColors`로 바꾸므로, light와 dark 모두에서 맞는 색이 나옵니다.
  이 placeholder는 Streamlit 내부 규칙이라 `requirements.txt`에서 Streamlit version을 고정했고,
  `tests/test_app.py`가 규칙이 바뀌면 알려 줍니다.
- **Widget 값은 section을 옮겨도 남습니다** (`persist_state="session"`).

## 검사

```bash
pip install pytest
pytest
```

계산 함수, 본문에 나오는 숫자, quiz의 모든 정답, 모든 page와 section의 렌더링을 검사합니다.

## 데이터와 출처

- Sunspot: 연평균 sunspot number 1700~2008, NOAA National Geophysical Data Center (public domain).
- ECG, 온도, 소리, image, movie, radar signal은 모두 이 저장소의 code가 만든 합성 데이터입니다.
- 퓨리에 변환 simulator와 영상의 예제는 3Blue1Brown의 [But what is the Fourier Transform?](https://www.youtube.com/watch?v=spUNpyF58BY)을 바탕으로 그림과 설명을 새로 만든 것입니다.
- 퓨리에 변환 영상의 내레이션은 Supertonic 3 음성 합성 model로 만들었습니다.
- 글꼴: IBM Plex Sans KR, IBM Plex Mono (SIL Open Font License), Google Fonts에서 불러옵니다.

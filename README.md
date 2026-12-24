# Signal Processing 학습 사이트

Signal processing을 **개념, 수식, 예제, simulator, quiz**로 공부하는 Streamlit 앱입니다.
강의 순서는 Barry Van Veen 교수의 공개 강의 시리즈
[Introduction and Background](https://www.youtube.com/playlist?list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr)를 따르고,
설명과 예제, simulator는 같은 주제를 직접 실험하며 공부할 수 있도록 새로 구성했습니다.

배포 주소: <https://sigprocessing.streamlit.app>

## 지금 들어 있는 것

| 페이지 | 내용 |
|---|---|
| Home | 사이트 소개, 바로 만져 보는 ECG simulator, 강의 목록 |
| 1강 Introduction to Signal Processing | 10개 section: 큰 그림, Signal, Signal processing, ① Noise 제거, ② Distortion 보정, ③ 정보 추출, Model, 수학, 정리, Quiz |

1강의 simulator: signal gallery(온도, 소리, ECG, sunspot, image, movie), sampling, system 맛보기,
ECG noise 제거와 M의 trade-off, moving average 창 animation, σ²/M 확인, echo 넣고 지우기(소리 재생),
image blur 복원(역필터와 정규화), radar 거리와 속도 추정, model 차수와 오차, inner product 탐색기,
누적 합(가속도에서 거리까지), 평균의 불확실성. 확인 문제 14개와 quiz 16문제가 있습니다.

## 실행

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Python 3.12 또는 3.13에서 확인했습니다 (Streamlit 1.69는 Python 3.11 이상이 필요합니다).

## 배포

Streamlit Community Cloud에 `sigprocessing`이라는 이름으로 올라가 있습니다.
`main` branch에 push하면 자동으로 다시 배포됩니다. 따로 할 일은 없습니다.

같은 저장소를 다른 이름으로 새로 올릴 때의 설정은 다음과 같습니다.

1. <https://share.streamlit.io>에 GitHub 계정으로 로그인하고 **Create app**을 누른 뒤 "Yup, I have an app"을 고릅니다.
2. Repository `wscrony/signalprocessing`, Branch `main`, Main file path `streamlit_app.py`를 넣습니다.
3. App URL에 원하는 이름을 넣습니다 (`<이름>.streamlit.app`이 됩니다).
4. Advanced settings의 Python version은 기본값(3.12)을 그대로 두거나 3.13을 고릅니다.
5. **Deploy**를 누릅니다.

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
| `ui.metrics([...])` | 숫자 read-out 한 줄. 좁아지면 5개가 3 + 2로, 4개가 2 + 2로 다시 놓임 |
| `ui.split(spec, key)` | 글이나 control 옆에 그림을 놓는 column. 글 쪽이 너무 좁아지면 위아래로 쌓임 |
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
- **Layout은 화면 폭이 아니라 자기가 받은 폭에 맞춰 바뀝니다.** Streamlit은 column을 640px 아래에서만 쌓고,
  sidebar가 열려 있으면 본문이 400~560px까지 좁아지는 구간(tablet, 작은 laptop, 반으로 나눈 창)이 생깁니다.
  그래서 `sp/style.css` 끝의 규칙이 column에 들어 있는 것(chart, 식, slider, button)에 따라 최소 폭을 주고,
  모자라면 줄을 바꿉니다. Container query 대신 `min(X, calc((기준 - 100%) * 999))`로 폭을 판정하므로
  chart의 전체 화면 보기를 막지 않습니다. 새 강의에서는 `st.columns`를 그대로 써도 이 규칙이 적용되고,
  숫자 줄과 글 옆의 그림은 위 표의 `ui.metrics`, `ui.split`을 쓰면 됩니다.
- **한글은 단어 중간에서 줄이 바뀌지 않습니다.** Streamlit이 문단에 직접 `word-break: break-word`를 주기 때문에
  `sp/style.css`에서 문단을 지정해 `keep-all`로 바꿉니다.

## 검사

```bash
pip install pytest
pytest
```

계산 함수, 본문에 나오는 숫자, quiz의 모든 정답, 모든 page와 section의 렌더링을 검사합니다.

## 데이터와 출처

- Sunspot: 연평균 sunspot number 1700~2008, NOAA National Geophysical Data Center (public domain).
- ECG, 온도, 소리, image, movie, radar signal은 모두 이 저장소의 code가 만든 합성 데이터입니다.
- 글꼴: IBM Plex Sans KR, IBM Plex Mono (SIL Open Font License), Google Fonts에서 불러옵니다.

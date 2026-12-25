"""Optional hands-on sequence linked from the Lecture 1 image lesson."""

import streamlit as st

from lectures.fourier import player
from lectures.lec01 import common as cm
from lectures.lec01 import fourier_lab as lab
from lectures.lec01 import pattern_lab

keys = list(lab.LABS)
topic = st.query_params.get("lab", "code")
if topic not in keys:
    topic = "code"
pos = keys.index(topic)


def back() -> None:
    st.page_link(
        "lectures/lec01/page.py",
        query_params={cm.KEY: cm.DISTORTION},
        label="1강 · Distortion & Echo",
        icon=":material/arrow_back:",
    )


def contents() -> None:
    for i, (key, label) in enumerate(lab.LABS.items()):
        if i in player.GROUPS:
            st.caption(player.GROUPS[i])
        title = f"{i + 1:02d}　{label}"
        if i == pos:
            st.markdown(f"**:blue[{title}]**")
        else:
            st.page_link(lab.PAGE, label=title, query_params={"lab": key}, width="stretch")


def pager() -> None:
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        if pos:
            prev = keys[pos - 1]
            st.page_link(lab.PAGE, label=lab.LABS[prev], icon=":material/chevron_left:", query_params={"lab": prev})
        else:
            back()
        if pos < len(keys) - 1:
            nxt = keys[pos + 1]
            st.page_link(
                lab.PAGE,
                label=lab.LABS[nxt],
                icon=":material/chevron_right:",
                icon_position="right",
                query_params={"lab": nxt},
            )
        else:
            back()


with st.sidebar:
    back()
    st.page_link("lectures/fourier/guide.py", label="Fourier 입문 영상", icon=":material/play_circle:")
    st.subheader("Fourier Lab")
    contents()
with st.container(horizontal=True, vertical_alignment="center", gap="small"):
    with st.popover("실험 목차", icon=":material/menu_book:"):
        contents()
    player.video_link(topic, label="이 주제 영상")
    with st.popover("강의 자료", icon=":material/download:"):
        player.materials(pos + 1)
        lab.downloads(script=topic == "code")
    if topic != "code":
        lab.link(label="한 줄 실행")
    if topic != "image":
        lab.link("image", "8×8 사진")
st.markdown(f"**:blue[Fourier Lab]**　/　{pos + 1:02d} of {len(keys)}　/　**{lab.LABS[topic]}**")
if topic == "image":
    st.subheader("한 줄에서 사진 한 장으로")
    st.markdown(
        "1초짜리 Signal에서는 시간 t에 따라 화살표를 돌렸습니다. 사진에서는 **열 n과 행 m**에 따라 돌립니다. "
        "가로로 u번, 세로로 v번 반복되는 무늬를 찾으려면 한 칸마다 각각 u/8, v/8바퀴씩 더 돌립니다."
    )
    st.latex(r"f t\quad\longrightarrow\quad u\,\frac{n}{8}+v\,\frac{m}{8}")
    st.markdown(
        "예를 들어 (u, v) = (2, 0)이면 오른쪽 한 칸에 ¼바퀴, 아래 한 칸에는 0바퀴입니다. "
        "같은 열의 밝기가 함께 더해져 **세로줄**을 읽습니다. 반대로 (0, 2)는 가로줄을 읽습니다."
    )
    st.markdown(
        "이 사진은 회색 0.50에 세로줄, 가로줄, 사선을 더해 만들었습니다. 이 세 무늬의 밝고 어두운 차이가 **F**입니다. "
        "카메라가 남긴 비율 **H**를 곱하고 Noise가 더한 차이 **W**를 더하면 관측값 **G**가 됩니다. "
        "이웃을 섞을 때는 가운데에 ½, 양옆에 ¼씩 줍니다. 끝을 넘으면 반대편으로 이어집니다."
    )
    st.latex(r"G(u,v)=H(u,v)\cdot F(u,v)+W(u,v)")
    pattern_lab.camera(show_code=True)
else:
    lab.display(topic)
pager()
with st.expander("Python 파일과 Notebook 실행 방법", expanded=topic == "code"):
    st.markdown(
        "- **wind.py**는 Python 3에서 `python wind.py`로 실행하세요. 추가 설치 없이 세 속도의 12개 좌표를 출력합니다.\n"
        "- **fourier.ipynb**는 Jupyter 또는 Google Colab에서 열고 위부터 `Shift + Enter`로 실행하세요. "
        "NumPy와 Matplotlib으로 한 점, FFT, 8×8 사진을 차례로 계산합니다. 끝에 연습문제 3개와 풀이가 있습니다."
    )
    if topic == "code":
        st.caption(
            "화면에서는 Python이 미리 계산한 값을 한 줄씩 확인합니다. 코드를 바꿔 실행하려면 파일을 내려받으세요."
        )
back()

"""A cue-indexed companion for the Introduction and Background playlist."""

import json
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from sp.course import LECTURES, lecture
from sp.source_filters import compare_filters

ROOT = Path(__file__).resolve().parents[1] / "assets/source-lab"
DATA = json.loads((ROOT / "coverage.json").read_text())


def clock(t):
    return f"{int(t) // 60:02}:{int(t) % 60:02}"


def download(name, title, mime):
    st.download_button(
        title,
        (ROOT / name).read_bytes(),
        file_name="source-lab-" + name,
        mime=mime,
        on_click="ignore",
        icon=":material/download:",
    )


def filter_bank(n):
    st.subheader("Four Filters · 같은 입력으로 비교하기")
    st.write(
        "입력은 0번 이전에 0입니다. Average와 Difference는 여섯 점에 각각 같은 부호와 교대 부호를 씁니다. "
        "Recursive LP와 HP는 직전 출력에 각각 0.95와 −0.95를 곱하고 현재 입력의 5%를 더합니다."
    )
    name = st.radio(
        "Input",
        ["Step at 20", "Low · π/8", "High · 7π/8", "Impulse"],
        index=1 if n == 12 else 3 if n == 11 else 0,
        horizontal=True,
    )
    table = compare_filters(name)
    t = st.slider("Sample n", 0, 95, 1 if n == 11 else 25)
    fig = go.Figure()
    for label, arr in table.items():
        fig.add_scatter(y=arr.tolist(), name=label, mode="lines", line=dict(width=2))
    fig.add_vline(x=t, line_dash="dot")
    fig.update_layout(
        height=345,
        margin=dict(t=8, b=5, l=5, r=5),
        legend=dict(orientation="h"),
        xaxis_title="n",
        yaxis=dict(range=[-1.1, 1.1]),
        hovermode="x unified",
    )
    st.plotly_chart(fig, width="stretch")
    st.table([{"Output": k, "n": t, "Value": round(float(v[t]), 7)} for k, v in table.items()])
    st.caption("Cosine은 0번에 켜지므로 초반에 과도 응답이 섞입니다. 12강의 정상 상태 배율과 구분하세요.")
    with st.expander("Python · 네 필터 전체 코드"):
        st.code((ROOT.parents[1] / "sp/source_filters.py").read_text(), language="python")


def calculation(n, i, r):
    key = f"source-{n}-{i}"
    st.subheader(f"{i + 1:02}　{r['name']}")
    st.write(r["body"])
    if (n, i) == (14, 2):
        st.caption(
            "원본 5분 무렵의 자동 자막에는 Canonical Component Analysis라는 표현도 나옵니다. 정확한 명칭이 불확실해 통계 기반 기저의 예로만 표시합니다."
        )
    st.info(r["formula"])
    mid = r["values"][1]
    st.write(f"**노트 {1 + i // 3}쪽 · {i + 1}번**　{r['param']} = {mid}일 때 {r['label']} 값을 계산해 보세요.")
    guess = st.radio("후보 선택 · 유효 숫자 최대 5자리", r["choices"], horizontal=True, index=None, key=key + "-guess")
    done = st.session_state.get(key + "-done", False)
    if st.button("계산 확인", key=key + "-check", disabled=guess is None):
        if guess == r["shown"][1]:
            st.session_state[key + "-done"] = done = True
            st.success("맞습니다. 아래에서 다른 입력도 비교해 보세요.")
        else:
            st.warning("다시 계산해 보세요. " + r["voice"][0])
    if not done and st.button("단계별 풀이 열기", key=key + "-open"):
        st.session_state[key + "-done"] = done = True
    if done:
        st.write(r["voice"][1])
    st.markdown("#### Simulator　·　" + r["label"])
    selected = st.radio(
        "u　/　" + r["param"],
        [0, 1, 2],
        format_func=lambda k: str(r["values"][k]),
        horizontal=True,
        index=1,
        key=key + "-u",
    )
    vals = [v if done or k != 1 else None for k, v in enumerate(r["vals"])]
    labels = [s if done or k != 1 else "?" for k, s in enumerate(r["shown"])]
    fig = go.Figure(
        go.Bar(
            x=["u = " + str(v) for v in r["values"]],
            y=vals,
            text=labels,
            textposition="outside",
            cliponaxis=False,
            marker_color=["#2461ce" if k == selected else "#4da9a2" for k in range(3)],
        )
    )
    fig.update_layout(height=270, margin=dict(t=34, b=28, l=8, r=8), yaxis_title=r["label"])
    st.plotly_chart(fig, width="stretch", key=key + "-plot")
    st.write("　 / 　".join(f"u = {u} → {s}" for u, s in zip(r["values"], labels)))
    u = r["values"][selected]
    st.markdown("#### Python　·　한 줄씩 확인하기")
    st.caption("NumPy를 불러오고 선택한 입력을 u에 저장합니다. answer는 같은 입력의 막대 높이입니다.")
    lines = ["import numpy as np", f"u = {u}"]
    if "polyval" in r["expr"]:
        lines += ["z = np.exp(1j*np.pi*u)"]
        st.caption("단위원 위 점 z를 만들고, polyval로 분자와 분모의 다항식 값을 각각 구합니다.")
    lines.extend(["answer = " + r["expr"], "print(round(float(answer), 8))"])
    st.code("\n".join(lines), language="python", line_numbers=True, wrap_lines=True)
    if vals[selected] is not None:
        st.write(f"**{r['label']}**　≈　{labels[selected]}")
    else:
        st.caption("가운데 막대의 값은 정답을 확인하거나 풀이를 열면 나타납니다.")


def main():
    num = st.query_params.get("n", "1")
    n = int(num) if num in [str(x.number) for x in LECTURES] else 1
    ch = DATA[n - 1]
    lec = lecture(n)
    rows = ch["rows"]
    st.caption("SIGNAL PROCESSING　 /　 SOURCE LAB　 /　 01 — 14")
    st.title(f"{n:02}　{lec.title}")
    with st.container(horizontal=True, vertical_alignment="center"):
        st.page_link(lec.page, label=f"{n}강 본문", icon=":material/arrow_back:")
        with st.popover("다른 강의 보충편"):
            for item in LECTURES:
                st.page_link(
                    "lectures/source_lab.py",
                    label=f"{item.number:02}　{item.short}",
                    query_params={"n": str(item.number)},
                )
    st.write("**기존 강의**　" + ch["prior"])
    st.write("**이번 보충편**　" + ch["addition"])
    with st.container(horizontal=True):
        download(f"{n:02}.pdf", "보충 노트와 풀이 PDF", "application/pdf")
        download(f"{n:02}.ipynb", "Python 실습", "application/x-ipynb+json")
        download(f"{n:02}.ko.vtt", "수식 포함 한국어 자막", "text/vtt")
    with st.expander("1~14강 전체 자료 · 원본 자막 대조표"):
        st.caption(
            "공개 영문 자동 자막의 시작 시각으로 각 발화를 한 구간에 배정했습니다. 시간은 주제 전환의 근삿값입니다. "
            "자막에 나오지 않은 판서와 음원은 포함하지 않습니다. 수치는 강의에서 읽은 근삿값과 별도로 만든 실습 예시를 함께 씁니다."
        )
        with st.container(horizontal=True):
            download("all.pdf", "전체 보충 노트", "application/pdf")
            download("all.ipynb", "전체 Python", "application/x-ipynb+json")
            download("audit.md", "14강 대조표", "text/markdown")
            download("cue-index.csv", "발화별 원본 시각 CSV", "text/csv")
        for item in DATA:
            st.page_link(
                "lectures/source_lab.py",
                label=f"{item['n']:02}　{item['addition']}",
                query_params={"n": str(item["n"])},
            )
    st.divider()
    left, right = st.columns([1, 1.15], gap="large")
    with left:
        st.subheader("원본 구간 선택")
        st.caption(f"영문 자동 자막 {ch['count']:,}개 · 첫 발화 {clock(ch['first'])} / 마지막 발화 {clock(ch['last'])}")
        i = st.radio(
            "주제",
            range(6),
            format_func=lambda i: clock(rows[i]["start"]) + "　" + rows[i]["name"],
            key=f"chapter-{n}",
            label_visibility="collapsed",
        )
        r = rows[i]
        st.markdown(
            f"[{clock(r['start'])}–{clock(r['end'])}　원본 영상 ↗]({lec.video_url}&t={r['start']}s)　·　발화 {r['count']}개"
        )
        st.subheader("보충 해설　·　한국어 AI 음성")
        st.caption("선택한 주제부터 재생됩니다. 먼저 풀고 싶다면 영상은 나중에 열어 보세요.")
        vtt = (ROOT / f"{n:02}.ko.vtt").read_text()
        start = vtt.split("NOTE " + r["name"] + "\n\n")[1].split(" -->")[0]
        extra = st.toggle("수식 자막 추가", help="음성 자막은 영상에 포함됩니다. 수식과 수치를 크게 읽을 때 켜세요.")
        st.video(
            str(ROOT / f"{n:02}.mp4"),
            start_time=int(float(start[-6:])) + int(start[3:5]) * 60,
            subtitles={"한국어 · 수식": vtt} if extra else None,
        )
        with st.expander("보충 영상의 한국어 자막 읽기"):
            for row in rows:
                st.markdown("**" + row["name"] + "**")
                st.write(" ".join(row["voice"]))
                st.caption(row["formula"])
    with right:
        calculation(n, i, r)
    if n in (10, 11, 12):
        st.divider()
        filter_bank(n)


main()

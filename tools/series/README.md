# Lecture companion for 02–14

Each route `/lecture-NN?watch=i` selects one episode. The first three show the site simulator and a second worked example, the next three solve check questions, the next six solve the end exercises, and number 13 solves the open response. The first three also walk through page 6 of the individual notes. Page numbers in the player refer to that lecture's booklet.

The app reads the numeric example, Python lines, paper prompt and step-by-step solutions from each lecture's `walk.py`. For the follow-up printed on page 6 it uses `sp.quick_checks.PYTHON_CHECKS`. The form values on the live chart are independent of the fixed example so students can try other inputs without changing the answer key.

After editing a worked example, rebuild the saved NumPy outputs and the combined practice notebook from the repository root.

```sh
python -m tools.series.traces
python -m pytest -q tests/test_course_series.py tests/test_series_media.py tests/test_practice_series.py
```

The examples run offline during this build. The web app never executes student input. See [the handout instructions](../notes/README.md) for the printable editions.

Audio and video are authored separately. Update the matching H.264/AAC MP4 and Korean WebVTT under `assets/series/NN/` when the example changes. An episode starts at zero, has continuous timestamps, and uses WebVTT NOTE blocks for navigation. A lab has two writing cues beginning with “빈칸에 적기 · ” and “출력 예상 · ”. A worked problem uses “직접 계산 · ”. The next cue starts the solution. Keep these eight-second writing intervals silent and verify the chapter menu, pause and resume buttons in a browser.

The linked source videos are Barry Van Veen's [Introduction and Background](https://www.youtube.com/playlist?list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr). The Korean walkthroughs use original scripts and examples, screen captures of these Streamlit simulators, executed NumPy calculations, and edited Korean AI speech from Sound.

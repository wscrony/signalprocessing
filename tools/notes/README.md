# Lecture PDFs

Streamlit serves the checked-in A4 files in `output/pdf/`. The renderer and fonts are build-time dependencies only. For a new lecture, name the files `lecture-NN-notes.pdf` and `lecture-NN-solutions.pdf` and call `sp.handouts.lecture_downloads(lecture)` on its lesson and video pages.

## Rebuild lecture 01

The notes contain 21 A4 pages. The printed numbers, bookmarks and PDF page labels match the references in the videos and answer key. Read 06A and 06B before exercise 06, then 07A before exercise 07. These three supplementary pages have no answer fields. Page 13 begins on physical page 16. To rebuild just the notes, use `python -m tools.notes.lecture01 --notes-only`.

Run from the repository root in a Python environment with NumPy and Pillow. This uses the same synthetic data and DSP functions as the interactive labs.

```sh
python -m pip install reportlab==4.4.9 matplotlib==3.10.3
mkdir -p tmp/pdfs
curl -fLsS https://raw.githubusercontent.com/google/fonts/main/ofl/nanumgothic/NanumGothic-Regular.ttf -o tmp/pdfs/NanumGothic-Regular.ttf
curl -fLsS https://raw.githubusercontent.com/google/fonts/main/ofl/nanumgothic/NanumGothic-Bold.ttf -o tmp/pdfs/NanumGothic-Bold.ttf
python -m tools.notes.lecture01
pdftoppm -scale-to 1100 -png output/pdf/lecture-01-notes.pdf tmp/pdfs/notes
pdftoppm -scale-to 1100 -png output/pdf/lecture-01-solutions.pdf tmp/pdfs/solutions
```

Review the rendered pages, including blank writing space and answer numbering. If changing the guide, compare the printed VIDEO times with `assets/lecture01/guide.ko.vtt`. Only commit the PDFs and their source. [Nanum Gothic](https://github.com/google/fonts/tree/main/ofl/nanumgothic) is distributed under the SIL Open Font License.

## Rebuild lectures 02–14 and the collected editions

Install the application requirements, Matplotlib, ReportLab, the two Nanum Gothic fonts listed above and XeLaTeX with fontspec, fancyhdr, amsmath and hyperref. The collection step uses pypdf and draws the lecture 01 review diagram with ReportLab. Run these commands from the project root with both lecture 01 PDFs already present.

```sh
python -m pip install pypdf==6.9.2
python -m tools.notes.series
python -m tools.notes.collection
pdftoppm -scale-to 1100 -png output/pdf/signal-processing-notes.pdf tmp/pdfs/series-notes
pdftoppm -scale-to 1100 -png output/pdf/signal-processing-solutions.pdf tmp/pdfs/series-solutions
```

Each lecture from 02 through 14 contains six pages of notes and three pages of solutions. The first three note pages each cover a simulator and a check question. The next two contain six exercises. The final page pairs the three video blanks with short Python questions and ends with an open-response problem. The solutions follow the same order, with all three checks on page 1 and the six exercises on page 2.

The series builder captures each default experiment with Streamlit AppTest and renders the plotted samples with Matplotlib. The English terms, blanks, candidates and worked explanations come from each lecture's `walk.LABS`. The open responses come from `sp.transfer.ITEMS`. When changing a blank, verify the exact answer in `BLANK_VALUES` and run the related one-line expression in `sp.quick_checks.PYTHON_CHECKS` to confirm its printed result. The builder rejects unexpected pagination, missing glyphs and overfull lines. To update a subset, pass lecture numbers to the series module and rebuild both collections.

The collections contain 101 pages of notes and 47 pages of solutions. Each starts with a clickable index and ends with the lecture 01 review. Lectures 02 through 14 keep their open-response problem on their own final page. The collector checks the A4 page dimensions, bookmarks, index destinations and the exact sequence of video URLs in both the standalone and collected pages. Episode numbers 1–3 open the labs and blanks, 4–6 the check questions, 7–12 the six exercises and 13 the open response. Review the rendered Korean text, graph labels, handwriting space and links after each build.

For an isolated build, put copies of the two published lecture 01 PDFs in a staging directory. Use `--output DIR` with the series builder and `--folder DIR` with the collector. This keeps the working copies of lecture 01 untouched.

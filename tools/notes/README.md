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

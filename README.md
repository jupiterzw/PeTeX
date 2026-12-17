# PeTeX

Write bilingual mathematics slides, lecture notes and exercises in one self-contained lesson. PeTeX supplies the preambles, title pages, headers, footers and styles.

| Write in | Output | Worked example |
| --- | --- | --- |
| `slides.tex` | `build/beamer.pdf` | [4:3 slides](previews/beamer.pdf) |
| `notes.tex` | `build/lecture.pdf` | [A4 lecture notes](previews/lecture.pdf) |
| `exercises.tex` | `build/sheet.pdf` | [A4 worksheet](previews/sheet.pdf) |

## Start a lesson

Run these commands from the directory where you keep lessons.

```sh
petex "Linear Algebra"
cd "Linear Algebra"
latexmk
```

The command creates a new folder and opens it in Grok Build (Cursor). Running `petex` from the PeTeX repository root puts the lesson alongside the repository. Existing folders are never overwritten.

- Use `petex --no-open "Linear Algebra"` to skip launching the editor.
- Use `petex "Speed = Distance / Time" --dir speed` for a separate folder name.
- Supply a plain-text title. You can add math in `metadata.tex` after creation.

The generated folder includes local copies of the styles and build settings. You can move it anywhere or share it with someone who has the required TeX installation and fonts. Existing lessons keep their original layout.

## Write the lesson

Open the whole lesson folder. Keep the first `% !TeX root` line in each writing file so LaTeX Workshop can find the right document in `petex/`. Write frames in `slides.tex`, ordinary LaTeX in `notes.tex`, and questions in `exercises.tex`. Use `\answerspace{3cm}` after a question for working space.

Save illustrations in `figures/` and include them by filename, for example `\includegraphics[width=.7\linewidth]{plot.pdf}`.

### Shared metadata

The generator fills in `metadata.tex` for all three documents. The optional short title defaults to the full title. Set it when the title is too long for the slide footer.

```latex
\title{Introduction to Linear Algebra}
\shorttitle{Linear Algebra}
\author{Peter W.}
```

PeTeX links the default name to [Peter W.](https://www.jupiterzw.com). Changing the name removes that link.

### Build and preview

Run `latexmk` from the lesson folder or press **Cmd+Shift+B** to build everything. To build one PDF, run `latexmk petex/beamer.tex`, `latexmk petex/lecture.tex` or `latexmk petex/sheet.tex`. All output stays in `build/`.

In LaTeX Workshop, run **Build LaTeX project** from a writing file. When editing shared metadata, switch to the document you want to preview or build all three. The included recipe uses XeLaTeX and SyncTeX.

## Multiple-choice questions

All three documents load `multiplechoice.sty`. Place the choices after a question, inside a frame for slides or under an exercise for worksheets.

```latex
\begin{multiplechoice}
    \item \(668\)
    \item \(669\)
    \item \(1002\)
    \item \(2003\)
    \item \(2004\)
\end{multiplechoice}
```

Labels are automatic. The layout uses the available line width and the widest choice. Use `\begin{multiplechoice}[2]` to limit the grid to two columns. Wider choices can still reduce it to one.

## Install on another Mac

With Python 3 and `~/.local/bin` on your PATH, run these commands from the PeTeX repository root once. The link points to this checkout, so keep it in place.

```sh
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/bin/petex" "$HOME/.local/bin/petex"
```

Building requires latexmk, XeLaTeX, the packages used by the styles, and the Palatino and STFangsong fonts.

## Maintain PeTeX

| Folder | Contents |
| --- | --- |
| `styles/` | Four shared packages used by examples and copied into new lessons |
| `templates/` | Writing files, metadata, internal document wrappers and lesson build configuration |
| `examples/` | Complete source documents with worked teaching examples |
| `previews/` | Three example PDFs for readers |
| `bin/` | The `petex` generator |
| `tests/` | Automated checks for lesson generation, compilation and navigation |
| `sandbox/` | Local palette experiments and theme references, ignored by Git |
| `build/` | Local PDF output and temporary files, ignored by Git |

From the repository root, run `latexmk` to build all examples or `latexmk examples/lecture.tex` for one. After reviewing them, refresh the published copies with `cp build/beamer.pdf build/lecture.pdf build/sheet.pdf previews/`.

Run `python3 tests/smoke_test.py` to generate a temporary bilingual lesson, compile all three documents, and check the editor recipe, figures, multiple-choice questions and two-way SyncTeX navigation.

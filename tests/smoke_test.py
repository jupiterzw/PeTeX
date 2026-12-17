#!/usr/bin/env python3
"""Build a disposable lesson with both latexmk and the LaTeX Workshop recipe."""

import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DOCS = {"beamer": "slides", "lecture": "notes", "sheet": "exercises"}
CHOICES = r"""\begin{multiplechoice}
    \item \(668\)
    \item \(669\)
    \item \(1002\)
    \item \(2003\)
    \item \(2004\)
\end{multiplechoice}
\begin{multiplechoice}[2]
    \item \(\frac{1}{2}\)
    \item \(\begin{cases}x & x\ge 0\\-x & x<0\end{cases}\)
    \item \(x^2-1\)
    \item \(2x+1\)
\end{multiplechoice}
\begin{multiplechoice}
    \item A longer sentence that needs to wrap across several lines when the available width is limited.
    \item None of these.
\end{multiplechoice}
"""


def run(folder, *command):
    result = subprocess.run(command, cwd=folder, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, errors="replace", timeout=120)
    if result.returncode:
        raise RuntimeError(f"{command} failed\n{result.stdout[-3000:]}")
    return result.stdout


def check_build(folder, original):
    build = folder / "build"
    assert set(folder.iterdir()) == original
    assert {pdf.stem for pdf in build.glob("*.pdf")} == set(DOCS)
    for name in DOCS:
        log = (build / f"{name}.log").read_text(errors="replace")
        assert "This is XeTeX" in log
        for issue in ("Overfull", "Missing character:", "undefined references"):
            assert issue not in log, (name, issue)
        assert (build / f"{name}.pdf").read_bytes().startswith(b"%PDF-"), name
        assert (build / f"{name}.synctex.gz").stat().st_size > 0, name
        inputs = (build / f"{name}.fls").read_text()
        assert str(folder / f"{DOCS[name]}.tex") in inputs
        assert str(folder / "metadata.tex") in inputs
        assert str(ROOT / "styles") not in inputs


def smoke_test(tmp):
    title = "50% Algebra & 函数"
    run(tmp, ROOT / "bin/petex", "--no-open", title)
    folder = tmp / title
    original = set(folder.iterdir())
    internal = folder / "petex"
    original_internal = set(internal.iterdir())
    assert (folder / "figures").is_dir()
    assert {p.stem for p in folder.glob("*.tex")} == {*DOCS.values(), "metadata"}
    assert not list(folder.glob("*.sty"))
    assert (folder / ".vscode/tasks.json").read_bytes() == (ROOT / "templates/.vscode/tasks.json").read_bytes()
    for shared in ("metadata.tex", "petex/lesson.tex", "petex/multiplechoice.sty"):
        assert "!TeX root" not in (folder / shared).read_text()
    metadata = folder / "metadata.tex"
    assert r"\title{50\% Algebra \& 函数}" in metadata.read_text()

    run(folder, "latexmk")
    check_build(folder, original)
    shutil.copyfile(folder / "build/sheet.pdf", folder / "figures/sample.pdf")
    shutil.rmtree(folder / "build")  # Require the editor recipe to rebuild from scratch.
    metadata.write_text("\\title{Functions and graphs}\n\\shorttitle{Graphs}\n\\author{Ada}\n")

    settings = json.loads((folder / ".vscode/settings.json").read_text())
    assert settings["latex-workshop.latex.outDir"] == "%DIR%/../build"
    assert settings["latex-workshop.latex.recipe.default"] == "first"
    recipe = settings["latex-workshop.latex.recipes"][0]
    tool = settings["latex-workshop.latex.tools"][0]
    assert recipe["tools"] == [tool["name"]] and tool["command"] == "latexmk"
    for name, content in DOCS.items():
        wrapper = internal / f"{name}.tex"
        assert wrapper.read_text().startswith("% !TeX recipe = " + recipe["name"])
        assert (internal / f"{name}.sty").read_text().startswith(f"% !TeX root = {wrapper.name}")
        doc = folder / f"{content}.tex"
        source = doc.read_text()
        assert source.startswith(f"% !TeX root = petex/{wrapper.name}")
        assert r"\documentclass" not in source and r"\begin{document}" not in source
        body = CHOICES
        if name == "beamer":
            body = "\\begin{frame}{Choices}\n" + body + "\\end{frame}\n"
        else:
            body += r"\includegraphics[width=1cm]{sample.pdf}" + "\n"
        source += body
        doc.write_text(source)
        args = [arg.replace("%DOC%", str(internal / name)) for arg in tool["args"]]
        run(internal, tool["command"], *args)
        line = source.splitlines().index(r"    \item \(668\)") + 1
        pdf = f"build/{name}.pdf"
        position = run(folder, "synctex", "view", "-i", f"{line}:1:{doc}", "-o", pdf)
        assert "Page:" in position, f"No SyncTeX result for {name}"
        fields = dict(row.split(":", 1) for row in position.splitlines() if ":" in row)
        point = f"{fields['Page']}:{fields['x']}:{fields['y']}:{pdf}"
        back = run(folder, "synctex", "edit", "-o", point)
        inputs = [row[6:] for row in back.splitlines() if row.startswith("Input:")]
        assert any((folder / path).resolve() == doc for path in inputs), back
    check_build(folder, original)
    assert set(internal.iterdir()) == original_internal


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        smoke_test(Path(directory).resolve())
    print("Passed all three documents with latexmk, the editor recipe and SyncTeX.")

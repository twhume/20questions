#!/usr/bin/env python3
"""Builds the PDF of the paper from doc/paper.md. The Markdown is the only source: paper.tex, fig*.png here and
doc/paper.pdf are all generated, so edit paper.md and run this again.

    python3 doc/latex/build.py

Needs pandoc and pdflatex. paper.tex and the figures beside it compile on their own with pdflatex, which is what
arXiv asks for when a PDF comes from TeX.
"""
import pathlib
import re
import shutil
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
DOC = HERE.parent
DATE = "December 2026"

src = (DOC / "paper.md").read_text()
title = re.match(r"# (.+)\n", src).group(1)
author = re.search(r"^\*\*\[?(.+?)\]?\*\*$", src, re.M).group(1)
found = re.search(r"\n## Abstract\n(.+?)(?=\n## )", src, re.S)
abstract, body = found.group(1).strip(), src[found.end():]

# A figure in the Markdown is an image followed by its caption in italics. LaTeX numbers figures itself.
figures = len(re.findall(r"!\[", body))


def figure(m):
    n, path, caption = m.groups()
    shutil.copy(DOC / path, HERE / f"fig{n}.png")
    return f"![{caption}](fig{n}.png){{width={'78%' if 's50_summary' in path else '100%'}}}\n"  # the tall chart is set narrower


body, n = re.subn(r"!\[Figure (\d+)\]\(([^)]+)\)\n\n\*Figure \d+\. (.+?)\*\n", figure, body)
assert n == figures, f"{figures} images in paper.md but {n} have a caption of the form *Figure N. ...*"

# "Back to section 3." under each appendix heading is a link for the web page; it does nothing useful on paper.
links = len(re.findall(r"(?i)^back to ", body, flags=re.M))
body, n = re.subn(r"^Back to \[section [^\]]+\]\([^)]+\)\.\n\n", "", body, flags=re.M)
assert n == links, "a back-link in a form build.py does not know"

# Our appendix anchors are HTML; give the heading that follows the same id instead.
body = re.sub(r'<a id="([^"]+)"></a>\n(#+ [^\n]+)\n', r"\2 {#\1}\n", body)


def widths(m):
    """Column widths for a table in proportion to how much text each column holds, so long cells wrap sensibly."""
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in m.group(0).strip().split("\n")]
    cells = [r for i, r in enumerate(rows) if i != 1]
    weight = [sum(len(r[k]) for r in cells if k < len(r)) ** 0.5 for k in range(len(rows[0]))]
    dashes = ["-" * max(3, round(60 * w / sum(weight))) for w in weight]
    lines = m.group(0).strip().split("\n")
    lines[1] = "|" + "|".join(dashes) + "|"
    return "\n".join(lines) + "\n"


body = re.sub(r"(?:^\|.*\n)+", widths, body, flags=re.M)

# The reference list: hanging paragraphs, not bullets.
head, refs, tail = re.split(r"(?<=\n## References\n)(.+?)(?=\n## )", body, maxsplit=1, flags=re.S)
body = head + re.sub(r"^- ", r"`\\hangindent=1.5em\\hangafter=1\\noindent{}`{=latex}", refs, flags=re.M).replace("\n`", "\n\n`") + tail

front = "---\n" + f'title: "{title}"\nauthor: "{author}"\ndate: "{DATE}"\nabstract: |\n' \
        + "\n".join("  " + line for line in abstract.split("\n")) + "\n---\n"
(HERE / "paper_for_pandoc.md").write_text(front + body)

subprocess.run(["pandoc", "paper_for_pandoc.md", "-s", "-o", "paper.tex", "-f", "markdown+gfm_auto_identifiers",
                "--shift-heading-level-by=-1", "--lua-filter", "filter.lua", "-H", "header.tex",
                "-V", "documentclass=article", "-V", "fontsize=11pt", "-V", "papersize=letter",
                "-V", "geometry:margin=1in", "-V", "colorlinks=true", "-V", "linkcolor=black",
                "-V", "urlcolor=blue"], cwd=HERE, check=True)
(HERE / "paper_for_pandoc.md").unlink()
for _ in range(2):
    done = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "paper.tex"], cwd=HERE,
                          capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(done.stdout[-3000:])
shutil.move(HERE / "paper.pdf", DOC / "paper.pdf")
log = (HERE / "paper.log").read_text(errors="replace")
print("doc/paper.pdf:", re.search(r"Output written on paper.pdf \((\d+ pages)", log).group(1))
for kind in ("Overfull \\hbox", "undefined", "Missing character"):
    hits = [line for line in log.split("\n") if kind in line]
    if hits:
        print(f"{len(hits)} x {kind}:", *hits[:6], sep="\n  ")

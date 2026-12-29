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
src = re.sub(r"\[Appendix ([A-Z])\]", "[Appendix\u00a0\\1]", src)  # a line never ends between "Appendix" and its letter


def dashes(text):
    """A spaced hyphen between words ("pass - though") is set as a dash, not a hyphen. Code blocks are left alone."""
    out, code = [], False
    for line in text.split("\n"):
        code ^= line.startswith("```")
        out.append(line if code or line.startswith("    ") else re.sub(r"(?<=\S) - (?=\S)", " -- ", line))
    return "\n".join(out)


src = dashes(src)
title = re.match(r"# (.+)\n", src).group(1)
title = title.replace("<br>", "\\\n  ")  # a <br> in the title is a line break in the PDF's title too
author = re.search(r"^\*\*\[?(.+?)\]?\*\*(?:\[\^contact\])?$", src, re.M).group(1)
# An optional affiliation line under the author line goes under the name in the title block.
affiliation = re.search(r"^\*\*.+\n\n(.+)\n\n## Abstract", src, re.M)
# Optional contact details, written as the Markdown footnote [^contact], become a footnote to the name on page 1.
contact = re.search(r"^\[\^contact\]: (.+)\n", src, re.M)
if contact:
    src = src.replace(contact[0], "").replace("[^contact]", "")
    note = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\\href{\2}{\1}", contact[1])
    author += f"`\\thanks{{{note}}}`{{=latex}}"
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


# The reference list: hanging paragraphs, not bullets, in slightly smaller type.
head, refs, tail = re.split(r"(?<=\n## References\n)(.+?)(?=\n## )", body, maxsplit=1, flags=re.S)
SMALL, NORMAL = "\n```{=latex}\n\\begingroup\\small\n```\n", "\n\n```{=latex}\n\\par\\endgroup\n```\n"
body = head + SMALL + re.sub(r"^- ", r"`\\hangindent=1.5em\\hangafter=1\\noindent{}`{=latex}", refs, flags=re.M).replace("\n`", "\n\n`") + NORMAL + tail

front = "---\n" + f'title: |\n  {title}\nauthor: |\n  {author}' + (f"\\\n  {affiliation.group(1)}" if affiliation else "") + f'\ndate: "{DATE}"\nabstract: |\n' \
        + "\n".join("  " + line for line in abstract.split("\n")) + "\n---\n"
(HERE / "paper_for_pandoc.md").write_text(front + body)

subprocess.run(["pandoc", "paper_for_pandoc.md", "-s", "-o", "paper.tex", "-f", "markdown+gfm_auto_identifiers",
                "--shift-heading-level-by=-1", "--lua-filter", "filter.lua", "-H", "header.tex",
                "-V", "documentclass=article", "-V", "fontsize=11pt", "-V", "papersize=letter",
                "-V", "geometry:margin=1in", "-V", "colorlinks=true", "-V", "linkcolor=black",
                "-V", "urlcolor=blue"], cwd=HERE, check=True)
(HERE / "paper_for_pandoc.md").unlink()


def floating(m):
    """pandoc sets every table as a longtable, which sits exactly where it is written and so either splits across two
    pages or leaves the foot of a page blank. Each becomes an ordinary floating table instead: whole, here if it fits,
    otherwise at the top of the next page with the text running on. A caption line written above the table
    ("**Table D1. ...**") goes inside the float, so the two stay together. A table that is the last thing in its
    section is set exactly where it is written ([H]) so that it cannot land inside the next section."""
    if m["rows"].count("\\\\\n") > ONE_PAGE or any(s in m["head"] for s in MAY_SPLIT):
        return m[0]
    last = re.match(r"\s*\\(?:sub)*section\{", m.string[m.end():])  # nothing follows it before the next heading
    where = "H" if last or any(s in m["head"] for s in IN_PLACE) else "!htbp"
    caption = f"{{\\normalsize\\raggedright {m['cap'].strip()}\\par}}\\vspace{{3pt}}\n" if m["cap"] else ""
    return ("\\begin{table}[" + where + "]\n" + caption + "\\centering\\footnotesize\n\\begin{tabular}{" + m["cols"] + "}\n\\toprule\n"
            + m["head"] + "\\midrule\n" + m["rows"] + "\\bottomrule\n\\end{tabular}\n\\end{table}\n")


ONE_PAGE = 30  # rows: a longer table could not fit one page, and stays a longtable
IN_PLACE = ("Pinned revision",)  # Appendix C's table: floating, it landed in the middle of the list that follows it
MAY_SPLIT = ("The questioner", "Way of playing")  # the 20-turn game in Appendix A: held whole it left the foot of a page blank, so it may break between rows
tex = (HERE / "paper.tex").read_text()
tex, tables = re.subn(r"(?P<cap>\\textbf\{Table (?:[^\n]+\n)+\n)?\{\\def\\LTcaptype\{none\}[^\n]*\n\\begin\{longtable\}\[\]\{(?P<cols>.*?)\}\n"
                      r"\\toprule\\noalign\{\}\n(?P<head>.*?)\\midrule\\noalign\{\}\n\\endhead\n\\bottomrule\\noalign\{\}\n\\endlastfoot\n"
                      r"(?P<rows>.*?)\\end\{longtable\}\n\}\n", floating, tex, flags=re.S)
assert tables == tex.count("\\begin{table}[") + tex.count("\\begin{longtable}"), "a table in a form build.py does not know"
(HERE / "paper.tex").write_text(tex)
print(f"{tables} tables: {tex.count(chr(92) + 'begin{table}[!htbp]')} floating, {tex.count(chr(92) + 'begin{table}[H]')} in place")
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

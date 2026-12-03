#!/usr/bin/env python3
"""
Builds docs/checkpoints/Checkpoint-2-Report.pdf from docs/checkpoints/Checkpoint-2-Report.md.
The Markdown file stays the source; this script only adds the cover page, the page footer
and the house style of the other documents (tools/docs/common.py) and converts with LibreOffice
(HTML -> ODT -> PDF; the ODT step is needed so that the footer appears on every page).
Run from the repository root:  python3 tools/docs/checkpoint2.py
"""
import os, re, subprocess, sys, tempfile, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, CSS, esc, PROJECT, TEAM, MEMBER1, MEMBER2, REPO

MD_PATH = "docs/checkpoints/Checkpoint-2-Report.md"
PDF_PATH = "docs/checkpoints/Checkpoint-2-Report.pdf"
UNIVERSITY = "Çankaya University"
COURSE = "SENG 271 — Software Project"
MILESTONE = "Checkpoint 2 — Code v4"
DATE_TEXT = "December 3, 2026"

COVER_CSS = """
h1 { page-break-before: always; }
h1, h2, h3 { font-family: 'Liberation Sans', Arial, sans-serif; }
"""

# ---------------------------------------------------------------- inline Markdown

def inline(text):
    """Escapes HTML and converts `code`, **bold**, *italic* and [text](url)."""
    out, pos = [], 0
    for m in re.finditer(r"`([^`]+)`", text):          # code spans are kept literally
        out.append(_inline_plain(text[pos:m.start()]))
        out.append("<code class='mono'>" + esc(m.group(1)) + "</code>")
        pos = m.end()
    out.append(_inline_plain(text[pos:]))
    return "".join(out)

def _inline_plain(text):
    text = esc(text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"<a href='\2'>\1</a>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+?)\*(?![\w*])", r"<i>\1</i>", text)
    text = re.sub(r"(?<![='\">])(https://\S+)", r"<a href='\1'>\1</a>", text)
    return text

def split_row(line):
    """Splits a Markdown table row at unescaped pipes."""
    cells = re.split(r"(?<!\\)\|", line.strip().strip("|") if not line.strip().startswith("|") else line.strip()[1:-1])
    return [c.replace("\\|", "|").strip() for c in cells]

# ---------------------------------------------------------------- block Markdown

def md_to_html(md):
    lines = md.splitlines()
    html, i = [], 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            code, i = [], i + 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i]); i += 1
            html.append("<pre>" + esc("\n".join(code)) + "</pre>")
            i += 1
        elif line.startswith("# "):
            html.append("<h1>" + inline(line[2:]) + "</h1>"); i += 1
        elif line.startswith("## "):
            html.append("<h2>" + inline(line[3:]) + "</h2>"); i += 1
        elif line.startswith("### "):
            html.append("<h3>" + inline(line[4:]) + "</h3>"); i += 1
        elif line.strip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i])); i += 1
            header, body = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-{3,}:?", c) for c in r)]
            small = " class='small-table'" if len(header) >= 5 else ""
            t = [f"<table width='100%' border='1' cellspacing='0' cellpadding='3'{small}>"]
            t.append("<tr>" + "".join(f"<th>{inline(h)}</th>" for h in header) + "</tr>")
            for r in body:
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</table>")
            html.append("\n".join(t))
        elif line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:]); i += 1
            html.append("<ul>" + "".join(f"<li>{inline(it)}</li>" for it in items) + "</ul>")
        elif line.strip() == "":
            i += 1
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#|```|\||- )", lines[i]):
                para.append(lines[i]); i += 1
            html.append("<p>" + inline(" ".join(para)) + "</p>")
    return "\n".join(html)

# ---------------------------------------------------------------- document

def cover():
    """Cover page (inline styles: LibreOffice's HTML import ignores class selectors).
    The document-information table of the Markdown report follows on page 2."""
    def line(text, size, top, bold=False, color="#000"):
        return (f"<p align='center' style='font-size:{size}pt; margin-top:{top}pt; margin-bottom:0; "
                f"color:{color};{' font-weight:bold;' if bold else ''}'>{esc(text)}</p>")
    return (line(UNIVERSITY, 16, 110) + line(COURSE, 12, 8, color="#333")
            + line(PROJECT, 24, 130, bold=True) + line(MILESTONE, 15, 18)
            + line(TEAM, 14, 120, bold=True) + line(DATE_TEXT, 12, 8, color="#333")
            + line("Repository: " + REPO, 10, 40, color="#333"))

def footer():
    return ("<div title='footer'><p align='center' class='small'>" + esc(TEAM) + " · Checkpoint 2 Report — Code v4 · Page "
            "<sdfield type=PAGE subtype=RANDOM format=PAGE>1</sdfield> of "
            "<sdfield type=DOCSTAT subtype=PAGE format=PAGE>1</sdfield></p></div>")

def build():
    os.chdir(ROOT)
    md = open(MD_PATH, encoding="utf-8").read()
    body = footer() + cover() + md_to_html(md)
    style = CSS + COVER_CSS + ".small-table th, .small-table td { font-size: 8pt; } code.mono { font-size: 8.5pt; }"
    html = (f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Checkpoint 2 Report - Team 24</title>"
            f"<style>@page {{ size: A4; margin: 2cm 1.8cm 2cm 1.8cm; }}{style}</style></head><body>{body}</body></html>")
    work = tempfile.mkdtemp(prefix="cp2build-")
    src = os.path.join(work, "Checkpoint-2-Report.html")
    with open(src, "w", encoding="utf-8") as f:
        f.write(html)
    for target in ("odt", "pdf"):          # HTML -> ODT -> PDF
        source = src if target == "odt" else os.path.join(work, "Checkpoint-2-Report.odt")
        subprocess.run(["soffice", "--headless", "--convert-to", target, "--outdir", work, source],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.copy(os.path.join(work, "Checkpoint-2-Report.pdf"), PDF_PATH)
    shutil.rmtree(work, ignore_errors=True)
    info = subprocess.run(["pdfinfo", PDF_PATH], capture_output=True, text=True).stdout
    pages = [l for l in info.splitlines() if l.startswith("Pages")]
    print(f"{PDF_PATH}: {pages[0] if pages else '?'}  ({os.path.getsize(PDF_PATH) // 1024} KB)")

if __name__ == "__main__":
    build()

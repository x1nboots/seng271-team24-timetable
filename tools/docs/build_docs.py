#!/usr/bin/env python3
"""
Builds the PDF deliverables from the content modules in this folder:
  docs/requirements/SRS-v1.pdf, SRS-v2.pdf
  docs/design/SDD-v1.pdf, SDD-v2.pdf   (with full-page diagram appendices)
  docs/checkpoints/Checkpoint-1-Report.pdf
With the argument `final` it builds only the Final (v3) drafts instead:
  docs/requirements/SRS-final.pdf, docs/design/SDD-final.pdf
Run from the repository root:  python3 tools/docs/build_docs.py [final]
Requires LibreOffice (soffice), poppler-utils (pdfunite) and Pillow.
The diagrams must be generated first:  python3 tools/diagrams/make_diagrams.py
"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, html_to_pdf
import srs, sdd, checkpoint1

def console_output():
    """Compiles and runs the program with input '0' and returns the real console output."""
    subprocess.run(["javac", "-d", "out", *[f"src/{f}" for f in os.listdir(os.path.join(ROOT, "src")) if f.endswith(".java")]],
                   cwd=ROOT, check=True)
    r = subprocess.run(["java", "-cp", "out", "Main"], cwd=ROOT, input="0\n", capture_output=True, text=True, check=True)
    return r.stdout

def main():
    os.chdir(ROOT)
    out = []
    if "final" in sys.argv[1:]:
        out.append(html_to_pdf(srs.srs(3), "docs/requirements/SRS-final.pdf"))
        out.append(html_to_pdf(sdd.sdd(3), "docs/design/SDD-final.pdf",
                               appendix_images=["docs/design/class-diagram-v3.png", "docs/design/scheduling-flowchart-v3.png"]))
        report(out)
        return
    out.append(html_to_pdf(srs.srs(1), "docs/requirements/SRS-v1.pdf"))
    out.append(html_to_pdf(srs.srs(2), "docs/requirements/SRS-v2.pdf"))
    out.append(html_to_pdf(sdd.sdd(1), "docs/design/SDD-v1.pdf",
                           appendix_images=["docs/design/class-diagram-v1.png", "docs/design/scheduling-flowchart-v1.png"]))
    out.append(html_to_pdf(sdd.sdd(2), "docs/design/SDD-v2.pdf",
                           appendix_images=["docs/design/class-diagram-v2.png", "docs/design/scheduling-flowchart-v2.png"]))
    out.append(html_to_pdf(checkpoint1.checkpoint1(console_output()), "docs/checkpoints/Checkpoint-1-Report.pdf"))
    report(out)

def report(out):
    for f in out:
        info = subprocess.run(["pdfinfo", f], capture_output=True, text=True).stdout
        pages = [l for l in info.splitlines() if l.startswith("Pages")]
        print(f"{os.path.relpath(f, ROOT)}: {pages[0] if pages else '?'}  ({os.path.getsize(f)//1024} KB)")

if __name__ == "__main__":
    main()

"""Shared pieces of the document generator: team data, HTML helpers, PDF export."""
import html as _html
import os, subprocess, shutil, tempfile
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROJECT = "Department Course Timetable Management System"
TEAM = "Team 24"
REPO = "https://github.com/x1nboots/seng271-team24-timetable"
MEMBER1 = "İbrahim Can Tamursoylu · x1nboots"
MEMBER2 = "[Name Surname] · [GitHub username] (to be added)"
DATE = "10.11.2026"
DATE_V3 = "16.12.2026"      # Final draft (GUI added)
AUTHORS = "Team 24 (İ. C. Tamursoylu)"
# Verified author e-mails per member (lower-case). Commits are attributed by e-mail, never by display name.
# Member 2 is attributed only after their identity is confirmed; leave the set empty until then.
MEMBER1_EMAILS = {"xinboots@pm.me"}
MEMBER2_EMAILS = set()

CSS = """
body { font-family: 'Liberation Sans', Arial, sans-serif; font-size: 10.5pt; line-height: 1.3; }
h1 { font-size: 17pt; margin-top: 18pt; }
h2 { font-size: 13.5pt; margin-top: 16pt; border-bottom: 1px solid #888; }
h3 { font-size: 11.5pt; margin-top: 12pt; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt 0; }
th, td { border: 1px solid #666; padding: 2pt 4pt; vertical-align: top; font-size: 9pt; }
th { background: #e6e6e6; text-align: left; }
.cover td:first-child { width: 28%; font-weight: bold; background: #f3f3f3; }
.small { font-size: 9pt; color: #333; }
.mono { font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; font-size: 9pt; }
pre { font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; font-size: 8.5pt; border: 1px solid #999; padding: 6pt; background: #fafafa; white-space: pre-wrap; }
.pb { page-break-before: always; }
.note { border-left: 3px solid #1a3d8f; padding-left: 8pt; color: #1a3d8f; }
"""

def esc(s):
    return _html.escape(str(s), quote=False)

def table(headers, rows, cls=None, widths=None):
    out = [f'<table width="100%" border="1" cellspacing="0" cellpadding="3"{" class=\"" + cls + "\"" if cls else ""}>']
    def w(i):
        return f' width="{widths[i]}"' if widths and i < len(widths) else ""
    if headers:
        out.append("<tr>" + "".join(f"<th{w(i)}>{esc(h)}</th>" for i, h in enumerate(headers)) + "</tr>")
    for n, r in enumerate(rows):
        first = (n == 0 and not headers)
        out.append("<tr>" + "".join(f"<td{w(i) if first else ''}>{c if isinstance(c, Raw) else esc(c)}</td>" for i, c in enumerate(r)) + "</tr>")
    out.append("</table>")
    return "\n".join(out)

class Raw(str):
    """HTML that must not be escaped."""

def bullets(items):
    return "<ul>" + "".join(f"<li>{i if isinstance(i, Raw) else esc(i)}</li>" for i in items) + "</ul>"

def p(text):
    return f"<p>{text if isinstance(text, Raw) else esc(text)}</p>"

def cover(doc_name, version, extra_rows=(), date=DATE):
    rows = [("Project", PROJECT), ("Document", doc_name), ("Version", version)]
    rows += list(extra_rows)
    rows += [("Date", date), ("Team number", TEAM), ("Member 1", MEMBER1), ("Member 2", MEMBER2), ("Repository", REPO)]
    return "<h2>Cover</h2>" + table(["Field", "Value"], rows, cls="cover", widths=["28%", "72%"])

def revision_history(rows):
    return "<h2>Revision History</h2>" + table(["Version", "Date", "Author(s)", "Summary of changes"], rows, widths=["10%", "12%", "18%", "60%"])

def ai_declaration(used_for, extra_rows=()):
    rows = [("Claude Code (Anthropic, model Claude Fable 5.1), used by member 1 in VS Code", used_for,
             "Every sentence was compared with the assignment text and the templates; the Java code was compiled and run "
             "(javac -d out src/*.java, java -cp out Main); the class diagram was compared with src/ by the script "
             "tools/diagrams/check_consistency.py; the flowchart was checked against the 11 required elements. "
             "Member 2 review: pending (member 2 details not yet added).")]
    rows += list(extra_rows)
    return "<h2>AI-Use Declaration</h2>" + table(["Tool", "Used for", "How we checked the result"], rows, widths=["24%", "36%", "40%"])

def page(title, body):
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{esc(title)}</title><style>{CSS}</style></head><body>{body}</body></html>"

def html_to_pdf(html_text, pdf_path, appendix_images=()):
    """Writes the HTML, converts it with LibreOffice and appends A4-landscape pages for the given images."""
    pdf_path = os.path.join(ROOT, pdf_path)
    os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
    work = tempfile.mkdtemp(prefix="docbuild-")
    src = os.path.join(work, "doc.html")
    with open(src, "w", encoding="utf-8") as f:
        f.write(html_text)
    # images referenced from the html (registered by img()): copy them next to it with a DPI
    # value that makes LibreOffice show them at the requested width (it ignores the width attribute)
    for full, width_cm in dict(IMAGES).items():
        shutil.copy(os.path.join(ROOT, full), os.path.join(work, os.path.basename(full)))
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf:writer_pdf_Export", "--outdir", work, src],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    main_pdf = os.path.join(work, "doc.pdf")
    parts = [main_pdf]
    for i, img in enumerate(appendix_images):
        parts.append(_landscape_page(os.path.join(ROOT, img), os.path.join(work, f"app{i}.pdf")))
    if len(parts) == 1:
        shutil.copy(main_pdf, pdf_path)
    else:
        subprocess.run(["pdfunite", *parts, pdf_path], check=True)
    shutil.rmtree(work, ignore_errors=True)
    return pdf_path

def _find_images(html_text):
    import re
    return re.findall(r"<img[^>]+src='([^']+)'", html_text) + re.findall(r'<img[^>]+src="([^"]+)"', html_text)

def _landscape_page(png, out_pdf):
    """One A4 landscape page (300 dpi) with the image fitted inside a small margin."""
    W, H, m = 3508, 2480, 70
    im = Image.open(png).convert("RGB")
    scale = min((W - 2 * m) / im.width, (H - 2 * m) / im.height)
    im2 = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    page_img = Image.new("RGB", (W, H), "white")
    page_img.paste(im2, ((W - im2.width) // 2, (H - im2.height) // 2))
    page_img.save(out_pdf, "PDF", resolution=300.0)
    return out_pdf

IMAGES = []

def img(path, width_cm=16.5):
    """Inline image reference (repo-relative path), shown width_cm wide; copied next to the HTML before conversion."""
    IMAGES.append((path, width_cm))
    im = Image.open(os.path.join(ROOT, path))
    w = int(width_cm / 2.54 * 96)                      # LibreOffice maps HTML px at 96 dpi
    h = int(w * im.height / im.width)
    return f"<p><img src='{os.path.basename(path)}' width='{w}' height='{h}'></p>"

def git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except subprocess.CalledProcessError:
        return ""

"""Copies docs/guide.md into the program and prints it as docs/guide.pdf.

    python tools/make_manual.py            # needs "pip install markdown playwright" and a Chromium for the PDF
    python tools/make_manual.py --copy     # only the copy, needs nothing

Run it after every change of docs/guide.md. tests/test_help.py fails while the copy is old.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE, COPY, PDF = ROOT / "docs/guide.md", ROOT / "src/molt/data/guide.md", ROOT / "docs/guide.pdf"
STYLE = """
@font-face { font-family: Flex; src: url('%s'); font-weight: 100 900; }
@page { size: A4; margin: 17mm 16mm; }
body { font: 10.4pt/1.42 Flex, 'Noto Sans CJK SC', sans-serif; color: #14171a; }
h1 { font-size: 26pt; margin: 0 0 6pt; } h2 { font-size: 17pt; color: #1d4bb8; margin: 20pt 0 4pt; break-after: avoid; } h3 { font-size: 12.5pt; margin: 14pt 0 4pt; break-after: avoid; }
table { border-collapse: collapse; width: 100%%; margin: 6pt 0; } th, td { text-align: left; vertical-align: top; padding: 4pt 7pt; border-bottom: .6pt solid #cfd4da; } th { background: #eef1f5; }
tr, li { break-inside: avoid; } code { font: 9.2pt 'DejaVu Sans Mono', monospace; background: #eef1f5; padding: 0 2pt; border-radius: 2pt; } a { color: inherit; text-decoration: none; }
"""

shutil.copyfile(SOURCE, COPY)
print("Copied to %s" % COPY.relative_to(ROOT))
if "--copy" not in sys.argv:
    import markdown
    from playwright.sync_api import sync_playwright
    font = next((ROOT / "src/molt/gui/fonts").glob("*Flex*"))
    html = "<!doctype html><meta charset=utf-8><style>%s</style>%s" % (STYLE % font.as_uri(), markdown.markdown(SOURCE.read_text(encoding="utf-8"), extensions=["tables"]))
    page_file = ROOT / "build/guide.html"
    page_file.parent.mkdir(exist_ok=True)
    page_file.write_text(re.sub(r'href="[a-z-]+\.md"', "", html), encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page()
        page.goto(page_file.as_uri())
        page.evaluate("document.fonts.ready")
        page.pdf(path=str(PDF), prefer_css_page_size=True, print_background=True, display_header_footer=True, header_template="<span></span>",
                 footer_template="<div style='font-size:8px;width:100%;text-align:center;color:#666'><span class='pageNumber'></span> / <span class='totalPages'></span></div>")
        b.close()
    print("Printed %s" % PDF.relative_to(ROOT))

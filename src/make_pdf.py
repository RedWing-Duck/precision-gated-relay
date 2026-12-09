"""Render RESULTS.md to RESULTS.pdf, with the referenced figures shown inline.

Requires the `markdown` and `playwright` packages and a Chromium build
(python -m src.make_pdf).
"""
from __future__ import annotations

import base64
import os
import re
from pathlib import Path

import markdown

from . import common

CSS = """
@page { size: A4; margin: 16mm 14mm 16mm 14mm; }
body { font-family: "DejaVu Sans", "Helvetica", sans-serif; font-size: 9.5pt; line-height: 1.45;
       color: #0b0b0b; background: #ffffff; }
h1 { font-size: 20pt; margin: 0 0 6pt; }
h2 { font-size: 14pt; margin: 18pt 0 6pt; padding-bottom: 3pt; border-bottom: 1px solid #d9d8d4;
     break-after: avoid; }
h3 { font-size: 11.5pt; margin: 14pt 0 4pt; break-after: avoid; }
p { margin: 5pt 0; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 7.6pt; }
th, td { border-bottom: 1px solid #e4e3df; padding: 2.5pt 4pt; text-align: left; vertical-align: top; }
th { background: #f3f2ee; font-weight: 600; }
tr { break-inside: avoid; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8.5pt; background: #f3f2ee; padding: 0 2pt;
       border-radius: 2px; }
pre { background: #f3f2ee; padding: 6pt 8pt; border-radius: 3px; font-size: 8.5pt; white-space: pre-wrap; }
pre code { background: none; padding: 0; }
figure { margin: 8pt 0 12pt; break-inside: avoid; text-align: center; }
figure img { max-width: 100%; }
figcaption { font-size: 8pt; color: #52514e; margin-top: 2pt; }
strong { font-weight: 700; }
"""


def _figure_html(name: str) -> str:
    png = common.FIG_DIR / f"{name}.png"
    if not png.exists():
        return ""
    data = base64.b64encode(png.read_bytes()).decode()
    return (f'<figure><img src="data:image/png;base64,{data}" alt="{name}">'
            f"<figcaption>figures/{name}.png</figcaption></figure>")


def build_html(md_text: str) -> str:
    html = markdown.markdown(md_text, extensions=["tables", "fenced_code"])
    # After any paragraph that mentions figures, insert those figures inline.
    def add_figures(m):
        para = m.group(0)
        names = re.findall(r"<code>figures/([\w]+)</code>", para)
        return para + "".join(_figure_html(n) for n in dict.fromkeys(names))
    html = re.sub(r"<p>.*?</p>", add_figures, html, flags=re.S)
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{html}</body></html>"


def main():
    from playwright.sync_api import sync_playwright

    md_text = (common.ROOT / "RESULTS.md").read_text()
    html_path = common.RES_DIR / "RESULTS.html"
    html_path.write_text(build_html(md_text))
    out = common.ROOT / "RESULTS.pdf"
    with sync_playwright() as p:
        # Prefer a preinstalled Chromium when Playwright's bundled build is absent.
        exe = os.environ.get("CHROMIUM_PATH", "/opt/pw-browsers/chromium")
        browser = p.chromium.launch(executable_path=exe if Path(exe).exists() else None)
        page = browser.new_page()
        page.goto(html_path.as_uri())
        page.pdf(path=str(out), format="A4", print_background=True, prefer_css_page_size=True,
                 display_header_footer=True, header_template="<span></span>",
                 footer_template="<div style='font-size:7pt;color:#52514e;width:100%;text-align:center'>"
                                 "Precision-Gated Relay: Results · page <span class='pageNumber'></span> of "
                                 "<span class='totalPages'></span></div>")
        browser.close()
    html_path.unlink()
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

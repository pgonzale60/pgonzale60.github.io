#!/usr/bin/env python3
"""
Lightweight CV generator: Markdown (limited) -> styled HTML.

Supported Markdown features for this CV:
- Headings: #, ##, ###
- Horizontal rule: --- on its own line
- Unordered lists: lines starting with "- "
- Ordered lists: lines starting with "1. "
- Bold: **text**
- Bold italic: ***text***
- Italic: *text*
- Manual line breaks: two spaces at end of line become <br>

Outputs: assets/cv.html using css/cv.css for styling & print.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MD_PATH = ROOT / "assets" / "cv.md"
HTML_PATH = ROOT / "assets" / "cv.html"
CSS_PATH = ROOT / "css" / "cv.css"


def md_inline_format(text: str) -> str:
    # Escape HTML special chars first
    text = (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

    # Manual line breaks: two spaces at EOL -> <br>
    text = re.sub(r"\s{2,}$", "<br>", text)

    # Markdown links [text](url)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', text)

    # Bold italic ***...***
    text = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", text)
    # Bold **...**
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    # Italic *...* (avoid matching bold which is already replaced)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)
    # Inline code `...` (avoid matching triple backticks here)
    text = re.sub(r"(?<!`)`([^`]+?)`(?!`)", r"<code>\1</code>", text)
    # Note: We intentionally don't auto-link raw URLs to avoid
    # interfering with Markdown links; use explicit [text](url) in md.
    return text


def md_to_html(md: str) -> str:
    lines = md.splitlines()
    html_lines: list[str] = []
    list_tag = ""  # "ul" or "ol" while a list is open
    para_buf: list[str] = []

    def flush_paragraph():
        nonlocal para_buf
        if para_buf:
            # Join paragraph lines with space (respect explicit <br> already inserted)
            joined = " ".join(para_buf).strip()
            if joined:
                html_lines.append(f"<p>{joined}</p>")
        para_buf = []

    def close_list():
        nonlocal list_tag
        if list_tag:
            html_lines.append(f"</{list_tag}>")
            list_tag = ""

    in_code_block = False
    code_buf: list[str] = []

    for raw in lines:
        line = raw.rstrip("\n")
        # Fenced code blocks using ```
        if line.strip().startswith("```"):
            if not in_code_block:
                flush_paragraph()
                close_list()
                in_code_block = True
                code_buf = []
            else:
                # close block
                in_code_block = False
                code_html = "\n".join(code_buf)
                code_html = (
                    code_html.replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                )
                html_lines.append(f"<pre><code>{code_html}\n</code></pre>")
                code_buf = []
            continue

        if in_code_block:
            code_buf.append(line)
            continue
        # Horizontal rule
        if re.fullmatch(r"\s*-{3,}\s*", line):
            flush_paragraph()
            close_list()
            html_lines.append("<hr>")
            continue

        # Headings
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            flush_paragraph()
            close_list()
            level = len(m.group(1))
            content = md_inline_format(m.group(2).strip())
            html_lines.append(f"<h{level}>{content}</h{level}>")
            continue

        # List item
        m = re.match(r"^\s*(-|\d+\.)\s+(.*)$", line)
        if m:
            flush_paragraph()
            tag = "ul" if m.group(1) == "-" else "ol"
            if list_tag != tag:
                close_list()
                html_lines.append(f"<{tag}>")
                list_tag = tag
            content = md_inline_format(m.group(2).strip())
            html_lines.append(f"  <li>{content}</li>")
            continue

        # Blank line => paragraph break
        if not line.strip():
            flush_paragraph()
            close_list()
            continue

        # Regular text -> accumulate for paragraph
        close_list()
        para_buf.append(md_inline_format(line))

    # Flush tail
    flush_paragraph()
    close_list()

    body = "\n".join(html_lines)

    # Wrap with minimal, elegant template
    template = f"""<!DOCTYPE html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\">
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
  <title>CV — Pablo González de la Rosa</title>
  <link rel=\"stylesheet\" href=\"../css/cv.css\">
  <meta name=\"description\" content=\"Curriculum Vitae of Pablo González de la Rosa\">
</head>
<body>
  <main class=\"cv\">
    {body}
  </main>
</body>
</html>"""
    return template


def main() -> None:
    if not MD_PATH.exists():
        raise SystemExit(f"Markdown not found: {MD_PATH}")

    md = MD_PATH.read_text(encoding="utf-8")
    html = md_to_html(md)
    HTML_PATH.write_text(html, encoding="utf-8")
    print(f"Wrote {HTML_PATH.relative_to(ROOT)}")
    if not CSS_PATH.exists():
        print(f"Note: stylesheet missing at {CSS_PATH.relative_to(ROOT)} — add css/cv.css for styling.")


if __name__ == "__main__":
    main()

# app/renderer.py

from __future__ import annotations

from pathlib import Path

import markdown
from weasyprint import HTML

from app.config import config


def markdown_to_html(md_text: str) -> str:
    body = markdown.markdown(md_text, extensions=["tables", "fenced_code"])

    return f"""
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{
                font-family: Arial, "Noto Sans CJK SC", sans-serif;
                padding: 32px;
                line-height: 1.7;
                color: #111;
            }}
            h1, h2, h3 {{
                color: #111;
                margin-top: 24px;
            }}
            ul {{
                margin-left: 20px;
            }}
            li {{
                margin-bottom: 6px;
            }}
            strong {{
                font-weight: bold;
            }}
            code {{
                background: #f5f5f5;
                padding: 2px 4px;
            }}
        </style>
    </head>
    <body>
        {body}
    </body>
    </html>
    """


def save_markdown(md_text: str, filename: str) -> Path:
    path = config.OUTPUT_DIR / filename
    path.write_text(md_text, encoding="utf-8")
    return path


def save_pdf_from_markdown(md_text: str, filename: str) -> Path:
    html = markdown_to_html(md_text)
    pdf_path = config.OUTPUT_DIR / filename
    HTML(string=html).write_pdf(str(pdf_path))
    return pdf_path


def render_outputs(md_text: str) -> tuple[Path, Path]:
    date_str = config.run_date_str

    md_filename = f"weekly_news_{date_str}.md"
    pdf_filename = f"weekly_news_{date_str}.pdf"

    md_path = save_markdown(md_text, md_filename)
    pdf_path = save_pdf_from_markdown(md_text, pdf_filename)

    print(f"[INFO] Markdown saved: {md_path}")
    print(f"[INFO] PDF saved: {pdf_path}")

    return md_path, pdf_path
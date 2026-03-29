# app/main.py

from __future__ import annotations

import json
import sys
from pathlib import Path

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.collector import collect_news
from app.editor import generate_report_markdown
from app.renderer import render_outputs
from app.config import config
from app.schemas import NewsItem


def save_raw(items: list[NewsItem]) -> Path:
    path = config.RAW_DIR / f"{config.run_date_str}_raw.json"
    data = [item.model_dump(mode="json") for item in items]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[INFO] Raw data saved: {path}")
    return path


def save_processed(items: list[NewsItem]) -> Path:
    path = config.PROCESSED_DIR / f"{config.run_date_str}_processed.json"
    data = [item.model_dump(mode="json") for item in items]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[INFO] Processed data saved: {path}")
    return path


def run_pipeline():
    print("[INFO] Starting weekly news pipeline...")

    # Step 1: collect
    items = collect_news()
    print(f"[INFO] Collected {len(items)} items")

    if not items:
        print("[WARN] No news items collected, aborting.")
        return

    save_raw(items)

    # Step 2: generate report
    markdown = generate_report_markdown(items)

    # Step 3: render outputs
    md_path, pdf_path = render_outputs(markdown)

    # Step 4: save processed
    save_processed(items)

    print("[INFO] Pipeline completed successfully.")
    print(f"[INFO] Output: {pdf_path}")


if __name__ == "__main__":
    run_pipeline()

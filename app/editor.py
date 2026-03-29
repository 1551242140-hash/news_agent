from __future__ import annotations

import json
from collections import defaultdict
from datetime import date
from typing import Dict, List

from openai import OpenAI

from app.config import config
from app.prompts import build_editor_prompt
from app.schemas import NewsItem


class ReportEditor:
    def __init__(self) -> None:
        if not config.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY 未配置，请先在 .env 中设置。")

        self.client = OpenAI(api_key=config.OPENAI_API_KEY)

    def sort_items(self, items: List[NewsItem]) -> List[NewsItem]:
        return sorted(
            items,
            key=lambda x: (
                x.region,
                x.topic,
                -x.importance_score,
                x.published_at,
                x.headline,
            ),
        )

    def dedupe_items(self, items: List[NewsItem]) -> List[NewsItem]:
        seen = set()
        deduped: List[NewsItem] = []

        for item in items:
            key = (
                item.region.strip(),
                item.topic.strip(),
                item.headline.strip().lower(),
                str(item.source_url).strip().lower(),
            )
            if key not in seen:
                seen.add(key)
                deduped.append(item)

        return deduped

    def group_items(self, items: List[NewsItem]) -> Dict[str, Dict[str, List[NewsItem]]]:
        grouped: Dict[str, Dict[str, List[NewsItem]]] = defaultdict(lambda: defaultdict(list))
        for item in items:
            grouped[item.region][item.topic].append(item)

        for region in grouped:
            for topic in grouped[region]:
                grouped[region][topic] = sorted(
                    grouped[region][topic],
                    key=lambda x: (-x.importance_score, x.published_at, x.headline),
                )

        return grouped

    def build_fallback_markdown(
        self,
        items: List[NewsItem],
        report_date: date,
        start_date: date,
        end_date: date,
    ) -> str:
        grouped = self.group_items(items)

        lines: List[str] = []
        lines.append(f"# 国际政治经济周报（{report_date.isoformat()}）")
        lines.append("")
        lines.append(f"统计区间：{start_date.isoformat()} 至 {end_date.isoformat()}")
        lines.append("")
        lines.append("## 本周总览")
        lines.append("")
        top_items = sorted(items, key=lambda x: -x.importance_score)[:6]
        if top_items:
            for item in top_items:
                lines.append(
                    f"- **{item.region} / {item.topic}**：{item.headline}。{item.summary_zh}"
                )
        else:
            lines.append("- 本周暂无可用新闻数据。")
        lines.append("")

        for region in config.REGIONS:
            lines.append(f"## {region}")
            lines.append("")
            for topic in config.TOPICS:
                lines.append(f"### {topic}")
                lines.append("")
                section_items = grouped.get(region, {}).get(topic, [])
                if not section_items:
                    lines.append("- 本节暂无重点新闻。")
                    lines.append("")
                    continue

                for item in section_items:
                    lines.append(f"- **{item.headline}**")
                    lines.append(f"  - 摘要：{item.summary_zh}")
                    if item.why_it_matters:
                        lines.append(f"  - 影响：{item.why_it_matters}")
                    lines.append(
                        f"  - 来源：{item.source_name} | {item.published_at.isoformat()}"
                    )
                    lines.append("")

        lines.append("## 来源清单")
        lines.append("")
        for item in items:
            lines.append(
                f"- {item.source_name} | {item.headline} | {item.published_at.isoformat()} | {item.source_url}"
            )

        lines.append("")
        return "\n".join(lines)

    def generate_markdown(self, items: List[NewsItem]) -> str:
        start_date, end_date = config.date_range
        report_date = end_date

        cleaned_items = self.sort_items(self.dedupe_items(items))
        items_json = json.dumps(
            [item.model_dump(mode="json") for item in cleaned_items],
            ensure_ascii=False,
            indent=2,
        )

        prompt = build_editor_prompt(
            report_date=report_date,
            start_date=start_date,
            end_date=end_date,
            items_json=items_json,
        )

        try:
            response = self.client.responses.create(
                model=config.MODEL_NAME,
                input=prompt,
            )
            markdown = (response.output_text or "").strip()
            if markdown:
                return markdown
        except Exception as e:
            print(f"[ERROR] 周报生成失败，使用 fallback 模式。错误: {e}")

        return self.build_fallback_markdown(
            items=cleaned_items,
            report_date=report_date,
            start_date=start_date,
            end_date=end_date,
        )


def generate_report_markdown(items: List[NewsItem]) -> str:
    editor = ReportEditor()
    return editor.generate_markdown(items)
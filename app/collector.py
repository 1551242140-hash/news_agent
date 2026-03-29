from __future__ import annotations

import json
from typing import Any, List

from openai import OpenAI
from pydantic import ValidationError

from app.config import config
from app.prompts import build_collect_prompt
from app.schemas import NewsItem


NEWS_ITEM_JSON_SCHEMA = {
    "name": "weekly_news_items",
    "schema": {
        "type": "object",
        "properties": {
            "items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "region": {"type": "string"},
                        "topic": {"type": "string"},
                        "country_or_scope": {"type": ["string", "null"]},
                        "headline": {"type": "string"},
                        "summary_zh": {"type": "string"},
                        "why_it_matters": {"type": ["string", "null"]},
                        "source_name": {"type": "string"},
                        "source_url": {"type": "string"},
                        "published_at": {"type": "string"},
                        "importance_score": {"type": "integer"},
                        "confidence": {"type": ["number", "null"]},
                        "entities": {
                            "type": "array",
                            "items": {"type": "string"}
                        },
                        "tags": {
                            "type": "array",
                            "items": {"type": "string"}
                        },
                    },
                    "required": [
                        "region",
                        "topic",
                        "country_or_scope",
                        "headline",
                        "summary_zh",
                        "why_it_matters",
                        "source_name",
                        "source_url",
                        "published_at",
                        "importance_score",
                        "confidence",
                        "entities",
                        "tags",
                    ],
                    "additionalProperties": False,
                },
            }
        },
        "required": ["items"],
        "additionalProperties": False,
    },
}


class NewsCollector:
    """
    负责采集结构化新闻。
    """

    def __init__(self) -> None:
        if not config.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY 未配置，请先在 .env 中设置。")

        self.client = OpenAI(api_key=config.OPENAI_API_KEY)

    def collect_for(self, region: str, topic: str) -> List[NewsItem]:
        """
        采集某个 region + topic 的新闻。
        """
        start_date, end_date = config.date_range
        prompt = build_collect_prompt(
            region=region,
            topic=topic,
            start_date=start_date,
            end_date=end_date,
            max_items=config.MAX_ITEMS_PER_CATEGORY,
        )

        response = self.client.responses.create(
            model=config.MODEL_NAME,
            input=prompt,
            tools=[{"type": "web_search_preview"}],
            text={
                "format": {
                    "type": "json_schema",
                    "name": NEWS_ITEM_JSON_SCHEMA["name"],
                    "schema": NEWS_ITEM_JSON_SCHEMA["schema"],
                    "strict": True,
                }
            },
        )

        raw_text = response.output_text
        data = json.loads(raw_text)

        items: List[NewsItem] = []
        for item in data.get("items", []):
            try:
                news_item = NewsItem.model_validate(item)
                items.append(news_item)
            except ValidationError as e:
                print(f"[WARN] 新闻项校验失败，已跳过: {e}")

        return items

    def collect_all(self) -> List[NewsItem]:
        """
        采集全部地区与主题的新闻。
        """
        all_items: List[NewsItem] = []

        for region in config.REGIONS:
            for topic in config.TOPICS:
                print(f"[INFO] 正在采集: {region} - {topic}")
                try:
                    items = self.collect_for(region, topic)
                    all_items.extend(items)
                    print(f"[INFO] 完成: {region} - {topic}，共 {len(items)} 条")
                except Exception as e:
                    print(f"[ERROR] 采集失败: {region} - {topic}，错误: {e}")

        return all_items


def collect_news() -> List[NewsItem]:
    """
    给 main.py 用的便捷函数。
    """
    collector = NewsCollector()
    return collector.collect_all()

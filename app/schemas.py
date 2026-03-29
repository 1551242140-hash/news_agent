from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field, HttpUrl


class NewsItem(BaseModel):
    """
    单条新闻的结构化表示。
    这是整个项目最核心的数据对象，collector / editor / renderer 都会依赖它。
    """

    region: str = Field(..., description="地区，例如：中国、欧洲、美国")
    topic: str = Field(..., description="主题，例如：政治、经济")
    country_or_scope: Optional[str] = Field(
        default=None,
        description="更具体的国家或范围，例如：中国、欧盟、德国、法国、英国、美国"
    )

    headline: str = Field(..., description="新闻标题")
    summary_zh: str = Field(..., description="中文摘要")
    why_it_matters: Optional[str] = Field(
        default=None,
        description="这条新闻为什么重要"
    )

    source_name: str = Field(..., description="来源名称，例如 Reuters, FT, Xinhua")
    source_url: HttpUrl = Field(..., description="原文链接")
    published_at: date = Field(..., description="发布日期")

    importance_score: int = Field(
        default=5,
        ge=1,
        le=10,
        description="重要性评分，1-10，10最高"
    )
    confidence: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="抽取结果置信度，0-1"
    )

    entities: List[str] = Field(
        default_factory=list,
        description="涉及的关键实体，例如人物、机构、政策"
    )
    tags: List[str] = Field(
        default_factory=list,
        description="标签，例如 通胀、关税、选举、央行"
    )


class ReportSection(BaseModel):
    """
    周报中的一个章节。
    例如：中国-政治，或者 美国-经济。
    """

    region: str = Field(..., description="地区，例如：中国、欧洲、美国")
    topic: str = Field(..., description="主题，例如：政治、经济")
    title: str = Field(..., description="章节标题")
    items: List[NewsItem] = Field(default_factory=list, description="该章节包含的新闻列表")
    summary: Optional[str] = Field(
        default=None,
        description="该章节的导语或小结"
    )


class WeeklyReport(BaseModel):
    """
    整份周报的结构。
    editor 负责生成它，renderer 负责把它输出成 markdown / html / pdf。
    """

    title: str = Field(..., description="周报标题")
    period_start: date = Field(..., description="统计起始日期")
    period_end: date = Field(..., description="统计结束日期")

    overview: str = Field(..., description="本周总览")
    sections: List[ReportSection] = Field(
        default_factory=list,
        description="各地区各主题章节"
    )

    source_list: List[NewsItem] = Field(
        default_factory=list,
        description="来源清单，可用于附录或参考资料"
    )
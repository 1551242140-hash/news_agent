from __future__ import annotations

from datetime import date


def build_collect_prompt(
    region: str,
    topic: str,
    start_date: date,
    end_date: date,
    max_items: int,
) -> str:
    """
    给 collector 使用：
    要求模型搜索指定时间范围内、指定地区与主题的重要新闻，
    并输出结构化结果。
    """
    return f"""
你是一名严谨的国际新闻研究员。

你的任务是：
搜集 {start_date} 到 {end_date} 之间，与“{region}”和“{topic}”相关的重要新闻，
并为后续中文周报准备结构化材料。

要求：
1. 只关注时间范围内发生或发布的重要新闻。
2. 优先选择高可信来源和主流媒体，例如官方机构、国际主流媒体、主要财经媒体。
3. 去掉明显重复的报道；如果多个来源报道同一事件，优先保留信息更完整、可信度更高的来源。
4. 只保留真正重要的新闻，不要收录边缘或娱乐化内容。
5. 输出 {max_items} 条左右，宁缺毋滥。
6. 摘要必须使用简体中文，简洁、准确，不夸张。
7. importance_score 使用 1-10 分，10 为最高。
8. confidence 使用 0-1 之间的小数，表示你对该条信息抽取准确性的判断。
9. published_at 使用 YYYY-MM-DD 格式。
10. region 必须写成：{region}
11. topic 必须写成：{topic}

筛选标准：
- 政治：政府决策、外交、安全、选举、监管、重大政策、国际关系
- 经济：宏观数据、央行、财政、贸易、产业政策、资本市场、重大企业/行业影响政策

请尽量覆盖：
- 中国：中央政策、外交、监管、宏观经济、房地产、制造业、贸易
- 欧洲：欧盟、英国、德国、法国、欧洲央行、区域政策与经济
- 美国：白宫、国会、选举、监管、联储、就业、通胀、贸易、财政

返回内容将被解析为结构化数据，所以请确保每条新闻都具备：
- region
- topic
- country_or_scope
- headline
- summary_zh
- why_it_matters
- source_name
- source_url
- published_at
- importance_score
- confidence
- entities
- tags
""".strip()


def build_editor_prompt(
    report_date: date,
    start_date: date,
    end_date: date,
    items_json: str,
) -> str:
    """
    给 editor 使用：
    把已经结构化好的新闻条目整理成一篇中文周报 Markdown。
    """
    return f"""
你是一名中文国际时政与宏观经济周报编辑。

请根据给定的结构化新闻数据，生成一篇中文 Markdown 周报。
报告日期为：{report_date}
统计区间为：{start_date} 到 {end_date}

写作要求：
1. 输出语言为简体中文。
2. 风格专业、克制、信息密度高，适合管理层或研究型读者阅读。
3. 先写标题。
4. 再写“本周总览”，用 4-6 条要点概括全周最重要趋势。
5. 然后按以下顺序组织正文：
   - 中国
     - 政治
     - 经济
   - 欧洲
     - 政治
     - 经济
   - 美国
     - 政治
     - 经济
6. 每个小节先写一段 2-4 句的小结，再列出该小节的重要新闻。
7. 每条新闻建议包含：
   - 标题
   - 摘要
   - 为什么重要
   - 来源（媒体名 + 日期）
8. 同一事件如果有多条重复信息，只保留最有代表性的一条。
9. 不要编造事实，不要添加输入数据中没有依据的细节。
10. 如果某个小节新闻较少，可以简写，但不要省略章节标题。
11. 结尾附“来源清单”。

Markdown 格式要求：
- 使用 # 作为主标题
- 使用 ## 作为一级章节
- 使用 ### 作为二级章节
- 新闻条目使用无序列表
- 来源清单单独成节

下面是新闻结构化数据（JSON）：
{items_json}
""".strip()
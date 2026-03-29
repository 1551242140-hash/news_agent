# Weekly News Agent

自动采集国际政治/经济新闻，整理为中文 Markdown 周报并导出 PDF。

## 1. 快速开始

1. 安装依赖

```bash
pip install -r requirements.txt
```

2. 准备参数文件

```bash
cp .env.example .env
```

3. 编辑 `.env` 中的参数，至少填写 `OPENAI_API_KEY`

4. 运行

```bash
python run.py
```

## 2. 参数文件说明（.env）

你可以通过 `.env` 快速调节采集与生成行为：

- `OPENAI_API_KEY`：OpenAI API 密钥
- `MODEL_NAME`：使用的模型名称，默认 `gpt-5.4`
- `DAYS_BACK`：回溯天数，默认 `7`
- `MAX_ITEMS_PER_CATEGORY`：每个地区+主题的最大新闻条数，默认 `6`
- `REGIONS`：地区列表，使用英文逗号分隔，例如 `中国,欧洲,美国`
- `TOPICS`：主题列表，使用英文逗号分隔，例如 `政治,经济`

## 3. 输出目录

运行后会在 `data/` 下生成：

- `data/raw/`：原始采集结果
- `data/processed/`：清洗后的结构化数据
- `data/output/`：最终周报（`.md` / `.pdf`）

## 4. 常见问题

- 报错 `OPENAI_API_KEY 未配置`：检查 `.env` 是否存在且已填写密钥
- 报错 `No module named ...`：请确认在项目根目录执行 `python run.py`

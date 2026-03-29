from __future__ import annotations

import os
from datetime import date, timedelta
from pathlib import Path
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


def _parse_csv_env(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass
class Config:
    """
    全局配置对象
    """

    # ========= OpenAI =========
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "gpt-5.4")

    # ========= 时间范围 =========
    DAYS_BACK: int = int(os.getenv("DAYS_BACK", 7))

    # ========= 路径 =========
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATA_DIR: Path = BASE_DIR / "data"

    RAW_DIR: Path = DATA_DIR / "raw"
    PROCESSED_DIR: Path = DATA_DIR / "processed"
    OUTPUT_DIR: Path = DATA_DIR / "output"

    TEMPLATE_DIR: Path = BASE_DIR / "templates"

    # ========= 内容范围 =========
    REGIONS: list[str] = None
    TOPICS: list[str] = None

    # ========= 限制 =========
    MAX_ITEMS_PER_CATEGORY: int = int(os.getenv("MAX_ITEMS_PER_CATEGORY", 6))

    def __post_init__(self):
        """
        初始化默认值 + 创建目录
        """

        if self.REGIONS is None:
            self.REGIONS = _parse_csv_env(os.getenv("REGIONS", "")) or ["中国", "欧洲", "美国"]

        if self.TOPICS is None:
            self.TOPICS = _parse_csv_env(os.getenv("TOPICS", "")) or ["政治", "经济"]

        self._ensure_dirs()

    # =========================

    def _ensure_dirs(self):
        """
        确保所有目录存在
        """
        for path in [
            self.DATA_DIR,
            self.RAW_DIR,
            self.PROCESSED_DIR,
            self.OUTPUT_DIR,
        ]:
            path.mkdir(parents=True, exist_ok=True)

    # =========================

    @property
    def date_range(self) -> tuple[date, date]:
        """
        返回时间范围（过去 N 天）
        """
        end = date.today()
        start = end - timedelta(days=self.DAYS_BACK)
        return start, end

    @property
    def run_date_str(self) -> str:
        """
        当前运行日期（用于文件命名）
        """
        return date.today().isoformat()

config = Config()

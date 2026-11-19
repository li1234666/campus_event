"""CampusEvent 应用配置。"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.environ.get("CAMPUS_EVENT_DATA_DIR", str(BASE_DIR / "data")))


class Config:
    """默认配置，可通过环境变量覆盖。"""

    SECRET_KEY = os.environ.get("SECRET_KEY", "campus-event-dev-secret")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///" + (DATA_DIR / "campus_event.db").as_posix(),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # 站内通知、审核等业务动作统一使用本地时间（演示环境为单时区）
    BUSINESS_TIMEZONE = "Asia/Shanghai"

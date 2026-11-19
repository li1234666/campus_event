"""开发服务器启动入口：python run.py"""
import os

from app import create_app
from app.extensions import db

app = create_app()


def _ensure_database() -> None:
    """首次运行时自动建表，避免 README 之外多一步手工操作。"""
    with app.app_context():
        db.create_all()


if __name__ == "__main__":
    _ensure_database()
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )

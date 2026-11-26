"""CampusEvent 应用工厂。"""
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template

from .config import Config
from .domain.enums import POLICY_LABELS, STATUS_LABELS
from .extensions import db
from .models import Message
from .security import current_account
from .services import create_event_bus


def _ensure_sqlite_directory(uri: str) -> None:
    """SQLite 不会自动创建父目录，首次启动时补齐 data/。"""
    prefix = "sqlite:///"
    if not uri.startswith(prefix) or ":memory:" in uri:
        return
    database_path = Path(uri[len(prefix):])
    database_path.parent.mkdir(parents=True, exist_ok=True)


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if config:
        app.config.update(config)

    _ensure_sqlite_directory(app.config["SQLALCHEMY_DATABASE_URI"])

    db.init_app(app)
    app.extensions["event_bus"] = create_event_bus()

    from .views.activities import bp as activities_bp
    from .views.admin import bp as admin_bp
    from .views.auth import bp as auth_bp
    from .views.notifications import bp as notifications_bp
    from .views.registrations import bp as registrations_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(activities_bp)
    app.register_blueprint(registrations_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(admin_bp)

    @app.template_filter("dt")
    def _format_datetime(value):
        return value.strftime("%Y-%m-%d %H:%M") if value else ""

    @app.context_processor
    def inject_globals():
        account = current_account()
        unread = 0
        if account is not None and account.student_id:
            unread = (
                db.session.query(Message)
                .filter_by(student_id=account.student_id, is_read=False)
                .count()
            )
        return {
            "current_account": account,
            "unread_count": unread,
            "STATUS_LABELS": STATUS_LABELS,
            "POLICY_LABELS": POLICY_LABELS,
            "now": datetime.now(),
        }

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("error.html", code=403, message="没有权限执行该操作"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, message="页面或活动不存在"), 404

    return app

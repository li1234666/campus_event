"""管理员查看模拟邮件发送记录。"""
from flask import Blueprint, render_template

from ..models import EmailLog
from ..security import admin_required

bp = Blueprint("admin", __name__)


@bp.get("/admin/emails")
@admin_required
def emails():
    logs = (
        EmailLog.query.order_by(EmailLog.created_at.desc(), EmailLog.id.desc())
        .limit(200)
        .all()
    )
    return render_template("admin/emails.html", logs=logs)

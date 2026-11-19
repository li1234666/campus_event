"""站内消息列表与已读操作。"""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import Message
from ..security import current_account, login_required, student_required

bp = Blueprint("notifications", __name__)


@bp.get("/notifications")
@student_required
def list_messages():
    account = current_account()
    messages = (
        db.session.query(Message)
        .filter(Message.student_id == account.student_id)
        .order_by(Message.created_at.desc(), Message.id.desc())
        .all()
    )
    return render_template("notifications/list.html", messages=messages)


@bp.post("/notifications/<int:message_id>/read")
@student_required
def mark_read(message_id: int):
    message = db.session.get(Message, message_id)
    if message is None or message.student_id != current_account().student_id:
        abort(404)
    message.is_read = True
    db.session.commit()
    return redirect(url_for("notifications.list_messages"))


@bp.post("/notifications/read-all")
@student_required
def mark_all_read():
    db.session.query(Message).filter(
        Message.student_id == current_account().student_id,
        Message.is_read.is_(False),
    ).update({"is_read": True}, synchronize_session=False)
    db.session.commit()
    flash("全部消息已标记为已读", "success")
    return redirect(url_for("notifications.list_messages"))

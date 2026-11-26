"""CR-02：邮件通知观察者。

订阅“报名通过 / 审核通过 / 拒绝”事件，在站内消息之外写一条模拟邮件记录。
邮件失败只记录 EmailLog(status=failed)，不抛异常、不影响已提交的报名。
"""
import logging

from sqlalchemy import select

from ..domain.enums import RegistrationStatus
from ..domain.events import (
    RegistrationApproved,
    RegistrationRejected,
    RegistrationSubmitted,
)
from ..extensions import db
from ..models import Activity, EmailLog, Student

logger = logging.getLogger(__name__)


def _should_notify(event) -> bool:
    if isinstance(event, RegistrationSubmitted):
        return event.status == RegistrationStatus.APPROVED
    if isinstance(event, (RegistrationApproved, RegistrationRejected)):
        return True
    return False


def _build_email(event) -> tuple[str, str, str] | None:
    student = db.session.get(Student, event.student_id)
    activity = db.session.get(Activity, event.activity_id)
    if student is None or activity is None:
        return None

    recipient = f"{student.student_no}@campus.edu.cn"
    when_where = (
        f"时间：{activity.start_at.strftime('%Y-%m-%d %H:%M')}，"
        f"地点：{activity.location}"
    )

    if isinstance(event, RegistrationSubmitted):
        subject = f"报名成功通知：《{activity.title}》"
        content = f"{student.name}同学，你报名的《{activity.title}》已报名成功。{when_where}"
    elif isinstance(event, RegistrationApproved):
        subject = f"报名审核通过通知：《{activity.title}》"
        content = f"{student.name}同学，你报名的《{activity.title}》已通过审核。{when_where}"
    else:
        subject = f"报名未通过通知：《{activity.title}》"
        content = f"{student.name}同学，很遗憾，你报名的《{activity.title}》未通过审核。{when_where}"
    return recipient, subject, content


class EmailNotificationObserver:
    def __init__(self, sender):
        self._sender = sender

    def handle(self, event) -> None:
        if not _should_notify(event):
            return

        dedup_key = f"email:{event.event_name}:{event.registration_id}"
        exists = db.session.execute(
            select(EmailLog.id).where(EmailLog.dedup_key == dedup_key)
        ).first()
        if exists:
            return

        payload = _build_email(event)
        if payload is None:
            return
        recipient, subject, content = payload

        try:
            self._sender.send(
                recipient=recipient,
                subject=subject,
                content=content,
                dedup_key=dedup_key,
            )
        except Exception as exc:  # 邮件失败不影响报名，只留痕
            db.session.rollback()
            logger.exception("模拟邮件发送失败: %s", exc)
            db.session.add(
                EmailLog(
                    recipient=recipient,
                    subject=subject,
                    content=content,
                    status="failed",
                    error=str(exc)[:500],
                    dedup_key=dedup_key,
                )
            )
            db.session.commit()

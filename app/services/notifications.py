"""站内通知订阅者（观察者模式中的 ConcreteObserver）。

通知文案只依赖事件载荷与活动信息，报名业务不需要知道消息如何写入。
"""
from sqlalchemy import select

from ..domain.enums import RegistrationStatus
from ..domain.events import (
    RegistrationApproved,
    RegistrationCancelled,
    RegistrationRejected,
    RegistrationSubmitted,
)
from ..extensions import db
from ..models import Activity, Message


def _activity_title(activity_id: int) -> str:
    activity = db.session.get(Activity, activity_id)
    return activity.title if activity else "活动"


def build_notification(event) -> tuple[str, str] | None:
    """根据事件生成 (消息正文, 去重键)。返回 None 表示无需通知。"""
    title = _activity_title(event.activity_id)
    dedup_key = f"msg:{event.event_name}:{event.registration_id}"

    if isinstance(event, RegistrationSubmitted):
        if event.status == RegistrationStatus.APPROVED:
            content = f"你报名的活动《{title}》已报名成功。"
        else:
            content = f"你报名的活动《{title}》申请已提交，请等待管理员审核。"
    elif isinstance(event, RegistrationApproved):
        content = f"你报名的活动《{title}》已通过审核。"
    elif isinstance(event, RegistrationRejected):
        content = f"很遗憾，你报名的活动《{title}》未通过审核。"
    elif isinstance(event, RegistrationCancelled):
        content = f"你已取消活动《{title}》的报名。"
    else:  # pragma: no cover - 未知事件不通知
        return None
    return content, dedup_key


def notification_observer(event) -> None:
    """写入站内消息；dedup_key 唯一约束保证同一事件只通知一次。"""
    payload = build_notification(event)
    if payload is None:
        return
    content, dedup_key = payload

    exists = db.session.execute(
        select(Message.id).where(Message.dedup_key == dedup_key)
    ).first()
    if exists:
        return

    db.session.add(
        Message(
            student_id=event.student_id,
            activity_id=event.activity_id,
            content=content,
            dedup_key=dedup_key,
        )
    )
    db.session.commit()

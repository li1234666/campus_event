"""业务服务层：活动管理、报名流程、通知订阅与统计。"""
import logging

from flask import current_app

from ..domain.events import (
    EventBus,
    RegistrationApproved,
    RegistrationCancelled,
    RegistrationRejected,
    RegistrationSubmitted,
)
from ..extensions import db
from ..models import EventFailure
from .email import MockEmailSender
from .email_observer import EmailNotificationObserver
from .notifications import notification_observer

logger = logging.getLogger(__name__)


def create_event_bus() -> EventBus:
    """创建事件总线并注册订阅者（应用工厂调用一次）。"""
    bus = EventBus()
    bus.subscribe(RegistrationSubmitted, notification_observer)
    bus.subscribe(RegistrationApproved, notification_observer)
    bus.subscribe(RegistrationRejected, notification_observer)
    bus.subscribe(RegistrationCancelled, notification_observer)

    email_observer = EmailNotificationObserver(MockEmailSender())
    bus.subscribe(RegistrationSubmitted, email_observer.handle)
    bus.subscribe(RegistrationApproved, email_observer.handle)
    bus.subscribe(RegistrationRejected, email_observer.handle)

    bus.error_handler = record_event_failure
    return bus


def get_bus() -> EventBus:
    return current_app.extensions["event_bus"]


def record_event_failure(event, exc) -> None:
    """通知等订阅者失败时回滚其部分写入，并把失败原因留痕。"""
    try:
        db.session.rollback()
        db.session.add(
            EventFailure(
                event_name=event.event_name,
                registration_id=getattr(event, "registration_id", None),
                error=str(exc)[:500],
            )
        )
        db.session.commit()
    except Exception:  # pragma: no cover - 兜底日志
        db.session.rollback()
        logger.exception("记录事件失败信息时再次异常")

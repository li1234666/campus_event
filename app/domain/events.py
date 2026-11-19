"""领域事件与事件总线（观察者模式的载体）。

业务服务在事务提交后发布事件，订阅者各自处理通知、候补递补等副作用，
从而把“报名业务”与“通知机制”解耦。
"""
import logging
from collections import defaultdict
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RegistrationEvent:
    """报名相关事件的公共载荷。"""

    registration_id: int
    activity_id: int
    student_id: int
    status: str

    @property
    def event_name(self) -> str:
        return type(self).__name__


class RegistrationSubmitted(RegistrationEvent):
    """报名提交（直接通过 / 待审核）。"""


class RegistrationApproved(RegistrationEvent):
    """报名被批准（管理员批准）。"""


class RegistrationRejected(RegistrationEvent):
    """报名被拒绝。"""


class RegistrationCancelled(RegistrationEvent):
    """学生取消报名。"""


class EventBus:
    """同步事件总线：按事件类型注册订阅者，依次调用。"""

    def __init__(self):
        self._handlers = defaultdict(list)
        self.error_handler = None

    def subscribe(self, event_type, handler):
        self._handlers[event_type].append(handler)
        return handler

    def publish(self, event):
        for handler in list(self._handlers[type(event)]):
            try:
                handler(event)
            except Exception as exc:  # 单个订阅者失败不影响其他订阅者
                logger.exception("事件处理失败: %s -> %s", event.event_name, exc)
                if self.error_handler is not None:
                    self.error_handler(event, exc)

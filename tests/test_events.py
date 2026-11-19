"""事件总线与通知观察者测试：去重、失败留痕、订阅解耦。"""
from app.domain.events import RegistrationApproved, RegistrationRejected
from app.extensions import db
from app.models import EventFailure, Message, Registration
from app.services import get_bus

from .helpers import create_activity, login


def _register(client, app, activity_id, student_no="s2024001"):
    login(client, student_no)
    client.post(f"/activities/{activity_id}/register", follow_redirects=True)
    with app.app_context():
        return (
            Registration.query.filter_by(activity_id=activity_id)
            .order_by(Registration.id.desc())
            .first()
        )


def test_notification_is_deduplicated_by_event_key(client, app):
    activity_id = create_activity(app, title="去重校验", capacity=5)
    registration = _register(client, app, activity_id)
    event = RegistrationApproved(
        registration_id=registration.id,
        activity_id=activity_id,
        student_id=registration.student_id,
        status="approved",
    )
    with app.app_context():
        bus = get_bus()
        bus.publish(event)
        bus.publish(event)
        count = Message.query.filter(
            Message.dedup_key == f"msg:RegistrationApproved:{registration.id}"
        ).count()
        assert count == 1


def test_event_handler_failure_is_recorded(client, app):
    activity_id = create_activity(app, title="失败留痕", capacity=5)
    registration = _register(client, app, activity_id)

    def broken_handler(_event):
        raise RuntimeError("通知服务不可用")

    with app.app_context():
        bus = get_bus()
        bus.subscribe(RegistrationRejected, broken_handler)
        event = RegistrationRejected(
            registration_id=registration.id,
            activity_id=activity_id,
            student_id=registration.student_id,
            status="rejected",
        )
        bus.publish(event)  # 不应向上抛出异常

        failure = EventFailure.query.one()
        assert failure.event_name == "RegistrationRejected"
        assert "通知服务不可用" in failure.error
        # 通知观察者已先行写入消息，事件总线失败不影响业务数据
        assert (
            Message.query.filter_by(dedup_key=f"msg:RegistrationRejected:{registration.id}").count()
            == 1
        )

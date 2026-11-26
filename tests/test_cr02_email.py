"""CR-02 验收测试：模拟邮件通知。"""
from app.domain.events import RegistrationApproved
from app.extensions import db
from app.models import EmailLog, Message, Registration
from app.services import get_bus

from .helpers import create_activity, login, registration_of


def _direct_activity(app, **kwargs):
    kwargs.setdefault("capacity", 5)
    return create_activity(app, title="邮件测试活动", **kwargs)


def _register(client, activity_id, student_no="s2024001"):
    login(client, student_no)
    return client.post(
        f"/activities/{activity_id}/register", follow_redirects=True
    )


def test_CR2_01_direct_registration_sends_message_and_email(client, app):
    activity_id = _direct_activity(app)
    response = _register(client, activity_id)
    assert "报名成功" in response.get_data(as_text=True)

    with app.app_context():
        assert Message.query.count() == 1
        log = EmailLog.query.one()
        assert log.status == "sent"
        assert log.recipient == "s2024001@campus.edu.cn"
        assert "报名成功" in log.subject
        assert "时间：" in log.content and "地点：" in log.content


def test_CR2_02_approval_and_rejection_send_both_channels(client, app):
    activity_id = create_activity(
        app, title="邮件审核活动", capacity=5, policy_type="review"
    )
    _register(client, activity_id, "s2024001")
    pending = registration_of(app, activity_id, "s2024001")
    with app.app_context():
        # 待审核阶段只发站内消息，不发邮件
        assert Message.query.count() == 1
        assert EmailLog.query.count() == 0

    login(client, "admin")
    client.post(f"/registrations/{pending.id}/approve", follow_redirects=True)
    with app.app_context():
        assert EmailLog.query.filter(EmailLog.subject.contains("审核通过")).count() == 1
        assert registration_of(app, activity_id, "s2024001").status == "approved"

    _register(client, activity_id, "s2024002")
    pending2 = registration_of(app, activity_id, "s2024002")
    login(client, "admin")
    client.post(f"/registrations/{pending2.id}/reject", follow_redirects=True)
    with app.app_context():
        assert EmailLog.query.filter(EmailLog.subject.contains("未通过")).count() == 1
        assert registration_of(app, activity_id, "s2024002").status == "rejected"


def test_CR2_03_email_failure_keeps_registration_and_logs_error(client, app):
    activity_id = _direct_activity(app)
    app.config["EMAIL_SIMULATE_FAILURE"] = True
    response = _register(client, activity_id)
    assert "报名成功" in response.get_data(as_text=True)

    with app.app_context():
        registration = registration_of(app, activity_id, "s2024001")
        assert registration.status == "approved"
        assert Message.query.count() == 1
        log = EmailLog.query.one()
        assert log.status == "failed"
        assert "不可用" in log.error


def test_CR2_04_duplicate_event_sends_only_one_email(client, app):
    activity_id = _direct_activity(app)
    _register(client, activity_id)
    registration = registration_of(app, activity_id, "s2024001")

    with app.app_context():
        event = RegistrationApproved(
            registration_id=registration.id,
            activity_id=activity_id,
            student_id=registration.student_id,
            status="approved",
        )
        bus = get_bus()
        bus.publish(event)
        bus.publish(event)
        count = EmailLog.query.filter(
            EmailLog.dedup_key == f"email:RegistrationApproved:{registration.id}"
        ).count()
        assert count == 1


def test_CR2_admin_email_page_permissions(client, app):
    activity_id = _direct_activity(app)
    _register(client, activity_id)

    login(client, "admin")
    response = client.get("/admin/emails")
    assert response.status_code == 200
    text = response.get_data(as_text=True)
    assert "模拟邮件记录" in text
    assert "s2024001@campus.edu.cn" in text

    login(client, "s2024001")
    assert client.get("/admin/emails").status_code == 403


"""初始版本核心验收用例 C1—C10（对应实验指导书 3.5 节）。"""
from datetime import datetime, timedelta

from app import create_app
from app.extensions import db
from app.models import Activity, Message, Registration

from .helpers import (
    create_activity,
    login,
    messages_of,
    registration_of,
    registrations_of,
)


def _future(days=3):
    return (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M")


def test_C1_admin_creates_direct_activity(client, app):
    login(client, "admin")
    response = client.post(
        "/activities/new",
        data={
            "title": "校园歌手大赛",
            "category": "文艺",
            "start_at": _future(3),
            "location": "大学生活动中心",
            "capacity": "2",
            "policy_type": "direct",
            "description": "校园歌手大赛初赛",
        },
        follow_redirects=True,
    )
    text = response.get_data(as_text=True)
    assert "活动创建成功" in text
    assert "校园歌手大赛" in text
    with app.app_context():
        activity = Activity.query.filter_by(title="校园歌手大赛").one()
        assert activity.capacity == 2
        assert activity.policy_type == "direct"
        assert activity.is_deleted is False


def test_C2_student_registers_direct_activity_auto_approved(client, app):
    activity_id = create_activity(app, title="直接报名活动", capacity=2)
    login(client, "s2024001")
    response = client.post(
        f"/activities/{activity_id}/register", follow_redirects=True
    )
    text = response.get_data(as_text=True)
    assert "报名成功" in text

    registration = registration_of(app, activity_id, "s2024001")
    assert registration.status == "approved"
    messages = messages_of(app, "s2024001")
    assert len(messages) == 1
    assert "报名成功" in messages[0].content
    assert messages[0].activity_id == activity_id


def test_C3_duplicate_registration_rejected(client, app):
    activity_id = create_activity(app, title="重复报名校验", capacity=2)
    login(client, "s2024001")
    client.post(f"/activities/{activity_id}/register", follow_redirects=True)
    response = client.post(
        f"/activities/{activity_id}/register", follow_redirects=True
    )
    assert "请勿重复提交" in response.get_data(as_text=True)
    with app.app_context():
        assert Registration.query.filter_by(activity_id=activity_id).count() == 1


def test_C4_capacity_limit_on_direct_registration(client, app):
    activity_id = create_activity(app, title="容量校验", capacity=2)
    for student in ("s2024001", "s2024002"):
        login(client, student)
        client.post(f"/activities/{activity_id}/register", follow_redirects=True)

    login(client, "s2024003")
    response = client.post(
        f"/activities/{activity_id}/register", follow_redirects=True
    )
    assert "名额已满" in response.get_data(as_text=True)

    registrations = registrations_of(app, activity_id)
    assert [r.status for r in registrations] == ["approved", "approved"]


def test_C5_review_activity_registration_pending(client, app):
    activity_id = create_activity(
        app, title="审核型活动", capacity=3, policy_type="review"
    )
    login(client, "s2024001")
    response = client.post(
        f"/activities/{activity_id}/register", follow_redirects=True
    )
    assert "等待管理员审核" in response.get_data(as_text=True)
    assert registration_of(app, activity_id, "s2024001").status == "pending"


def test_C6_admin_approves_pending_registration(client, app):
    activity_id = create_activity(
        app, title="审核批准", capacity=3, policy_type="review"
    )
    login(client, "s2024001")
    client.post(f"/activities/{activity_id}/register", follow_redirects=True)
    registration = registration_of(app, activity_id, "s2024001")

    login(client, "admin")
    response = client.post(
        f"/registrations/{registration.id}/approve", follow_redirects=True
    )
    assert "已批准该报名" in response.get_data(as_text=True)
    assert registration_of(app, activity_id, "s2024001").status == "approved"

    messages = messages_of(app, "s2024001")
    assert any("通过审核" in message.content for message in messages)


def test_C7_admin_rejects_pending_registration(client, app):
    activity_id = create_activity(
        app, title="审核拒绝", capacity=3, policy_type="review"
    )
    login(client, "s2024002")
    client.post(f"/activities/{activity_id}/register", follow_redirects=True)
    registration = registration_of(app, activity_id, "s2024002")

    login(client, "admin")
    response = client.post(
        f"/registrations/{registration.id}/reject", follow_redirects=True
    )
    assert "已拒绝该报名" in response.get_data(as_text=True)
    assert registration_of(app, activity_id, "s2024002").status == "rejected"
    assert any(
        "未通过审核" in message.content
        for message in messages_of(app, "s2024002")
    )


def test_C8_approve_fails_when_capacity_full(client, app):
    activity_id = create_activity(
        app, title="审批容量冲突", capacity=1, policy_type="review"
    )
    login(client, "s2024001")
    client.post(f"/activities/{activity_id}/register", follow_redirects=True)
    first = registration_of(app, activity_id, "s2024001")
    login(client, "admin")
    client.post(f"/registrations/{first.id}/approve", follow_redirects=True)

    login(client, "s2024002")
    client.post(f"/activities/{activity_id}/register", follow_redirects=True)
    second = registration_of(app, activity_id, "s2024002")

    login(client, "admin")
    response = client.post(
        f"/registrations/{second.id}/approve", follow_redirects=True
    )
    assert "名额已满" in response.get_data(as_text=True)
    assert registration_of(app, activity_id, "s2024002").status == "pending"
    with app.app_context():
        approved = Registration.query.filter_by(
            activity_id=activity_id, status="approved"
        ).count()
        assert approved == 1


def test_C9_cancel_pending_and_approved_registration(client, app):
    review_id = create_activity(
        app, title="取消待审核", capacity=2, policy_type="review"
    )
    direct_id = create_activity(app, title="取消已通过", capacity=2)

    login(client, "s2024001")
    client.post(f"/activities/{review_id}/register", follow_redirects=True)
    pending = registration_of(app, review_id, "s2024001")
    response = client.post(
        f"/registrations/{pending.id}/cancel", follow_redirects=True
    )
    assert "已取消报名" in response.get_data(as_text=True)
    assert registration_of(app, review_id, "s2024001").status == "cancelled"

    client.post(f"/activities/{direct_id}/register", follow_redirects=True)
    approved = registration_of(app, direct_id, "s2024001")
    client.post(f"/registrations/{approved.id}/cancel", follow_redirects=True)
    assert registration_of(app, direct_id, "s2024001").status == "cancelled"

    page = client.get("/my/registrations")
    assert "已取消" in page.get_data(as_text=True)

    with app.app_context():
        activity = db.session.get(Activity, direct_id)
        approved_left = Registration.query.filter_by(
            activity_id=activity.id, status="approved"
        ).count()
        assert activity.capacity - approved_left == 2


def test_C10_data_persists_after_restart(app, client):
    activity_id = create_activity(app, title="持久化活动", capacity=5)
    login(client, "s2024001")
    client.post(f"/activities/{activity_id}/register", follow_redirects=True)
    with app.app_context():
        expected = (
            Activity.query.count(),
            Registration.query.count(),
            Message.query.count(),
        )
        database_uri = app.config["SQLALCHEMY_DATABASE_URI"]

    restarted = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "SQLALCHEMY_DATABASE_URI": database_uri,
        }
    )
    with restarted.app_context():
        actual = (
            Activity.query.count(),
            Registration.query.count(),
            Message.query.count(),
        )
    assert actual == expected
    assert actual[1] == 1

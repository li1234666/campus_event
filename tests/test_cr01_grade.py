"""CR-01 验收测试：年级限定报名。"""
from app.extensions import db
from app.models import Registration

from .helpers import create_activity, login, registration_of


def _register(client, activity_id, student_no):
    login(client, student_no)
    return client.post(
        f"/activities/{activity_id}/register", follow_redirects=True
    )


def _grade_limited_activity(app, **kwargs):
    kwargs.setdefault("title", "年级限定活动")
    kwargs.setdefault("capacity", 10)
    return create_activity(app, policy_type="grade_limited", **kwargs)


def test_CR1_01_grade2_student_can_register(client, app):
    activity_id = _grade_limited_activity(app)
    response = _register(client, activity_id, "s2024001")
    assert "报名成功" in response.get_data(as_text=True)
    assert registration_of(app, activity_id, "s2024001").status == "approved"


def test_CR1_02_grade3_student_can_register(client, app):
    activity_id = _grade_limited_activity(app)
    response = _register(client, activity_id, "s2024002")
    assert "报名成功" in response.get_data(as_text=True)
    assert registration_of(app, activity_id, "s2024002").status == "approved"


def test_CR1_03_grade1_student_is_rejected_with_reason(client, app):
    activity_id = _grade_limited_activity(app)
    response = _register(client, activity_id, "s2024004")
    text = response.get_data(as_text=True)
    assert "仅限大二、大三" in text
    with app.app_context():
        assert Registration.query.filter_by(activity_id=activity_id).count() == 0


def test_CR1_04_grade4_student_is_rejected_with_reason(client, app):
    activity_id = _grade_limited_activity(app)
    response = _register(client, activity_id, "s2024003")
    text = response.get_data(as_text=True)
    assert "仅限大二、大三" in text
    with app.app_context():
        assert Registration.query.filter_by(activity_id=activity_id).count() == 0


def test_CR1_capacity_still_applies(client, app):
    activity_id = _grade_limited_activity(app, capacity=1)
    _register(client, activity_id, "s2024001")
    response = _register(client, activity_id, "s2024002")
    assert "名额已满" in response.get_data(as_text=True)
    with app.app_context():
        approved = Registration.query.filter_by(
            activity_id=activity_id, status="approved"
        ).count()
        assert approved == 1


def test_CR1_duplicate_registration_still_blocked(client, app):
    activity_id = _grade_limited_activity(app)
    _register(client, activity_id, "s2024001")
    response = _register(client, activity_id, "s2024001")
    assert "请勿重复提交" in response.get_data(as_text=True)
    with app.app_context():
        assert Registration.query.filter_by(activity_id=activity_id).count() == 1


def test_CR1_started_activity_still_blocked(client, app):
    activity_id = _grade_limited_activity(app, days=-1)
    response = _register(client, activity_id, "s2024001")
    assert "活动已开始" in response.get_data(as_text=True)
    with app.app_context():
        assert Registration.query.filter_by(activity_id=activity_id).count() == 0


def test_CR1_admin_can_create_grade_limited_activity(client, app):
    from app.models import Activity

    login(client, "admin")
    response = client.post(
        "/activities/new",
        data={
            "title": "年级限定新活动",
            "category": "学术",
            "start_at": "2026-12-30T09:00",
            "location": "信息楼 401",
            "capacity": "20",
            "policy_type": "grade_limited",
            "description": "仅限大二大三",
        },
        follow_redirects=True,
    )
    assert "活动创建成功" in response.get_data(as_text=True)
    with app.app_context():
        activity = Activity.query.filter_by(title="年级限定新活动").one()
        assert activity.policy_type == "grade_limited"


def test_CR1_direct_and_review_behavior_unchanged(client, app):
    direct_id = create_activity(app, title="直接报名不变", capacity=5)
    review_id = create_activity(
        app, title="审核报名不变", capacity=5, policy_type="review"
    )

    response = _register(client, direct_id, "s2024004")  # 大一学生仍可报直接活动
    assert "报名成功" in response.get_data(as_text=True)
    assert registration_of(app, direct_id, "s2024004").status == "approved"

    response = _register(client, review_id, "s2024004")
    assert "等待管理员审核" in response.get_data(as_text=True)
    assert registration_of(app, review_id, "s2024004").status == "pending"

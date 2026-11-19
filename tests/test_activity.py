"""活动管理与表单校验测试。"""
from datetime import datetime, timedelta

from app.extensions import db
from app.models import Activity, Registration

from .helpers import create_activity, login


def _form(**overrides):
    data = {
        "title": "新活动",
        "category": "学术",
        "start_at": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%dT%H:%M"),
        "location": "信息楼 101",
        "capacity": "10",
        "policy_type": "direct",
        "description": "描述",
    }
    data.update(overrides)
    return data


def test_create_activity_requires_title(client, app):
    login(client, "admin")
    response = client.post("/activities/new", data=_form(title="  "), follow_redirects=True)
    assert "活动名称不能为空" in response.get_data(as_text=True)
    with app.app_context():
        assert Activity.query.count() == 0


def test_create_activity_rejects_invalid_capacity(client, app):
    login(client, "admin")
    response = client.post(
        "/activities/new", data=_form(capacity="0"), follow_redirects=True
    )
    assert "人数上限" in response.get_data(as_text=True)
    with app.app_context():
        assert Activity.query.count() == 0


def test_create_activity_rejects_past_start_time(client, app):
    login(client, "admin")
    past = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
    response = client.post(
        "/activities/new", data=_form(start_at=past), follow_redirects=True
    )
    assert "必须晚于当前时间" in response.get_data(as_text=True)
    with app.app_context():
        assert Activity.query.count() == 0


def test_edit_activity_persists(client, app):
    activity_id = create_activity(app, title="待修改活动")
    login(client, "admin")
    response = client.post(
        f"/activities/{activity_id}/edit",
        data=_form(title="修改后的活动", capacity="20"),
        follow_redirects=True,
    )
    assert "活动修改成功" in response.get_data(as_text=True)
    with app.app_context():
        activity = db.session.get(Activity, activity_id)
        assert activity.title == "修改后的活动"
        assert activity.capacity == 20


def test_delete_activity_is_soft_delete(client, app):
    activity_id = create_activity(app, title="待下架活动")
    login(client, "s2024001")
    client.post(f"/activities/{activity_id}/register", follow_redirects=True)

    login(client, "admin")
    response = client.post(
        f"/activities/{activity_id}/delete", follow_redirects=True
    )
    assert "活动已下架" in response.get_data(as_text=True)
    with app.app_context():
        activity = db.session.get(Activity, activity_id)
        assert activity.is_deleted is True
        assert Registration.query.filter_by(activity_id=activity_id).count() == 1

    page = client.get("/activities")
    assert "待下架活动" not in page.get_data(as_text=True)


def test_unknown_activity_returns_404(client, app):
    login(client, "s2024001")
    assert client.get("/activities/99999").status_code == 404

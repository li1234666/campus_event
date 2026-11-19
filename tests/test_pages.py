"""页面访问控制与基本渲染测试。"""
from .helpers import create_activity, login


def test_anonymous_is_redirected_to_login(client):
    response = client.get("/activities")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_student_cannot_access_admin_pages(client, app):
    login(client, "s2024001")
    assert client.get("/activities/new").status_code == 403


def test_student_pages_render(client, app):
    activity_id = create_activity(app, title="页面渲染活动", capacity=3)
    login(client, "s2024001")
    for path in ("/activities", f"/activities/{activity_id}", "/my/registrations", "/notifications"):
        response = client.get(path)
        assert response.status_code == 200, path


def test_admin_dashboard_and_create_page(client, app):
    login(client, "admin")
    assert client.get("/activities").status_code == 200
    assert client.get("/activities/new").status_code == 200
    assert "发布活动" in client.get("/activities").get_data(as_text=True)


def test_admin_cannot_view_student_notifications(client, app):
    login(client, "admin")
    assert client.get("/notifications").status_code == 403

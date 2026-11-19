"""为实验报告生成页面截图（初始版 baseline-v1）。

步骤：
1. 用 Flask 测试客户端登录并抓取页面 HTML（补 <base> 便于加载静态资源）；
2. 启动本地服务后用 Edge/Chrome 无头模式渲染截图。

运行前先启动应用：PORT=5002 python run.py，然后：
    python docs/capture_screenshots.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from app.models import Activity  # noqa: E402

HTML_DIR = ROOT / "docs" / "_html"
SHOT_DIR = ROOT / "docs" / "screenshots"
BASE_URL = "http://127.0.0.1:5002"


def _login(client, username):
    response = client.post(
        "/login", data={"username": username, "password": "123456"}
    )
    assert response.status_code in (302, 303), username


def _save(client, path, filename, logged_in_as=None):
    if logged_in_as:
        client.get("/logout")
        _login(client, logged_in_as)
        client.get("/activities")  # 消费登录成功 flash
    response = client.get(path)
    assert response.status_code == 200, (path, response.status_code)
    html = response.get_data(as_text=True).replace(
        "<head>", f'<head>\n<base href="{BASE_URL}/">', 1
    )
    (HTML_DIR / f"{filename}.html").write_text(html, encoding="utf-8")


def main():
    HTML_DIR.mkdir(parents=True, exist_ok=True)
    SHOT_DIR.mkdir(parents=True, exist_ok=True)

    app = create_app()
    with app.app_context():
        contest = Activity.query.filter_by(title="程序设计竞赛集训").one()
        contest_id = contest.id

    client = app.test_client()
    _save(client, "/login", "01_login")
    _save(client, "/activities", "02_activities_student", logged_in_as="s2024001")
    _save(
        client,
        f"/activities/{contest_id}",
        "03_activity_detail",
        logged_in_as="s2024001",
    )
    _save(
        client,
        f"/activities/{contest_id}",
        "04_admin_approvals",
        logged_in_as="admin",
    )
    _save(client, "/notifications", "05_notifications", logged_in_as="s2024002")
    _save(
        client,
        "/my/registrations",
        "06_my_registrations",
        logged_in_as="s2024002",
    )
    _save(client, "/activities/new", "07_activity_form", logged_in_as="admin")
    print("HTML pages written to", HTML_DIR)


if __name__ == "__main__":
    main()

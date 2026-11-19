"""测试辅助函数：登录、造数与查询。"""
from datetime import datetime, timedelta

from app.extensions import db
from app.models import Activity, Message, Registration, Student


def login(client, username: str, password: str = "123456"):
    return client.post(
        "/login",
        data={"username": username, "password": password},
        follow_redirects=True,
    )


def create_activity(
    app,
    *,
    title: str = "测试活动",
    category: str = "学术",
    policy_type: str = "direct",
    capacity: int = 10,
    days: int = 5,
    location: str = "信息楼 101",
    description: str = "用于自动化测试的活动",
) -> int:
    with app.app_context():
        activity = Activity(
            title=title,
            category=category,
            description=description,
            start_at=datetime.now() + timedelta(days=days),
            location=location,
            capacity=capacity,
            policy_type=policy_type,
        )
        db.session.add(activity)
        db.session.commit()
        return activity.id


def student_of(app, student_no: str = "s2024001") -> Student:
    with app.app_context():
        return Student.query.filter_by(student_no=student_no).one()


def registration_of(app, activity_id: int, student_no: str = "s2024001"):
    with app.app_context():
        student = Student.query.filter_by(student_no=student_no).one()
        return (
            Registration.query.filter_by(
                activity_id=activity_id, student_id=student.id
            )
            .order_by(Registration.id.desc())
            .first()
        )


def registrations_of(app, activity_id: int):
    with app.app_context():
        return (
            Registration.query.filter_by(activity_id=activity_id)
            .order_by(Registration.id.asc())
            .all()
        )


def messages_of(app, student_no: str = "s2024001"):
    with app.app_context():
        student = Student.query.filter_by(student_no=student_no).one()
        return (
            Message.query.filter_by(student_id=student.id)
            .order_by(Message.id.asc())
            .all()
        )

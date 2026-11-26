import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import Account, Student

DEMO_STUDENTS = [
    ("s2024001", "张明", 2),
    ("s2024002", "李雪", 3),
    ("s2024003", "王浩", 4),
    ("s2024004", "陈静", 1),
    ("s2024005", "赵强", 2),
]


def _seed_users():
    for number, name, grade in DEMO_STUDENTS:
        student = Student(student_no=number, name=name, grade=grade)
        db.session.add(student)
        db.session.flush()
        db.session.add(
            Account(
                username=number,
                password_hash=generate_password_hash("123456"),
                role="student",
                display_name=name,
                student_id=student.id,
            )
        )
    db.session.add(
        Account(
            username="admin",
            password_hash=generate_password_hash("123456"),
            role="admin",
            display_name="系统管理员",
        )
    )
    db.session.commit()


@pytest.fixture
def app(tmp_path):
    database_uri = "sqlite:///" + (tmp_path / "campus_event_test.db").as_posix()
    application = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "SQLALCHEMY_DATABASE_URI": database_uri,
        }
    )
    with application.app_context():
        db.create_all()
        _seed_users()
    yield application
    with application.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()

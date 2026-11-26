"""初始化数据库并写入演示数据。

用法：
    python scripts/init_db.py            # 建表并写入演示数据（已有数据时跳过）
    python scripts/init_db.py --reset    # 删除所有表后重建
"""
import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from werkzeug.security import generate_password_hash  # noqa: E402

from app import create_app  # noqa: E402
from app.domain.events import RegistrationApproved, RegistrationSubmitted  # noqa: E402
from app.domain.enums import PolicyType, RegistrationStatus  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import Account, Activity, Message, Registration, Student  # noqa: E402
from app.services.notifications import notification_observer  # noqa: E402

DEMO_PASSWORD = "123456"

STUDENTS = [
    ("s2024001", "张明", 2),
    ("s2024002", "李雪", 3),
    ("s2024003", "王浩", 4),
    ("s2024004", "陈静", 1),
]


def _at(days: int, hour: int = 19, minute: int = 0) -> datetime:
    return (datetime.now() + timedelta(days=days)).replace(
        hour=hour, minute=minute, second=0, microsecond=0
    )


def _account(username: str, display_name: str, role: str, student_id=None) -> Account:
    return Account(
        username=username,
        password_hash=generate_password_hash(DEMO_PASSWORD),
        role=role,
        display_name=display_name,
        student_id=student_id,
    )


def _activity(
    title: str,
    category: str,
    start_at: datetime,
    location: str,
    capacity: int,
    policy_type: str,
    description: str,
) -> Activity:
    return Activity(
        title=title,
        category=category,
        start_at=start_at,
        location=location,
        capacity=capacity,
        policy_type=policy_type,
        description=description,
    )


def _registration(activity: Activity, student: Student, status: str) -> Registration:
    return Registration(activity=activity, student=student, status=status)


def _notify_submitted(registration: Registration) -> None:
    notification_observer(
        RegistrationSubmitted(
            registration_id=registration.id,
            activity_id=registration.activity_id,
            student_id=registration.student_id,
            status=registration.status,
        )
    )


def _notify_approved(registration: Registration) -> None:
    notification_observer(
        RegistrationApproved(
            registration_id=registration.id,
            activity_id=registration.activity_id,
            student_id=registration.student_id,
            status=registration.status,
        )
    )


def seed() -> None:
    students = {}
    for number, name, grade in STUDENTS:
        student = Student(student_no=number, name=name, grade=grade)
        db.session.add(student)
        db.session.flush()
        students[number] = student
        db.session.add(_account(number, name, "student", student.id))
    db.session.add(_account("admin", "系统管理员", "admin"))
    db.session.commit()

    singer = _activity(
        "校园歌手大赛",
        "文艺",
        _at(6),
        "大学生活动中心 报告厅",
        2,
        PolicyType.DIRECT,
        "面向全校学生的歌唱比赛，曲目自选，现场评分。",
    )
    volunteer = _activity(
        "春季运动会志愿者",
        "志愿",
        _at(12, 8, 30),
        "东区田径场",
        30,
        PolicyType.DIRECT,
        "协助检录、器材搬运与秩序维护，报名后请留意培训通知。",
    )
    contest = _activity(
        "程序设计竞赛集训",
        "学术",
        _at(8, 14),
        "信息楼 302 机房",
        3,
        PolicyType.REVIEW,
        "面向 ACM/蓝桥杯参赛选手的集中训练，需管理员审核后参加。",
    )
    workshop = _activity(
        "AI 创新工作坊",
        "学术",
        _at(10, 15),
        "创新创业中心 201",
        2,
        PolicyType.REVIEW,
        "基于大模型的应用开发工作坊，名额有限，需审核。",
    )
    math_model = _activity(
        "大学生数学建模竞赛",
        "学术",
        _at(11, 9),
        "信息楼 401 机房",
        30,
        PolicyType.GRADE_LIMITED,
        "仅限大二、大三学生报名，提交后直接占用名额。",
    )
    db.session.add_all([singer, volunteer, contest, workshop, math_model])
    db.session.commit()

    zhang = students["s2024001"]
    li = students["s2024002"]
    wang = students["s2024003"]

    # 直接报名：提交即通过
    approved_singer_zhang = _registration(singer, zhang, RegistrationStatus.APPROVED)
    approved_singer_li = _registration(singer, li, RegistrationStatus.APPROVED)
    approved_volunteer_zhang = _registration(volunteer, zhang, RegistrationStatus.APPROVED)
    approved_volunteer_wang = _registration(volunteer, wang, RegistrationStatus.APPROVED)
    db.session.add_all(
        [
            approved_singer_zhang,
            approved_singer_li,
            approved_volunteer_zhang,
            approved_volunteer_wang,
        ]
    )
    db.session.commit()
    for registration in (
        approved_singer_zhang,
        approved_singer_li,
        approved_volunteer_zhang,
        approved_volunteer_wang,
    ):
        _notify_submitted(registration)

    # 审核型：已通过 1 人、待审核 2 人
    approved_contest_wang = _registration(contest, wang, RegistrationStatus.APPROVED)
    pending_contest_zhang = _registration(contest, zhang, RegistrationStatus.PENDING)
    pending_contest_li = _registration(contest, li, RegistrationStatus.PENDING)
    db.session.add_all([approved_contest_wang, pending_contest_zhang, pending_contest_li])
    db.session.commit()
    _notify_approved(approved_contest_wang)
    _notify_submitted(pending_contest_zhang)
    _notify_submitted(pending_contest_li)

    # 审核型：名额仅 2 人，已通过 1 人、待审核 1 人
    approved_workshop_zhang = _registration(workshop, zhang, RegistrationStatus.APPROVED)
    pending_workshop_li = _registration(workshop, li, RegistrationStatus.PENDING)
    db.session.add_all([approved_workshop_zhang, pending_workshop_li])
    db.session.commit()
    _notify_approved(approved_workshop_zhang)
    _notify_submitted(pending_workshop_li)

    print("演示数据初始化完成：")
    print(f"  学生 {Student.query.count()} 人，活动 {Activity.query.count()} 个，"
          f"报名 {Registration.query.count()} 条，消息 {Message.query.count()} 条")
    print("  演示账号（密码均为 123456）：")
    print("    管理员  admin")
    for number, _name, _grade in STUDENTS:
        print(f"    学生    {number}")


def main() -> None:
    parser = argparse.ArgumentParser(description="CampusEvent 数据库初始化")
    parser.add_argument("--reset", action="store_true", help="删除所有表后重建")
    args = parser.parse_args()

    app = create_app()
    with app.app_context():
        if args.reset:
            db.drop_all()
        db.create_all()
        if Student.query.first() is not None and not args.reset:
            print("数据库已存在演示数据，跳过初始化；如需重建请加 --reset")
            return
        seed()


if __name__ == "__main__":
    main()

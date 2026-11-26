"""ORM 模型：账号、学生、活动、报名与站内消息。"""
from datetime import datetime

from .extensions import db


def now():
    """业务统一使用本地时间（naive datetime）。"""
    return datetime.now()


class Student(db.Model):
    __tablename__ = "student"

    id = db.Column(db.Integer, primary_key=True)
    student_no = db.Column(db.String(32), unique=True, nullable=False)
    name = db.Column(db.String(50), nullable=False)
    grade = db.Column(db.Integer, nullable=False, default=1)

    registrations = db.relationship("Registration", back_populates="student")

    def __repr__(self):  # pragma: no cover
        return f"<Student {self.student_no} {self.name}>"


class Account(db.Model):
    """登录账号。管理员与学生都通过 Account 进入系统，学生账号关联 Student。"""

    __tablename__ = "account"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(16), nullable=False)
    display_name = db.Column(db.String(50), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=True)

    student = db.relationship("Student", backref=db.backref("account", uselist=False))

    @property
    def is_admin(self):
        return self.role == "admin"


class Activity(db.Model):
    __tablename__ = "activity"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(30), nullable=False)
    description = db.Column(db.Text, default="")
    start_at = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(100), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    policy_type = db.Column(db.String(16), nullable=False)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=now, nullable=False)
    updated_at = db.Column(db.DateTime, default=now, onupdate=now, nullable=False)

    registrations = db.relationship(
        "Registration", back_populates="activity", lazy="dynamic"
    )

    @property
    def is_open(self):
        return (not self.is_deleted) and self.start_at > now()


class Registration(db.Model):
    __tablename__ = "registration"

    id = db.Column(db.Integer, primary_key=True)
    activity_id = db.Column(db.Integer, db.ForeignKey("activity.id"), nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False, index=True)
    status = db.Column(db.String(16), nullable=False, index=True)
    note = db.Column(db.String(255), default="")
    created_at = db.Column(db.DateTime, default=now, nullable=False)
    updated_at = db.Column(db.DateTime, default=now, onupdate=now, nullable=False)

    activity = db.relationship("Activity", back_populates="registrations")
    student = db.relationship("Student", back_populates="registrations")

    def __repr__(self):  # pragma: no cover
        return f"<Registration {self.id} activity={self.activity_id} status={self.status}>"


class Message(db.Model):
    """站内消息。dedup_key 保证同一业务事件不会被重复通知。"""

    __tablename__ = "message"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False, index=True)
    activity_id = db.Column(db.Integer, db.ForeignKey("activity.id"), nullable=True)
    content = db.Column(db.String(500), nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    dedup_key = db.Column(db.String(120), unique=True, nullable=True)
    created_at = db.Column(db.DateTime, default=now, nullable=False)

    activity = db.relationship("Activity")


class EventFailure(db.Model):
    """事件处理失败留痕：通知写入失败等异常不允许被静默吞掉。"""

    __tablename__ = "event_failure"

    id = db.Column(db.Integer, primary_key=True)
    event_name = db.Column(db.String(60), nullable=False)
    registration_id = db.Column(db.Integer, nullable=True)
    error = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, default=now, nullable=False)


class EmailLog(db.Model):
    """CR-02：模拟邮件发送记录（不接真实邮件服务器）。"""

    __tablename__ = "email_log"

    id = db.Column(db.Integer, primary_key=True)
    recipient = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    content = db.Column(db.String(1000), nullable=False)
    status = db.Column(db.String(16), nullable=False)  # sent / failed
    error = db.Column(db.String(500), default="")
    dedup_key = db.Column(db.String(120), unique=True, nullable=True)
    created_at = db.Column(db.DateTime, default=now, nullable=False)

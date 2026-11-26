"""将既有 SQLite 数据库迁移到 change-v2 结构。

- student.grade（1—4）
- email_log 表（CR-02）
可重复执行；不会删除既有报名与消息数据。

用法：
    python scripts/migrate_v2.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sqlalchemy import text  # noqa: E402

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402

GRADE_BY_STUDENT_NO = {
    "s2024001": 2,
    "s2024002": 3,
    "s2024003": 4,
    "s2024004": 1,
    "s2024005": 2,
}


def migrate():
    app = create_app()
    with app.app_context():
        db.create_all()  # 新表（email_log）会在这里创建

        columns = [
            row[1]
            for row in db.session.execute(text("PRAGMA table_info(student)"))
        ]
        if "grade" not in columns:
            db.session.execute(
                text("ALTER TABLE student ADD COLUMN grade INTEGER NOT NULL DEFAULT 1")
            )
            db.session.commit()
            print("added column: student.grade")

        for student_no, grade in GRADE_BY_STUDENT_NO.items():
            db.session.execute(
                text("UPDATE student SET grade = :grade WHERE student_no = :student_no"),
                {"grade": grade, "student_no": student_no},
            )
        db.session.commit()

        tables = [
            row[0]
            for row in db.session.execute(
                text("SELECT name FROM sqlite_master WHERE type='table'")
            )
        ]
        print("tables:", ", ".join(sorted(tables)))
        print("migration done")


if __name__ == "__main__":
    migrate()

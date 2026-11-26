"""为既有数据库补充 change-v2 演示数据（不删除原有数据）。

新增一个年级限定活动，便于演示 CR-01；可重复执行。
"""
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from app.domain.enums import PolicyType  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import Activity  # noqa: E402


def main():
    app = create_app()
    with app.app_context():
        if Activity.query.filter_by(policy_type=PolicyType.GRADE_LIMITED).first():
            print("grade-limited activity already exists")
            return
        start_at = (datetime.now() + timedelta(days=11)).replace(
            hour=9, minute=0, second=0, microsecond=0
        )
        db.session.add(
            Activity(
                title="大学生数学建模竞赛",
                category="学术",
                description="仅限大二、大三学生报名，提交后直接占用名额。",
                start_at=start_at,
                location="信息楼 401 机房",
                capacity=30,
                policy_type=PolicyType.GRADE_LIMITED,
            )
        )
        db.session.commit()
        print("grade-limited activity added")


if __name__ == "__main__":
    main()

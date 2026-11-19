"""统计服务：名额占用与报名状态计数。"""
from sqlalchemy import func, select

from ..domain.enums import RegistrationStatus
from ..extensions import db
from ..models import Activity, Registration


def status_counts(activity_id: int) -> dict:
    rows = db.session.execute(
        select(Registration.status, func.count(Registration.id))
        .where(Registration.activity_id == activity_id)
        .group_by(Registration.status)
    ).all()
    counts = {status: 0 for status in RegistrationStatus.ALL}
    for status, count in rows:
        counts[status] = count
    return counts


def activity_stats(activity: Activity) -> dict:
    """返回活动维度的统计：已通过、待审核、剩余名额。"""
    counts = status_counts(activity.id)
    approved = counts[RegistrationStatus.APPROVED]
    return {
        "approved": approved,
        "pending": counts[RegistrationStatus.PENDING],
        "remaining": max(activity.capacity - approved, 0),
    }

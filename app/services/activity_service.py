"""活动管理服务：创建、编辑、下架与查询，含字段校验。"""
from datetime import datetime

from sqlalchemy import select

from ..domain.enums import PolicyType
from ..domain.policy import DomainError, POLICY_REGISTRY
from ..extensions import db
from ..models import Activity, now


def _text(form, key: str, *, label: str, max_len: int, required: bool = True) -> str:
    value = (form.get(key) or "").strip()
    if required and not value:
        raise DomainError(f"{label}不能为空")
    if len(value) > max_len:
        raise DomainError(f"{label}长度不能超过 {max_len} 个字符")
    return value


def _parse_payload(form) -> dict:
    start_at_raw = (form.get("start_at") or "").strip()
    if not start_at_raw:
        raise DomainError("开始时间不能为空")
    try:
        start_at = datetime.strptime(start_at_raw, "%Y-%m-%dT%H:%M")
    except ValueError:
        raise DomainError("开始时间格式不正确，应为 YYYY-MM-DD HH:MM")

    capacity_raw = (form.get("capacity") or "").strip()
    try:
        capacity = int(capacity_raw)
    except ValueError:
        raise DomainError("人数上限必须为整数")
    if capacity <= 0 or capacity > 500:
        raise DomainError("人数上限应在 1 到 500 之间")

    policy_type = (form.get("policy_type") or "").strip()
    if policy_type not in POLICY_REGISTRY:
        raise DomainError("报名方式不合法")

    return {
        "title": _text(form, "title", label="活动名称", max_len=100),
        "category": _text(form, "category", label="活动类别", max_len=30),
        "description": _text(
            form, "description", label="活动描述", max_len=500, required=False
        ),
        "location": _text(form, "location", label="活动地点", max_len=100),
        "start_at": start_at,
        "capacity": capacity,
        "policy_type": policy_type,
    }


class ActivityService:
    @staticmethod
    def get(activity_id: int, *, include_deleted: bool = False) -> Activity:
        activity = db.session.get(Activity, activity_id)
        if activity is None or (activity.is_deleted and not include_deleted):
            raise DomainError("活动不存在或已下架")
        return activity

    @staticmethod
    def list(
        keyword: str = "",
        category: str = "",
        policy_type: str = "",
        include_deleted: bool = False,
    ):
        query = db.session.query(Activity)
        if not include_deleted:
            query = query.filter(Activity.is_deleted.is_(False))
        if keyword:
            query = query.filter(Activity.title.contains(keyword.strip()))
        if category:
            query = query.filter(Activity.category == category)
        if policy_type:
            query = query.filter(Activity.policy_type == policy_type)
        return query.order_by(Activity.start_at.asc(), Activity.id.asc()).all()

    @staticmethod
    def categories() -> list:
        rows = db.session.execute(
            select(Activity.category)
            .where(Activity.is_deleted.is_(False))
            .distinct()
            .order_by(Activity.category)
        ).all()
        return [row[0] for row in rows]

    @staticmethod
    def create(actor, form) -> Activity:
        if not getattr(actor, "is_admin", False):
            raise DomainError("只有管理员可以创建活动")
        payload = _parse_payload(form)
        if payload["start_at"] <= now():
            raise DomainError("开始时间必须晚于当前时间")
        activity = Activity(created_by=actor.id, **payload)
        db.session.add(activity)
        db.session.commit()
        return activity

    @staticmethod
    def update(actor, activity: Activity, form) -> Activity:
        if not getattr(actor, "is_admin", False):
            raise DomainError("只有管理员可以编辑活动")
        payload = _parse_payload(form)
        if payload["start_at"] <= now():
            raise DomainError("开始时间必须晚于当前时间")
        for key, value in payload.items():
            setattr(activity, key, value)
        db.session.commit()
        return activity

    @staticmethod
    def delete(actor, activity: Activity) -> None:
        """软删除：保留报名历史，避免破坏外键与统计。"""
        if not getattr(actor, "is_admin", False):
            raise DomainError("只有管理员可以删除活动")
        if activity.is_deleted:
            raise DomainError("活动已下架")
        activity.is_deleted = True
        db.session.commit()

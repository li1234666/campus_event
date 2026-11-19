"""报名流程服务：提交、取消、审批（策略决策 + 事件发布）。"""
from sqlalchemy import select

from ..domain.enums import ACTIVE_STATUSES, STATUS_LABELS, RegistrationStatus
from ..domain.events import (
    RegistrationApproved,
    RegistrationCancelled,
    RegistrationRejected,
    RegistrationSubmitted,
)
from ..domain.policy import DomainError, RegistrationContext, get_policy
from ..extensions import db
from ..models import Registration, Student, now
from . import get_bus
from .activity_service import ActivityService
from .statistics import status_counts


def _approved_count(activity_id: int) -> int:
    return status_counts(activity_id)[RegistrationStatus.APPROVED]


def _get_registration(registration_id: int) -> Registration:
    registration = db.session.get(Registration, registration_id)
    if registration is None:
        raise DomainError("报名记录不存在")
    return registration


class RegistrationService:
    @staticmethod
    def submit(activity_id: int, student_id: int) -> Registration:
        activity = ActivityService.get(activity_id)
        student = db.session.get(Student, student_id)
        if student is None:
            raise DomainError("学生不存在")
        if not activity.is_open:
            raise DomainError("活动已开始或已下架，无法报名")

        existing = db.session.execute(
            select(Registration).where(
                Registration.activity_id == activity_id,
                Registration.student_id == student_id,
                Registration.status.in_(ACTIVE_STATUSES),
            )
        ).scalar_one_or_none()
        if existing is not None:
            if existing.status == RegistrationStatus.PENDING:
                raise DomainError("你已经提交过报名，正在等待管理员审核")
            raise DomainError("你已成功报名该活动，请勿重复提交")

        policy = get_policy(activity.policy_type)
        decision = policy.decide(
            RegistrationContext(
                activity=activity,
                student=student,
                approved_count=_approved_count(activity_id),
                now=now(),
            )
        )
        if not decision.allowed:
            raise DomainError(decision.reason)

        registration = Registration(
            activity_id=activity.id,
            student_id=student.id,
            status=decision.status,
        )
        db.session.add(registration)
        db.session.commit()

        get_bus().publish(
            RegistrationSubmitted(
                registration_id=registration.id,
                activity_id=activity.id,
                student_id=student.id,
                status=registration.status,
            )
        )
        return registration

    @staticmethod
    def cancel(registration_id: int, student_id: int) -> Registration:
        registration = _get_registration(registration_id)
        if registration.student_id != student_id:
            raise DomainError("不能操作他人的报名记录")
        activity = registration.activity
        if activity.is_deleted:
            raise DomainError("活动已下架，无法取消报名")
        if activity.start_at <= now():
            raise DomainError("活动已开始，无法取消报名")

        policy = get_policy(activity.policy_type)
        if not policy.can_cancel(registration.status):
            raise DomainError(
                f"当前状态（{STATUS_LABELS.get(registration.status, registration.status)}）不可取消"
            )

        registration.status = RegistrationStatus.CANCELLED
        db.session.commit()

        get_bus().publish(
            RegistrationCancelled(
                registration_id=registration.id,
                activity_id=activity.id,
                student_id=registration.student_id,
                status=registration.status,
            )
        )
        return registration

    @staticmethod
    def approve(registration_id: int, admin) -> Registration:
        registration = _get_registration(registration_id)
        if not getattr(admin, "is_admin", False):
            raise DomainError("只有管理员可以审批报名")
        activity = registration.activity
        if activity.is_deleted:
            raise DomainError("活动已下架，无法审批")
        if activity.start_at <= now():
            raise DomainError("活动已开始，无法审批")

        policy = get_policy(activity.policy_type)
        if not policy.can_approve(registration.status):
            raise DomainError(
                f"当前状态（{STATUS_LABELS.get(registration.status, registration.status)}）不可审批"
            )
        if _approved_count(activity.id) >= activity.capacity:
            raise DomainError("名额已满，批准失败，请先调整人数上限或拒绝其他报名")

        registration.status = RegistrationStatus.APPROVED
        db.session.commit()

        get_bus().publish(
            RegistrationApproved(
                registration_id=registration.id,
                activity_id=activity.id,
                student_id=registration.student_id,
                status=registration.status,
            )
        )
        return registration

    @staticmethod
    def reject(registration_id: int, admin) -> Registration:
        registration = _get_registration(registration_id)
        if not getattr(admin, "is_admin", False):
            raise DomainError("只有管理员可以审批报名")
        activity = registration.activity
        if activity.is_deleted:
            raise DomainError("活动已下架，无法审批")

        policy = get_policy(activity.policy_type)
        if not policy.can_approve(registration.status):
            raise DomainError(
                f"当前状态（{STATUS_LABELS.get(registration.status, registration.status)}）不可审批"
            )

        registration.status = RegistrationStatus.REJECTED
        db.session.commit()

        get_bus().publish(
            RegistrationRejected(
                registration_id=registration.id,
                activity_id=activity.id,
                student_id=registration.student_id,
                status=registration.status,
            )
        )
        return registration

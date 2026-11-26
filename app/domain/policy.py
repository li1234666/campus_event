"""报名策略（策略模式）。

RegistrationPolicy 是稳定的抽象；直接报名与管理员审核是两种实现。
RegistrationService 依赖抽象，不在主流程中硬编码活动类型判断。

名额检查位置的设计取舍：
- 直接报名：名额是“准入条件”，由策略在 decide() 中判断；
- 审核型报名：提交时允许进入待审核，名额是“审批约束”，由服务层在 approve()
  时统一复查（对所有策略一致，避免审批逻辑散落在各策略中）。
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass

from .enums import (
    CANCELLABLE_STATUSES,
    POLICY_LABELS,
    REVIEWABLE_STATUSES,
    PolicyType,
    RegistrationStatus,
)


class DomainError(Exception):
    """可预期的业务错误，视图层转换为表单提示。"""


@dataclass(frozen=True)
class RegistrationContext:
    activity: object
    student: object
    approved_count: int
    now: object


@dataclass(frozen=True)
class Decision:
    allowed: bool
    status: str = None
    reason: str = ""


class RegistrationPolicy(ABC):
    """报名规则抽象。新增活动类型 = 新增一个子类 + 注册到注册表。"""

    policy_type = ""
    display_name = ""

    @abstractmethod
    def decide(self, context: RegistrationContext) -> Decision:
        """根据活动与当前报名情况给出准入结论及报名初始状态。"""

    def can_cancel(self, status: str) -> bool:
        return status in CANCELLABLE_STATUSES

    def can_approve(self, status: str) -> bool:
        return status in REVIEWABLE_STATUSES


class DirectRegistrationPolicy(RegistrationPolicy):
    policy_type = PolicyType.DIRECT
    display_name = POLICY_LABELS[PolicyType.DIRECT]

    def decide(self, context: RegistrationContext) -> Decision:
        if context.approved_count >= context.activity.capacity:
            return Decision(False, None, "名额已满，报名失败")
        return Decision(True, RegistrationStatus.APPROVED, "报名成功")


class ReviewRegistrationPolicy(RegistrationPolicy):
    policy_type = PolicyType.REVIEW
    display_name = POLICY_LABELS[PolicyType.REVIEW]

    def decide(self, context: RegistrationContext) -> Decision:
        return Decision(True, RegistrationStatus.PENDING, "报名申请已提交，等待管理员审核")


class GradeLimitedDirectPolicy(DirectRegistrationPolicy):
    """CR-01：年级限定直接报名。

    仅大二、大三（grade 2/3）可报名；名额、活动状态、重复报名等约束
    继续复用 DirectRegistrationPolicy 与 RegistrationService 的既有逻辑。
    """

    policy_type = PolicyType.GRADE_LIMITED
    display_name = POLICY_LABELS[PolicyType.GRADE_LIMITED]
    allowed_grades = (2, 3)

    def decide(self, context: RegistrationContext) -> Decision:
        grade = getattr(context.student, "grade", None)
        if grade not in self.allowed_grades:
            return Decision(
                False,
                None,
                "该活动仅限大二、大三学生报名，你当前年级不符合要求",
            )
        return super().decide(context)


POLICY_REGISTRY = {
    policy.policy_type: policy
    for policy in (
        DirectRegistrationPolicy(),
        ReviewRegistrationPolicy(),
        GradeLimitedDirectPolicy(),
    )
}


def get_policy(policy_type: str) -> RegistrationPolicy:
    policy = POLICY_REGISTRY.get(policy_type)
    if policy is None:
        raise DomainError(f"未知的报名策略：{policy_type}")
    return policy


def available_policies():
    return list(POLICY_REGISTRY.values())

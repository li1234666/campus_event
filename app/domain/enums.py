"""领域枚举与状态常量。

实验二的业务状态以字符串常量集中定义，避免状态字面量散落在视图与模板中。
"""


class Role:
    ADMIN = "admin"
    STUDENT = "student"


class PolicyType:
    """报名策略类型（活动属性）。"""

    DIRECT = "direct"
    REVIEW = "review"
    GRADE_LIMITED = "grade_limited"


POLICY_LABELS = {
    PolicyType.DIRECT: "直接报名",
    PolicyType.REVIEW: "管理员审核",
    PolicyType.GRADE_LIMITED: "年级限定直接报名",
}


class RegistrationStatus:
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"

    ALL = (PENDING, APPROVED, REJECTED, CANCELLED)


STATUS_LABELS = {
    RegistrationStatus.PENDING: "待审核",
    RegistrationStatus.APPROVED: "已通过",
    RegistrationStatus.REJECTED: "已拒绝",
    RegistrationStatus.CANCELLED: "已取消",
}

# 一条“有效报名”：同一学生对同一活动最多存在一条
ACTIVE_STATUSES = frozenset({RegistrationStatus.PENDING, RegistrationStatus.APPROVED})

# 允许学生自行取消的状态
CANCELLABLE_STATUSES = frozenset({RegistrationStatus.PENDING, RegistrationStatus.APPROVED})

# 允许管理员批准/拒绝的状态
REVIEWABLE_STATUSES = frozenset({RegistrationStatus.PENDING})

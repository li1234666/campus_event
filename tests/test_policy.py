"""报名策略单元测试：策略可替换、规则判定与状态约束。"""
from datetime import datetime
from types import SimpleNamespace

import pytest

from app.domain.policy import (
    DirectRegistrationPolicy,
    DomainError,
    RegistrationContext,
    ReviewRegistrationPolicy,
    get_policy,
)


def _context(capacity=2, approved_count=0):
    activity = SimpleNamespace(
        capacity=capacity,
        policy_type="direct",
        start_at=datetime.now(),
    )
    return RegistrationContext(
        activity=activity,
        student=SimpleNamespace(id=1),
        approved_count=approved_count,
        now=datetime.now(),
    )


def test_direct_policy_approves_when_capacity_available():
    decision = DirectRegistrationPolicy().decide(_context(capacity=2, approved_count=1))
    assert decision.allowed is True
    assert decision.status == "approved"


def test_direct_policy_rejects_when_full():
    decision = DirectRegistrationPolicy().decide(_context(capacity=2, approved_count=2))
    assert decision.allowed is False
    assert decision.status is None
    assert "名额已满" in decision.reason


def test_review_policy_always_pends_even_when_full():
    decision = ReviewRegistrationPolicy().decide(_context(capacity=1, approved_count=1))
    assert decision.allowed is True
    assert decision.status == "pending"


def test_unknown_policy_raises_domain_error():
    with pytest.raises(DomainError):
        get_policy("not-exists")


def test_policy_status_constraints():
    policy = ReviewRegistrationPolicy()
    assert policy.can_cancel("pending")
    assert policy.can_cancel("approved")
    assert not policy.can_cancel("rejected")
    assert policy.can_approve("pending")
    assert not policy.can_approve("approved")

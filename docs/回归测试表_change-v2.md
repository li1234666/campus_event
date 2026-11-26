# 回归测试表（change-v2：CR-01 / CR-02）

- 测试环境：Windows 11 / Python 3.13.9 / Flask 3.1.3 / SQLAlchemy 2.0.43 / pytest 8.4.2
- 执行命令：`pytest -v`
- baseline-v1 证据：`docs/evidence/pytest-baseline-v1.txt`（28 passed，0 failed）
- change-v2 证据：`docs/evidence/pytest-change-v2.txt`（42 passed，0 failed）
- 回归失败数：**0**

## 1. 初始版本验收用例 C1—C10（全量回归）

| 用例 | 测试 | baseline-v1 | change-v2 |
| --- | --- | --- | --- |
| C1 | `test_acceptance.py::test_C1_admin_creates_direct_activity` | PASSED | PASSED |
| C2 | `test_acceptance.py::test_C2_student_registers_direct_activity_auto_approved` | PASSED | PASSED |
| C3 | `test_acceptance.py::test_C3_duplicate_registration_rejected` | PASSED | PASSED |
| C4 | `test_acceptance.py::test_C4_capacity_limit_on_direct_registration` | PASSED | PASSED |
| C5 | `test_acceptance.py::test_C5_review_activity_registration_pending` | PASSED | PASSED |
| C6 | `test_acceptance.py::test_C6_admin_approves_pending_registration` | PASSED | PASSED |
| C7 | `test_acceptance.py::test_C7_admin_rejects_pending_registration` | PASSED | PASSED |
| C8 | `test_acceptance.py::test_C8_approve_fails_when_capacity_full` | PASSED | PASSED |
| C9 | `test_acceptance.py::test_C9_cancel_pending_and_approved_registration` | PASSED | PASSED |
| C10 | `test_acceptance.py::test_C10_data_persists_after_restart` | PASSED | PASSED |

## 2. CR-01 年级限定报名

| 用例 | 测试 | baseline-v1 | change-v2 |
| --- | --- | --- | --- |
| CR1-01 | `test_cr01_grade.py::test_CR1_01_grade2_student_can_register` | — | PASSED |
| CR1-02 | `test_cr01_grade.py::test_CR1_02_grade3_student_can_register` | — | PASSED |
| CR1-03 | `test_cr01_grade.py::test_CR1_03_grade1_student_is_rejected_with_reason` | — | PASSED |
| CR1-04 | `test_cr01_grade.py::test_CR1_04_grade4_student_is_rejected_with_reason` | — | PASSED |
| CR1-05 | `test_cr01_grade.py::test_CR1_05_direct_and_review_regression` | — | PASSED |
| CR1 admin can create grade limited activity | `test_cr01_grade.py::test_CR1_admin_can_create_grade_limited_activity` | — | PASSED |
| CR1 capacity still applies | `test_cr01_grade.py::test_CR1_capacity_still_applies` | — | PASSED |
| CR1 duplicate registration still blocked | `test_cr01_grade.py::test_CR1_duplicate_registration_still_blocked` | — | PASSED |
| CR1 started activity still blocked | `test_cr01_grade.py::test_CR1_started_activity_still_blocked` | — | PASSED |

## 3. CR-02 模拟邮件通知

| 用例 | 测试 | baseline-v1 | change-v2 |
| --- | --- | --- | --- |
| CR2-01 | `test_cr02_email.py::test_CR2_01_direct_registration_sends_message_and_email` | — | PASSED |
| CR2-02 | `test_cr02_email.py::test_CR2_02_approval_and_rejection_send_both_channels` | — | PASSED |
| CR2-03 | `test_cr02_email.py::test_CR2_03_email_failure_keeps_registration_and_logs_error` | — | PASSED |
| CR2-04 | `test_cr02_email.py::test_CR2_04_duplicate_event_sends_only_one_email` | — | PASSED |
| CR2 admin email page permissions | `test_cr02_email.py::test_CR2_admin_email_page_permissions` | — | PASSED |

## 4. 策略、事件、校验与页面测试（回归）

| 用例 | 测试 | baseline-v1 | change-v2 |
| --- | --- | --- | --- |
| direct policy approves when capacity available | `test_policy.py::test_direct_policy_approves_when_capacity_available` | PASSED | PASSED |
| direct policy rejects when full | `test_policy.py::test_direct_policy_rejects_when_full` | PASSED | PASSED |
| policy status constraints | `test_policy.py::test_policy_status_constraints` | PASSED | PASSED |
| review policy always pends even when full | `test_policy.py::test_review_policy_always_pends_even_when_full` | PASSED | PASSED |
| unknown policy raises domain error | `test_policy.py::test_unknown_policy_raises_domain_error` | PASSED | PASSED |
| event handler failure is recorded | `test_events.py::test_event_handler_failure_is_recorded` | PASSED | PASSED |
| notification is deduplicated by event key | `test_events.py::test_notification_is_deduplicated_by_event_key` | PASSED | PASSED |
| create activity rejects invalid capacity | `test_activity.py::test_create_activity_rejects_invalid_capacity` | PASSED | PASSED |
| create activity rejects past start time | `test_activity.py::test_create_activity_rejects_past_start_time` | PASSED | PASSED |
| create activity requires title | `test_activity.py::test_create_activity_requires_title` | PASSED | PASSED |
| delete activity is soft delete | `test_activity.py::test_delete_activity_is_soft_delete` | PASSED | PASSED |
| edit activity persists | `test_activity.py::test_edit_activity_persists` | PASSED | PASSED |
| unknown activity returns 404 | `test_activity.py::test_unknown_activity_returns_404` | PASSED | PASSED |
| admin cannot view student notifications | `test_pages.py::test_admin_cannot_view_student_notifications` | PASSED | PASSED |
| admin dashboard and create page | `test_pages.py::test_admin_dashboard_and_create_page` | PASSED | PASSED |
| anonymous is redirected to login | `test_pages.py::test_anonymous_is_redirected_to_login` | PASSED | PASSED |
| student cannot access admin pages | `test_pages.py::test_student_cannot_access_admin_pages` | PASSED | PASSED |
| student pages render | `test_pages.py::test_student_pages_render` | PASSED | PASSED |

## 5. 结论

1. 初始版 28 条测试在 change-v2 上全部通过，C1—C10 无回归；
2. 新增 14 条用例全部通过：年级限定 9 条、邮件通知 5 条；
3. 邮件失败用例验证了“报名状态正确 + failed 日志”，重复事件用例验证了邮件幂等；
4. 证据文件均可用 `pytest` 复现，未使用截图替代测试结果。

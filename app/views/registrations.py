"""报名提交、取消、审批与学生报名记录。"""
from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from ..domain.policy import DomainError, get_policy
from ..extensions import db
from ..models import Registration
from ..services.registration_service import RegistrationService
from ..security import admin_required, current_account, login_required, student_required

bp = Blueprint("registrations", __name__)


def _back(fallback: str):
    target = request.form.get("next") or request.args.get("next")
    if target and target.startswith("/"):
        return redirect(target)
    return redirect(fallback)


@bp.post("/activities/<int:activity_id>/register")
@student_required
def register(activity_id: int):
    try:
        registration = RegistrationService.submit(
            activity_id, current_account().student_id
        )
    except DomainError as exc:
        flash(str(exc), "error")
    else:
        label = registration.status
        if label == "approved":
            flash("报名成功", "success")
        elif label == "pending":
            flash("报名申请已提交，等待管理员审核", "success")
        else:
            flash("报名提交成功", "success")
    return _back(url_for("activities.detail", activity_id=activity_id))


@bp.post("/registrations/<int:registration_id>/cancel")
@student_required
def cancel(registration_id: int):
    try:
        RegistrationService.cancel(registration_id, current_account().student_id)
    except DomainError as exc:
        flash(str(exc), "error")
    else:
        flash("已取消报名", "success")
    return _back(url_for("registrations.mine"))


@bp.post("/registrations/<int:registration_id>/approve")
@admin_required
def approve(registration_id: int):
    try:
        RegistrationService.approve(registration_id, current_account())
    except DomainError as exc:
        flash(str(exc), "error")
    else:
        flash("已批准该报名并发送站内通知", "success")
    return _back(url_for("activities.detail", activity_id=_activity_of(registration_id)))


@bp.post("/registrations/<int:registration_id>/reject")
@admin_required
def reject(registration_id: int):
    try:
        RegistrationService.reject(registration_id, current_account())
    except DomainError as exc:
        flash(str(exc), "error")
    else:
        flash("已拒绝该报名并发送站内通知", "success")
    return _back(url_for("activities.detail", activity_id=_activity_of(registration_id)))


def _activity_of(registration_id: int) -> int:
    registration = db.session.get(Registration, registration_id)
    if registration is None:
        abort(404)
    return registration.activity_id


@bp.get("/my/registrations")
@login_required
def mine():
    account = current_account()
    if not account.student_id:
        abort(403)
    registrations = (
        db.session.query(Registration)
        .filter(Registration.student_id == account.student_id)
        .order_by(Registration.created_at.desc(), Registration.id.desc())
        .all()
    )
    rows = []
    for registration in registrations:
        try:
            policy = get_policy(registration.activity.policy_type)
        except DomainError:
            policy = None
        allowed = bool(
            policy
            and registration.activity.is_open
            and policy.can_cancel(registration.status)
        )
        rows.append((registration, allowed))
    return render_template("registrations/mine.html", rows=rows, registrations=registrations)

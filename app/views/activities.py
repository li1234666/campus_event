"""活动浏览、详情与管理（管理员 CRUD）。"""
from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from ..domain.enums import ACTIVE_STATUSES, PolicyType, RegistrationStatus
from ..domain.policy import DomainError, get_policy
from ..extensions import db
from ..models import Registration
from ..security import admin_required, current_account, login_required
from ..services.activity_service import ActivityService
from ..services.statistics import activity_stats

bp = Blueprint("activities", __name__)


@bp.get("/")
@login_required
def index():
    return redirect(url_for("activities.list_activities"))


@bp.get("/activities")
@login_required
def list_activities():
    keyword = (request.args.get("keyword") or "").strip()
    category = (request.args.get("category") or "").strip()
    policy_type = (request.args.get("policy") or "").strip()
    activities = ActivityService.list(
        keyword=keyword, category=category, policy_type=policy_type
    )
    rows = [(activity, activity_stats(activity)) for activity in activities]
    return render_template(
        "activities/list.html",
        rows=rows,
        categories=ActivityService.categories(),
        filters={"keyword": keyword, "category": category, "policy": policy_type},
    )


@bp.get("/activities/<int:activity_id>")
@login_required
def detail(activity_id: int):
    try:
        activity = ActivityService.get(activity_id)
    except DomainError:
        abort(404)

    stats = activity_stats(activity)
    policy = get_policy(activity.policy_type)
    account = current_account()

    my_registration = None
    if account.student_id:
        my_registration = (
            db.session.query(Registration)
            .filter(
                Registration.activity_id == activity.id,
                Registration.student_id == account.student_id,
                Registration.status.in_(ACTIVE_STATUSES),
            )
            .order_by(Registration.id.desc())
            .first()
        )

    registrations = []
    if account.is_admin:
        registrations = (
            db.session.query(Registration)
            .filter(Registration.activity_id == activity.id)
            .order_by(Registration.created_at.desc(), Registration.id.desc())
            .all()
        )

    # 直接报名的名额是准入条件，满员时无法提交；审核型报名满员仍可提交待审核
    can_register = (
        activity.is_open
        and my_registration is None
        and (policy.policy_type != PolicyType.DIRECT or stats["remaining"] > 0)
    )
    can_cancel_my = bool(
        my_registration
        and activity.is_open
        and policy.can_cancel(my_registration.status)
    )

    return render_template(
        "activities/detail.html",
        activity=activity,
        stats=stats,
        policy=policy,
        my_registration=my_registration,
        registrations=registrations,
        can_register=can_register,
        can_cancel_my=can_cancel_my,
        can_approve=policy.can_approve,
        RegistrationStatus=RegistrationStatus,
    )


@bp.route("/activities/new", methods=["GET", "POST"])
@admin_required
def create():
    data = {"capacity": 30, "policy_type": "direct"}
    if request.method == "POST":
        data = dict(request.form)
        try:
            activity = ActivityService.create(current_account(), request.form)
        except DomainError as exc:
            flash(str(exc), "error")
        else:
            flash("活动创建成功", "success")
            return redirect(url_for("activities.detail", activity_id=activity.id))
    return render_template("activities/form.html", activity=None, data=data)


@bp.route("/activities/<int:activity_id>/edit", methods=["GET", "POST"])
@admin_required
def edit(activity_id: int):
    try:
        activity = ActivityService.get(activity_id)
    except DomainError:
        abort(404)

    data = {
        "title": activity.title,
        "category": activity.category,
        "description": activity.description,
        "location": activity.location,
        "start_at": activity.start_at.strftime("%Y-%m-%dT%H:%M"),
        "capacity": activity.capacity,
        "policy_type": activity.policy_type,
    }
    if request.method == "POST":
        data = dict(request.form)
        try:
            ActivityService.update(current_account(), activity, request.form)
        except DomainError as exc:
            flash(str(exc), "error")
        else:
            flash("活动修改成功", "success")
            return redirect(url_for("activities.detail", activity_id=activity.id))
    return render_template("activities/form.html", activity=activity, data=data)


@bp.post("/activities/<int:activity_id>/delete")
@admin_required
def delete(activity_id: int):
    try:
        activity = ActivityService.get(activity_id)
        ActivityService.delete(current_account(), activity)
    except DomainError as exc:
        flash(str(exc), "error")
        return redirect(url_for("activities.detail", activity_id=activity_id))
    flash("活动已下架，相关报名记录仍保留", "success")
    return redirect(url_for("activities.list_activities"))

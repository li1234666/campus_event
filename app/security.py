"""会话与权限辅助。"""
from functools import wraps

from flask import abort, flash, redirect, request, session, url_for

from .extensions import db
from .models import Account


def current_account():
    account_id = session.get("account_id")
    if not account_id:
        return None
    return db.session.get(Account, account_id)


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if current_account() is None:
            flash("请先登录后再继续操作", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapper


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if not current_account().is_admin:
            abort(403)
        return view(*args, **kwargs)

    return wrapper


def student_required(view):
    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if current_account().is_admin or current_account().student is None:
            abort(403)
        return view(*args, **kwargs)

    return wrapper

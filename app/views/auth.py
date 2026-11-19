"""登录与退出。"""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from sqlalchemy import select
from werkzeug.security import check_password_hash

from ..extensions import db
from ..models import Account

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        account = db.session.execute(
            select(Account).where(Account.username == username)
        ).scalar_one_or_none()
        if account is None or not check_password_hash(account.password_hash, password):
            flash("用户名或密码错误", "error")
        else:
            session.clear()
            session["account_id"] = account.id
            flash(f"欢迎回来，{account.display_name}", "success")
            target = request.args.get("next") or request.form.get("next")
            if not target or not target.startswith("/"):
                target = url_for("activities.index")
            return redirect(target)
    return render_template("login.html")


@bp.post("/logout")
def logout():
    session.clear()
    flash("已退出登录", "info")
    return redirect(url_for("auth.login"))

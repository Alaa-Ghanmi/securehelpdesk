"""Registration, login and logout."""
import re

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from .extensions import db
from .models import User

bp = Blueprint("auth", __name__)
USERNAME_RE = re.compile(r"[A-Za-z0-9_.-]{3,50}")


def validate_credentials(username, password):
    """Return an error message, or None when the values are acceptable."""
    if not USERNAME_RE.fullmatch(username):
        return "Username: 3 to 50 letters, digits, '_', '.' or '-'."
    if not 8 <= len(password) <= 128:
        return "Password: 8 to 128 characters."
    if db.session.scalar(db.select(User).filter_by(username=username)):
        return "This username is already taken."
    return None


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        error = validate_credentials(username, password)
        if error:
            flash(error, "danger")
            return render_template("auth/register.html"), 400
        # The role is fixed by the server: self-registration only creates clients.
        user = User(username=username, role="client")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Account created, you can log in.", "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        user = db.session.scalar(db.select(User).filter_by(username=username))
        if user and user.active and user.check_password(request.form.get("password", "")):
            session.clear()
            login_user(user)
            return redirect(url_for("index"))
        flash("Invalid username or password.", "danger")
        return render_template("auth/login.html"), 401
    return render_template("auth/login.html")


@bp.post("/logout")
@login_required
def logout():
    logout_user()
    session.clear()
    return redirect(url_for("auth.login"))

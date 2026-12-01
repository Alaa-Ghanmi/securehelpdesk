"""Administration: users, ticket assignment, editing and deletion."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from .auth import validate_credentials
from .decorators import roles_required
from .extensions import db
from .models import ROLES, Ticket, User

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("/users")
@roles_required("admin")
def users():
    all_users = db.session.scalars(db.select(User).order_by(User.id)).all()
    return render_template("admin/users.html", users=all_users, roles=ROLES)


@bp.post("/users")
@roles_required("admin")
def create_user():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    role = request.form.get("role")
    if role not in ROLES:
        abort(400)
    error = validate_credentials(username, password)
    if error:
        flash(error, "danger")
    else:
        user = User(username=username, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("User created.", "success")
    return redirect(url_for("admin.users"))


@bp.post("/users/<int:user_id>")
@roles_required("admin")
def update_user(user_id):
    """Change a role or (de)activate an account. Accounts are never deleted,
    so that ticket history stays consistent."""
    user = db.get_or_404(User, user_id)
    role = request.form.get("role")
    active = request.form.get("active") == "1"
    if role not in ROLES:
        abort(400)
    if user.id == current_user.id:
        flash("You cannot change your own role or status.", "danger")
        return redirect(url_for("admin.users"))
    if user.role == "technician" and (role != "technician" or not active):
        # Unassign tickets from someone who can no longer handle them.
        db.session.execute(
            db.update(Ticket).where(Ticket.technician_id == user.id).values(technician_id=None)
        )
    user.role = role
    user.active = active
    db.session.commit()
    flash("User updated.", "success")
    return redirect(url_for("admin.users"))


@bp.post("/tickets/<int:ticket_id>/assign")
@roles_required("admin")
def assign_ticket(ticket_id):
    ticket = db.get_or_404(Ticket, ticket_id)
    raw = request.form.get("technician_id", "")
    technician = None
    if raw:
        technician = db.session.get(User, int(raw)) if raw.isdecimal() and len(raw) < 10 else None
        if not technician or technician.role != "technician" or not technician.active:
            abort(400)
    ticket.technician = technician
    db.session.commit()
    flash("Assignment saved.", "success")
    return redirect(url_for("tickets.view_ticket", ticket_id=ticket.id))


@bp.post("/tickets/<int:ticket_id>/edit")
@roles_required("admin")
def edit_ticket(ticket_id):
    ticket = db.get_or_404(Ticket, ticket_id)
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    if not (1 <= len(title) <= 120 and 1 <= len(description) <= 5000):
        abort(400)
    ticket.title = title
    ticket.description = description
    db.session.commit()
    flash("Ticket edited.", "success")
    return redirect(url_for("tickets.view_ticket", ticket_id=ticket.id))


@bp.post("/tickets/<int:ticket_id>/delete")
@roles_required("admin")
def delete_ticket(ticket_id):
    db.session.delete(db.get_or_404(Ticket, ticket_id))
    db.session.commit()
    flash("Ticket deleted.", "success")
    return redirect(url_for("tickets.list_tickets"))

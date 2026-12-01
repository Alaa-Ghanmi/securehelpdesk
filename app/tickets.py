"""Ticket pages: list, search, create, view and update."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from .decorators import roles_required
from .extensions import db
from .models import PRIORITY_LABELS, STATUS_LABELS, Ticket, User

bp = Blueprint("tickets", __name__, url_prefix="/tickets")


def visible_tickets():
    """Query for the tickets the current user is allowed to list."""
    query = db.select(Ticket).order_by(Ticket.id)
    if current_user.role == "client":
        query = query.where(Ticket.client_id == current_user.id)
    elif current_user.role == "technician":
        query = query.where(Ticket.technician_id == current_user.id)
    return query


def search_tickets(term):
    """Search the visible tickets by title (parameterised query)."""
    query = visible_tickets().where(Ticket.title.icontains(term, autoescape=True))
    return db.session.scalars(query).all()


@bp.get("/")
@login_required
def list_tickets():
    term = request.args.get("q", "")
    if term:
        tickets = search_tickets(term)
    else:
        tickets = db.session.scalars(visible_tickets()).all()
    return render_template("tickets/list.html", tickets=tickets, term=term)


@bp.route("/new", methods=["GET", "POST"])
@roles_required("client")
def create_ticket():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority", "medium")
        if not (1 <= len(title) <= 120 and 1 <= len(description) <= 5000
                and priority in PRIORITY_LABELS):
            flash("Title (120 max), description (5000 max) and priority are required.", "danger")
            return render_template("tickets/new.html"), 400
        ticket = Ticket(title=title, description=description, priority=priority,
                        client_id=current_user.id)
        db.session.add(ticket)
        db.session.commit()
        flash("Ticket created.", "success")
        return redirect(url_for("tickets.view_ticket", ticket_id=ticket.id))
    return render_template("tickets/new.html")


def can_view(ticket):
    """A user may only read the tickets that concern them."""
    if current_user.role == "admin":
        return True
    if current_user.role == "technician":
        return ticket.technician_id == current_user.id
    return ticket.client_id == current_user.id


@bp.get("/<int:ticket_id>")
@login_required
def view_ticket(ticket_id):
    """Show one ticket, after checking that the user may see it."""
    ticket = db.get_or_404(Ticket, ticket_id)
    if not can_view(ticket):
        abort(404)
    technicians = []
    if current_user.role == "admin":
        technicians = db.session.scalars(
            db.select(User).filter_by(role="technician", active=True).order_by(User.username)
        ).all()
    return render_template("tickets/detail.html", ticket=ticket, technicians=technicians)


@bp.post("/<int:ticket_id>/update")
@roles_required("technician", "admin")
def update_ticket(ticket_id):
    """Change status and priority. This route checks ownership correctly."""
    ticket = db.get_or_404(Ticket, ticket_id)
    if current_user.role == "technician" and ticket.technician_id != current_user.id:
        abort(403)
    status = request.form.get("status")
    priority = request.form.get("priority")
    if status not in STATUS_LABELS or priority not in PRIORITY_LABELS:
        abort(400)
    ticket.status = status
    ticket.priority = priority
    db.session.commit()
    flash("Ticket updated.", "success")
    return redirect(url_for("tickets.view_ticket", ticket_id=ticket.id))

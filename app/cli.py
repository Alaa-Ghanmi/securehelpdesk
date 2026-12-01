"""Command line tools: flask --app wsgi init-db | seed | reset-db"""
import os

import click

from .extensions import db
from .models import Ticket, User

DEMO_USERS = [
    ("admin", "admin"),
    ("tech1", "technician"),
    ("tech2", "technician"),
    ("alice", "client"),
    ("bob", "client"),
]


def seed_data():
    """Insert fictitious accounts and tickets, only into an empty database."""
    if db.session.scalar(db.select(User).limit(1)):
        return False
    password = os.environ.get("SEED_PASSWORD", "")
    if len(password) < 8:
        raise click.ClickException("SEED_PASSWORD must contain at least 8 characters.")
    users = {}
    for username, role in DEMO_USERS:
        users[username] = User(username=username, role=role)
        users[username].set_password(password)
        db.session.add(users[username])
    db.session.flush()
    db.session.add_all([
        Ticket(title="Printer does not print", description="Fictitious: the lab printer stays offline.",
               client=users["alice"], technician=users["tech1"]),
        Ticket(title="VPN access request", description="Fictitious: need access to the test VPN.",
               priority="low", client=users["alice"]),
        Ticket(title="Confidential: payroll screen error",
               description="Fictitious private note belonging to bob. FLAG-BOB-PRIVATE",
               priority="high", client=users["bob"], technician=users["tech2"]),
    ])
    db.session.commit()
    return True


def register(app):
    @app.cli.command("init-db")
    def init_db():
        """Create the missing tables."""
        db.create_all()
        click.echo("Tables ready.")

    @app.cli.command("seed")
    def seed():
        """Add demonstration data if the database is empty."""
        click.echo("Demo data added." if seed_data() else "Database not empty, nothing done.")

    @app.cli.command("reset-db")
    @click.confirmation_option(prompt="Delete ALL data?")
    def reset_db():
        """Drop everything, recreate and seed."""
        db.drop_all()
        db.create_all()
        seed_data()
        click.echo("Database reset.")

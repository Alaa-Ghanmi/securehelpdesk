"""Shared fixtures. Tests use a real PostgreSQL database that they ERASE."""
import os

import pytest
from dotenv import load_dotenv
from sqlalchemy.engine import make_url

load_dotenv()
PASSWORD = "Test-password-1"  # fictitious, test database only


@pytest.fixture
def app(monkeypatch):
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.fail("Set TEST_DATABASE_URL (see README.md).")
    if not make_url(url).database.endswith("_test"):
        pytest.fail("Refusing to erase a database whose name does not end with _test.")
    monkeypatch.setenv("LAB_MODE", "1")
    monkeypatch.setenv("SECRET_KEY", "test-only-key")
    monkeypatch.setenv("DATABASE_URL", url)
    monkeypatch.setenv("SEED_PASSWORD", PASSWORD)

    from app import create_app
    from app.cli import seed_data
    from app.extensions import db

    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False})
    with app.app_context():
        db.drop_all()
        db.create_all()
        seed_data()
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture
def login(app):
    """login("alice") returns a test client with an authenticated session."""
    def _login(username):
        client = app.test_client()
        response = client.post("/login", data={"username": username, "password": PASSWORD})
        assert response.status_code == 302, f"login failed for {username}"
        return client
    return _login


@pytest.fixture
def ids(app):
    """Look up identifiers by name instead of guessing them."""
    from app.extensions import db
    from app.models import Ticket, User

    with app.app_context():
        result = {u.username: u.id for u in db.session.scalars(db.select(User))}
        tickets = db.session.scalars(db.select(Ticket).order_by(Ticket.id)).all()
        result["alice_ticket"], result["alice_unassigned"], result["bob_ticket"] = [t.id for t in tickets]
    return result


@pytest.fixture
def get_ticket(app):
    from app.extensions import db
    from app.models import Ticket

    def _get(ticket_id):
        with app.app_context():
            return db.session.get(Ticket, ticket_id)
    return _get

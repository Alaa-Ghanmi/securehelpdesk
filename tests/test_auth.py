"""Authentication."""
from conftest import PASSWORD


def test_register_creates_a_client_even_if_a_role_is_sent(app):
    client = app.test_client()
    response = client.post("/register", data={"username": "carol", "password": PASSWORD, "role": "admin"})
    assert response.status_code == 302
    from app.extensions import db
    from app.models import User
    with app.app_context():
        user = db.session.scalar(db.select(User).filter_by(username="carol"))
        assert user.role == "client"
        assert PASSWORD not in user.password_hash


def test_register_rejects_duplicates_and_short_passwords(app):
    client = app.test_client()
    assert client.post("/register", data={"username": "alice", "password": PASSWORD}).status_code == 400
    assert client.post("/register", data={"username": "dave", "password": "short"}).status_code == 400


def test_login_and_logout(login):
    client = login("alice")
    assert client.get("/tickets/").status_code == 200
    client.post("/logout")
    assert "/login" in client.get("/tickets/").headers["Location"]


def test_wrong_password_is_rejected(app):
    response = app.test_client().post("/login", data={"username": "alice", "password": "wrong-password"})
    assert response.status_code == 401


def test_disabled_account_loses_access(login, ids):
    alice = login("alice")
    login("admin").post(f"/admin/users/{ids['alice']}", data={"role": "client", "active": "0"})
    assert alice.get("/tickets/").status_code == 302
    response = alice.post("/login", data={"username": "alice", "password": PASSWORD})
    assert response.status_code == 401


def test_csrf_token_is_required(app):
    app.config["WTF_CSRF_ENABLED"] = True
    response = app.test_client().post("/login", data={"username": "alice", "password": PASSWORD})
    assert response.status_code == 400

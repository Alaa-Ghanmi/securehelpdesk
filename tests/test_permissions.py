"""Role permissions (the intentional IDOR is tested in tests/vulnerabilities)."""
import pytest


def test_anonymous_user_is_redirected(app):
    assert app.test_client().get("/tickets/").status_code == 302


@pytest.mark.parametrize("username", ["alice", "tech1"])
def test_only_admin_manages_users(login, username):
    client = login(username)
    assert client.get("/admin/users").status_code == 403
    data = {"username": "evil", "password": "Test-password-1", "role": "admin"}
    assert client.post("/admin/users", data=data).status_code == 403


def test_client_cannot_update_assign_or_delete(login, ids):
    alice = login("alice")
    ticket = ids["alice_ticket"]
    assert alice.post(f"/tickets/{ticket}/update", data={"status": "closed", "priority": "low"}).status_code == 403
    assert alice.post(f"/admin/tickets/{ticket}/assign", data={"technician_id": ids["tech2"]}).status_code == 403
    assert alice.post(f"/admin/tickets/{ticket}/delete").status_code == 403


@pytest.mark.parametrize("username", ["tech1", "admin"])
def test_only_clients_create_tickets(login, username):
    assert login(username).get("/tickets/new").status_code == 403


@pytest.mark.parametrize("username,visible,hidden", [
    ("alice", b"Printer", b"payroll"),
    ("tech1", b"Printer", b"VPN access"),
    ("tech2", b"payroll", b"Printer"),
])
def test_lists_are_filtered_by_role(login, username, visible, hidden):
    page = login(username).get("/tickets/").data
    assert visible in page and hidden not in page


def test_admin_sees_everything_and_creates_users(login):
    admin = login("admin")
    page = admin.get("/tickets/").data
    assert b"Printer" in page and b"payroll" in page
    data = {"username": "tech3", "password": "Test-password-1", "role": "technician"}
    assert admin.post("/admin/users", data=data).status_code == 302
    assert b"tech3" in admin.get("/admin/users").data

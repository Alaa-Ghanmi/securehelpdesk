"""Ticket creation, assignment and status updates."""


def test_client_creates_a_ticket(login, ids, get_ticket):
    response = login("alice").post("/tickets/new", data={
        "title": "Screen flickers", "description": "Fictitious issue", "priority": "high"})
    assert response.status_code == 302
    ticket = get_ticket(int(response.headers["Location"].rsplit("/", 1)[1]))
    assert (ticket.title, ticket.status, ticket.priority) == ("Screen flickers", "open", "high")
    assert ticket.client_id == ids["alice"] and ticket.technician_id is None
    assert ticket.created_at is not None


def test_invalid_ticket_is_rejected(login):
    response = login("alice").post("/tickets/new", data={"title": "", "description": "x", "priority": "urgent"})
    assert response.status_code == 400


def test_normal_search(login):
    page = login("alice").get("/tickets/?q=printer").data
    assert b"Printer does not print" in page and b"VPN access" not in page


def test_admin_assigns_then_technician_updates(login, ids, get_ticket):
    ticket_id = ids["alice_unassigned"]
    login("admin").post(f"/admin/tickets/{ticket_id}/assign", data={"technician_id": ids["tech1"]})
    assert get_ticket(ticket_id).technician_id == ids["tech1"]
    response = login("tech1").post(f"/tickets/{ticket_id}/update",
                                   data={"status": "resolved", "priority": "high"})
    assert response.status_code == 302
    ticket = get_ticket(ticket_id)
    assert (ticket.status, ticket.priority) == ("resolved", "high")


def test_cannot_assign_to_a_client(login, ids):
    response = login("admin").post(f"/admin/tickets/{ids['alice_ticket']}/assign",
                                   data={"technician_id": ids["bob"]})
    assert response.status_code == 400


def test_technician_cannot_update_unassigned_or_foreign_ticket(login, ids, get_ticket):
    tech1 = login("tech1")
    for ticket_id in (ids["bob_ticket"], ids["alice_unassigned"]):
        response = tech1.post(f"/tickets/{ticket_id}/update", data={"status": "closed", "priority": "low"})
        assert response.status_code == 403
        assert get_ticket(ticket_id).status == "open"


def test_invalid_status_is_rejected(login, ids):
    response = login("tech1").post(f"/tickets/{ids['alice_ticket']}/update",
                                   data={"status": "hacked", "priority": "low"})
    assert response.status_code == 400


def test_admin_edits_and_deletes(login, ids, get_ticket):
    admin = login("admin")
    ticket_id = ids["alice_ticket"]
    admin.post(f"/admin/tickets/{ticket_id}/edit", data={"title": "New title", "description": "New text"})
    assert get_ticket(ticket_id).title == "New title"
    admin.post(f"/admin/tickets/{ticket_id}/delete")
    assert get_ticket(ticket_id) is None


def test_demoted_technician_is_unassigned(login, ids, get_ticket):
    login("admin").post(f"/admin/users/{ids['tech1']}", data={"role": "client", "active": "1"})
    assert get_ticket(ids["alice_ticket"]).technician_id is None


def test_secure_foreign_tickets_are_hidden(login, ids):
    for username in ("alice", "tech1"):
        response = login(username).get(f"/tickets/{ids['bob_ticket']}")
        assert response.status_code in (403, 404)
        assert b"FLAG-BOB-PRIVATE" not in response.data

    for username in ("bob", "tech2", "admin"):
        assert login(username).get(
            f"/tickets/{ids['bob_ticket']}"
        ).status_code == 200

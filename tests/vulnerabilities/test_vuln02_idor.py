"""VULN-02: broken access control (IDOR) on ticket view.

Two kinds of tests:
- test_vulnerable_*  : proves the intentional flaw is present (passes today).
- test_secure_*      : the behaviour after correction. Marked xfail(strict=True),
                       so it "fails as expected" today. Once you fix the flaw it
                       passes unexpectedly and pytest reports an error: remove the
                       marker and delete the matching test_vulnerable_* test.
"""
import pytest


def test_vulnerable_client_reads_another_clients_ticket(login, ids):
    response = login("alice").get(f"/tickets/{ids['bob_ticket']}")
    assert response.status_code == 200
    assert b"FLAG-BOB-PRIVATE" in response.data


@pytest.mark.xfail(strict=True, reason="VULN-02 not fixed yet")
def test_secure_foreign_tickets_are_hidden(login, ids):
    for username in ("alice", "tech1"):
        response = login(username).get(f"/tickets/{ids['bob_ticket']}")
        assert response.status_code in (403, 404)
        assert b"FLAG-BOB-PRIVATE" not in response.data
    for username in ("bob", "tech2", "admin"):  # legitimate access still works
        assert login(username).get(f"/tickets/{ids['bob_ticket']}").status_code == 200

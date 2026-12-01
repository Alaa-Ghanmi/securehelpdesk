"""VULN-01: SQL injection in the ticket search.

Two kinds of tests:
- test_vulnerable_*  : proves the intentional flaw is present (passes today).
- test_secure_*      : the behaviour after correction. Marked xfail(strict=True),
                       so it "fails as expected" today. Once you fix the flaw it
                       passes unexpectedly and pytest reports an error: remove the
                       marker and delete the matching test_vulnerable_* test.
"""
import pytest

SCOPE_BYPASS = "%' OR 1=1 --"
UNION_USERS = "zzz%' UNION SELECT id, username || ':' || role, 'open', 'low', now() FROM users --"


def search(client, term):
    return client.get("/tickets/", query_string={"q": term})


def test_vulnerable_search_returns_other_clients_tickets(login):
    assert b"payroll" in search(login("alice"), SCOPE_BYPASS).data


def test_vulnerable_union_reads_the_users_table(login):
    assert b"admin:admin" in search(login("alice"), UNION_USERS).data


@pytest.mark.xfail(strict=True, reason="VULN-01 not fixed yet")
def test_secure_search_treats_input_as_text(login):
    alice = login("alice")
    for payload in (SCOPE_BYPASS, UNION_USERS, "'"):
        response = search(alice, payload)
        assert response.status_code == 200
        assert b"payroll" not in response.data
        assert b"admin:admin" not in response.data

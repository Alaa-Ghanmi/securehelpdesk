"""VULN-03: stored cross-site scripting in the ticket description.

Two kinds of tests:
- test_vulnerable_*  : proves the intentional flaw is present (passes today).
- test_secure_*      : the behaviour after correction. Marked xfail(strict=True),
                       so it "fails as expected" today. Once you fix the flaw it
                       passes unexpectedly and pytest reports an error: remove the
                       marker and delete the matching test_vulnerable_* test.
"""
import pytest

PAYLOAD = "<script>alert('XSS-LAB')</script>"


def stored_page(login):
    alice = login("alice")
    response = alice.post("/tickets/new", data={"title": "xss demo", "description": PAYLOAD, "priority": "low"})
    return login("admin").get(response.headers["Location"]).get_data(as_text=True)


def test_vulnerable_script_is_served_unescaped(login):
    assert PAYLOAD in stored_page(login)


@pytest.mark.xfail(strict=True, reason="VULN-03 not fixed yet")
def test_secure_script_is_escaped(login):
    page = stored_page(login)
    assert PAYLOAD not in page
    assert "&lt;script&gt;" in page

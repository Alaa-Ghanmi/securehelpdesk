"""VULN-04: security misconfiguration (open debug page, missing headers).

Two kinds of tests:
- test_vulnerable_*  : proves the intentional flaw is present (passes today).
- test_secure_*      : the behaviour after correction. Marked xfail(strict=True),
                       so it "fails as expected" today. Once you fix the flaw it
                       passes unexpectedly and pytest reports an error: remove the
                       marker and delete the matching test_vulnerable_* test.
"""
import pytest

HEADERS = ("Content-Security-Policy", "X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy")


def test_vulnerable_debug_page_leaks_secrets_without_login(app):
    response = app.test_client().get("/debug/config")
    assert response.status_code == 200
    assert response.get_json()["secret_key"] == app.config["SECRET_KEY"]


def test_vulnerable_security_headers_are_missing(app):
    headers = app.test_client().get("/login").headers
    assert not any(name in headers for name in HEADERS)


@pytest.mark.xfail(strict=True, reason="VULN-04 not fixed yet")
def test_secure_no_debug_page_and_headers_present(app):
    client = app.test_client()
    assert client.get("/debug/config").status_code == 404
    headers = client.get("/login").headers
    assert all(name in headers for name in HEADERS)

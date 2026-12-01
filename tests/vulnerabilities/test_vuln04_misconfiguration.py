
HEADERS = (
    "Content-Security-Policy",
    "X-Content-Type-Options",
    "X-Frame-Options",
    "Referrer-Policy",
)


def test_secure_no_debug_page_and_headers_present(app):
    client = app.test_client()

    assert client.get("/debug/config").status_code == 404

    headers = client.get("/login").headers
    assert all(name in headers for name in HEADERS)


PAYLOAD = "<script>alert('XSS-LAB')</script>"


def stored_page(login):
    alice = login("alice")
    response = alice.post(
        "/tickets/new",
        data={
            "title": "xss demo",
            "description": PAYLOAD,
            "priority": "low",
        },
    )
    return login("admin").get(
        response.headers["Location"]
    ).get_data(as_text=True)


def test_secure_script_is_escaped(login):
    page = stored_page(login)
    assert PAYLOAD not in page
    assert "&lt;script&gt;" in page

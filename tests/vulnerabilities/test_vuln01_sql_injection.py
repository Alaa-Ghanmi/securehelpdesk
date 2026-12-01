
def search(client, term):
    return client.get("/tickets/", query_string={"q": term})


def test_secure_search_treats_input_as_text(login):
    alice = login("alice")
    payloads = (
        "%' OR 1=1 --",
        "zzz%' UNION SELECT id, username || ':' || role, 'open', 'low', now() FROM users --",
        "'",
    )

    for payload in payloads:
        response = search(alice, payload)
        assert response.status_code == 200
        assert b"payroll" not in response.data
        assert b"admin:admin" not in response.data

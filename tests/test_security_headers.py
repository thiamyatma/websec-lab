
def test_security_headers_are_present(client):
    response = client.get("/register")

    assert response.status_code == 200

    headers = response.headers

    assert headers.get("X-Content-Type-Options") == "nosniff"
    assert headers.get("X-Frame-Options") == "DENY"
    assert headers.get("Referrer-Policy") == (
        "strict-origin-when-cross-origin"
    )

    csp = headers.get("Content-Security-Policy")

    assert csp is not None
    assert "default-src 'self'" in csp
    assert "object-src 'none'" in csp
    assert "frame-ancestors 'none'" in csp
    assert "form-action 'self'" in csp

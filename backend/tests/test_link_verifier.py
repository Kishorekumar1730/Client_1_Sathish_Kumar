from app.services.link_verifier import is_safe_destination, probe_url


def test_ssrf_protection_rejects_internal_destinations():
    # Loopback
    safe, msg = is_safe_destination("http://127.0.0.1:8000/api")
    assert not safe
    assert "Loopback" in msg or "Prohibited" in msg

    # Localhost
    safe, msg = is_safe_destination("http://localhost:3000")
    assert not safe

    # Cloud metadata (AWS / GCP / Azure)
    safe, msg = is_safe_destination("http://169.254.169.254/latest/meta-data/")
    assert not safe

    # Private network
    safe, msg = is_safe_destination("http://192.168.1.1/admin")
    assert not safe

    # Invalid scheme
    safe, msg = is_safe_destination("file:///etc/passwd")
    assert not safe
    assert "Unsupported scheme" in msg

def test_probe_url_handles_empty_and_unsafe():
    res_empty = probe_url("")
    assert res_empty["status"] == "empty"

    res_unsafe = probe_url("http://127.0.0.1:8000")
    assert res_unsafe["status"] == "rejected"
    assert "Security restriction" in res_unsafe["error"]

def test_schemes_link_status_filter(client):
    response = client.get("/api/v1/schemes?link_status=verified")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    for scheme in data:
        assert scheme["link_status"] == "verified"

def test_schemes_info_only_filter(client):
    response = client.get("/api/v1/schemes?link_status=info_only")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    for scheme in data:
        assert scheme["link_status"] == "info_only"

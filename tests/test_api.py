def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_clean_identifier_has_no_reports(client):
    resp = client.get("/check/9000000001")
    assert resp.status_code == 200
    body = resp.json()
    assert body["verdict"] == "clean"
    assert body["report_count"] == 0


def test_invalid_identifier_check_returns_422(client):
    resp = client.get("/check/not-valid")
    assert resp.status_code == 422


def test_reporting_then_checking_flags_caution(client):
    payload = {
        "identifier": "scammer@okaxis",
        "category": "fake_seller",
        "description": "Took payment for a phone, never shipped it.",
    }
    resp = client.post("/report", json=payload)
    assert resp.status_code == 201

    check = client.get("/check/scammer@okaxis")
    assert check.status_code == 200
    body = check.json()
    assert body["report_count"] == 1
    assert body["verdict"] == "caution"
    assert body["reports"][0]["category"] == "fake_seller"


def test_three_reports_escalate_to_danger(client):
    for _ in range(3):
        client.post(
            "/report",
            json={"identifier": "9123456780", "category": "qr_code_scam"},
        )

    check = client.get("/check/9123456780")
    assert check.json()["verdict"] == "danger"
    assert check.json()["report_count"] == 3


def test_invalid_report_category_rejected(client):
    resp = client.post(
        "/report",
        json={"identifier": "scammer@okaxis", "category": "not_a_real_category"},
    )
    assert resp.status_code == 422


def test_report_rate_limit_enforced(client):
    for _ in range(5):
        resp = client.post(
            "/report", json={"identifier": "9999999999", "category": "other"}
        )
        assert resp.status_code == 201

    resp = client.post("/report", json={"identifier": "9999999999", "category": "other"})
    assert resp.status_code == 429

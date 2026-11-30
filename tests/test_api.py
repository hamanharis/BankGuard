"""Pengujian integrasi API Flask BankGuard."""

import pytest
from werkzeug.security import generate_password_hash
from backend.app import create_app


@pytest.fixture
def test_client(tmp_path):
    db_file = tmp_path / "test_bankguard.sqlite3"
    test_password = "demo-password-123"
    password_hash = generate_password_hash(test_password)

    app = create_app({
        "TESTING": True,
        "BANKGUARD_SECRET_KEY": "test-secret-key-super-secure",
        "BANKGUARD_DEMO_USER": "petugas",
        "BANKGUARD_DEMO_PASSWORD_HASH": password_hash,
        "BANKGUARD_DB_PATH": str(db_file),
        "BANKGUARD_COOKIE_SECURE": False,
        "BANKGUARD_INSTANCE_NAME": "BankGuard-Test",
    })

    client = app.test_client()
    return client, test_password


def test_missing_config_fails():
    with pytest.raises(ValueError):
        create_app({"BANKGUARD_SECRET_KEY": None})


def test_health(test_client):
    client, _ = test_client
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "ok"
    assert data["instance"] == "BankGuard-Test"


def test_session_initial(test_client):
    client, _ = test_client
    res = client.get("/api/session")
    assert res.status_code == 200
    data = res.get_json()
    assert data["authenticated"] is False
    assert data["username"] is None
    assert "csrf_token" in data
    assert len(data["csrf_token"]) > 10


def test_login_flow(test_client):
    client, password = test_client

    # 1. Ambil session awal & CSRF token
    sess_res = client.get("/api/session")
    csrf_token = sess_res.get_json()["csrf_token"]

    # 2. Login tanpa CSRF -> 403
    bad_csrf_res = client.post("/api/login", json={"username": "petugas", "password": password})
    assert bad_csrf_res.status_code == 403

    # 3. Login password salah -> 401
    wrong_pass_res = client.post(
        "/api/login",
        json={"username": "petugas", "password": "wrong-password"},
        headers={"X-CSRF-Token": csrf_token},
    )
    assert wrong_pass_res.status_code == 401

    # 4. Login sukses -> 200
    login_res = client.post(
        "/api/login",
        json={"username": "petugas", "password": password},
        headers={"X-CSRF-Token": csrf_token},
    )
    assert login_res.status_code == 200
    login_data = login_res.get_json()
    assert login_data["authenticated"] is True
    assert login_data["username"] == "petugas"
    assert "csrf_token" in login_data
    new_csrf_token = login_data["csrf_token"]

    # 5. Cek session setelah login
    check_sess = client.get("/api/session")
    assert check_sess.get_json()["authenticated"] is True
    assert check_sess.get_json()["username"] == "petugas"

    # 6. Buat transaksi via POST /api/transactions
    tx_payload = {
        "user_id": "USER-001",
        "amount": 10000000,
        "historical_average": 500000,
        "destination_new": True,
        "transfers_10min": 1,
    }
    tx_res = client.post(
        "/api/transactions",
        json=tx_payload,
        headers={"X-CSRF-Token": new_csrf_token},
    )
    assert tx_res.status_code == 201
    tx_data = tx_res.get_json()["transaction"]
    assert tx_data["score"] == 75
    assert tx_data["level"] == "TINGGI"
    assert "Rekening tujuan baru" in tx_data["reasons"]
    assert "Nominal tidak biasa" in tx_data["reasons"]

    # 7. Ambil daftar transaksi via GET /api/transactions
    list_res = client.get("/api/transactions")
    assert list_res.status_code == 200
    list_data = list_res.get_json()
    assert list_data["total"] == 1
    assert list_data["high_count"] == 1
    assert list_data["medium_count"] == 0
    assert list_data["low_count"] == 0
    assert len(list_data["transactions"]) == 1

    # 8. Logout
    logout_res = client.post(
        "/api/logout",
        headers={"X-CSRF-Token": new_csrf_token},
    )
    assert logout_res.status_code == 200
    logout_csrf = logout_res.get_json()["csrf_token"]

    # 9. Pastikan akses setelah logout ditolak (401)
    after_logout_res = client.get("/api/transactions")
    assert after_logout_res.status_code == 401

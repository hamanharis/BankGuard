"""Aplikasi Flask REST API untuk BankGuard."""

import hmac
import os
import secrets
import sqlite3
import uuid
from datetime import datetime, timezone
from flask import Flask, jsonify, request, session
from werkzeug.security import check_password_hash

from backend.database import init_db, list_transactions, save_transaction
from backend.risk_engine import score_transaction


def create_app(test_config=None) -> Flask:
    """Factory untuk membuat dan mengonfigurasi aplikasi Flask BankGuard."""
    app = Flask(__name__, instance_relative_config=True)

    # Konfigurasi default
    db_default_path = os.path.join(app.instance_path, "bankguard.sqlite3")
    
    app.config.from_mapping(
        BANKGUARD_SECRET_KEY=os.environ.get("BANKGUARD_SECRET_KEY"),
        BANKGUARD_DEMO_USER=os.environ.get("BANKGUARD_DEMO_USER", "petugas"),
        BANKGUARD_DEMO_PASSWORD_HASH=os.environ.get("BANKGUARD_DEMO_PASSWORD_HASH"),
        BANKGUARD_DB_PATH=os.environ.get("BANKGUARD_DB_PATH", db_default_path),
        BANKGUARD_COOKIE_SECURE=os.environ.get("BANKGUARD_COOKIE_SECURE", "0") == "1",
        BANKGUARD_INSTANCE_NAME=os.environ.get("BANKGUARD_INSTANCE_NAME", "BankGuard-01"),
    )

    if test_config:
        app.config.update(test_config)

    # Validasi secret key dan password hash
    secret_key = app.config.get("BANKGUARD_SECRET_KEY")
    password_hash = app.config.get("BANKGUARD_DEMO_PASSWORD_HASH")

    if not secret_key:
        raise ValueError("Pengaturan BANKGUARD_SECRET_KEY wajib diisi.")
    if not password_hash:
        raise ValueError("Pengaturan BANKGUARD_DEMO_PASSWORD_HASH wajib diisi.")

    app.secret_key = secret_key
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=bool(app.config.get("BANKGUARD_COOKIE_SECURE")),
    )

    db_path = app.config["BANKGUARD_DB_PATH"]
    instance_name = app.config.get("BANKGUARD_INSTANCE_NAME", "BankGuard-01")

    # Inisialisasi basis data jika memungkinkan
    try:
        init_db(db_path)
    except Exception:
        # DB mungkin belum siap saat boot awal; /api/health akan mengembalikan 503
        pass

    # Error handlers agar tidak menampilkan stack trace
    @app.errorhandler(400)
    def bad_request_error(e):
        return jsonify({"error": getattr(e, "description", "Permintaan tidak valid.")}), 400

    @app.errorhandler(404)
    def not_found_error(e):
        return jsonify({"error": "Alamat tidak ditemukan."}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Metode HTTP tidak diizinkan."}), 405

    @app.errorhandler(415)
    def unsupported_media_type(e):
        return jsonify({"error": "Format data harus berupa application/json."}), 415

    @app.errorhandler(500)
    def internal_server_error(e):
        return jsonify({"error": "Terjadi kesalahan pada server."}), 500

    # Helper verifikasi CSRF
    def verify_csrf():
        token = request.headers.get("X-CSRF-Token")
        session_token = session.get("csrf_token")
        if not token or not session_token or not hmac.compare_digest(token, session_token):
            return False
        return True

    # --- ROUTES ---

    @app.get("/api/health")
    def health():
        try:
            conn = sqlite3.connect(os.path.abspath(db_path))
            try:
                conn.execute("SELECT 1 FROM transactions LIMIT 1")
            finally:
                conn.close()
            return jsonify({"status": "ok", "instance": instance_name}), 200
        except Exception:
            return jsonify({"status": "error", "error": "Basis data belum siap."}), 503

    @app.get("/api/session")
    def get_session():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(32)

        authenticated = bool(session.get("authenticated", False))
        username = session.get("username") if authenticated else None

        return jsonify({
            "authenticated": authenticated,
            "username": username,
            "csrf_token": session["csrf_token"],
            "instance_name": instance_name,
        }), 200

    @app.post("/api/login")
    def login():
        if not verify_csrf():
            return jsonify({"error": "Token CSRF tidak valid atau kedaluwarsa."}), 403

        if not request.is_json:
            return jsonify({"error": "Header Content-Type harus application/json."}), 415

        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Data login tidak valid."}), 400

        user_input = data.get("username")
        pass_input = data.get("password")

        demo_user = app.config.get("BANKGUARD_DEMO_USER")
        demo_hash = app.config.get("BANKGUARD_DEMO_PASSWORD_HASH")

        if (
            not user_input
            or not pass_input
            or str(user_input).strip() != demo_user
            or not check_password_hash(demo_hash, str(pass_input))
        ):
            return jsonify({"error": "Username atau password salah."}), 401

        session.clear()
        session["authenticated"] = True
        session["username"] = demo_user
        session["csrf_token"] = secrets.token_hex(32)

        return jsonify({
            "authenticated": True,
            "username": demo_user,
            "csrf_token": session["csrf_token"],
            "instance_name": instance_name,
        }), 200

    @app.post("/api/logout")
    def logout():
        if not session.get("authenticated"):
            return jsonify({"error": "Sesi tidak valid atau belum masuk."}), 401

        if not verify_csrf():
            return jsonify({"error": "Token CSRF tidak valid atau kedaluwarsa."}), 403

        session.clear()
        session["csrf_token"] = secrets.token_hex(32)

        return jsonify({
            "authenticated": False,
            "username": None,
            "csrf_token": session["csrf_token"],
            "instance_name": instance_name,
        }), 200

    @app.get("/api/transactions")
    def get_transactions():
        if not session.get("authenticated"):
            return jsonify({"error": "Sesi tidak valid atau belum masuk."}), 401

        try:
            records = list_transactions(db_path, limit=100)
            total = len(records)
            high_count = sum(1 for t in records if t["level"] == "TINGGI")
            medium_count = sum(1 for t in records if t["level"] == "SEDANG")
            low_count = sum(1 for t in records if t["level"] == "RENDAH")

            return jsonify({
                "transactions": records,
                "total": total,
                "high_count": high_count,
                "medium_count": medium_count,
                "low_count": low_count,
                "instance_name": instance_name,
            }), 200
        except Exception:
            return jsonify({"error": "Gagal membaca data transaksi dari basis data."}), 503

    @app.post("/api/transactions")
    def create_transaction():
        if not session.get("authenticated"):
            return jsonify({"error": "Sesi tidak valid atau belum masuk."}), 401

        if not verify_csrf():
            return jsonify({"error": "Token CSRF tidak valid atau kedaluwarsa."}), 403

        if not request.is_json:
            return jsonify({"error": "Header Content-Type harus application/json."}), 415

        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Format data JSON tidak valid."}), 400

        user_id = data.get("user_id")
        amount = data.get("amount")
        historical_average = data.get("historical_average")
        destination_new = data.get("destination_new")
        transfers_10min = data.get("transfers_10min")

        # Validasi ketat field wajib & tipe data sesuai kontrak API
        if not isinstance(user_id, str) or not (1 <= len(user_id.strip()) <= 64):
            return jsonify({"error": "user_id wajib berupa string 1–64 karakter."}), 400

        try:
            score_res = score_transaction(
                amount=amount,
                historical_average=historical_average,
                destination_new=destination_new,
                transfers_10min=transfers_10min,
            )
        except ValueError as val_err:
            return jsonify({"error": str(val_err)}), 400

        record = {
            "id": str(uuid.uuid4()),
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "user_id": user_id.strip(),
            "amount": amount,
            "historical_average": historical_average,
            "destination_new": destination_new,
            "transfers_10min": transfers_10min,
            "score": score_res["score"],
            "level": score_res["level"],
            "reasons": score_res["reasons"],
        }

        try:
            save_transaction(db_path, record)
        except Exception:
            return jsonify({"error": "Gagal menyimpan transaksi ke basis data."}), 503

        return jsonify({"transaction": record}), 201

    return app

"""Modul database SQLite untuk BankGuard."""

import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def _get_connection(db_path: str) -> sqlite3.Connection:
    abs_path = os.path.abspath(db_path)
    os.makedirs(os.path.dirname(abs_path), exist_ok=True)
    conn = sqlite3.connect(abs_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str) -> None:
    """Inisialisasi tabel basis data tanpa menghapus data yang sudah ada."""
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    conn = _get_connection(db_path)
    try:
        with conn:
            conn.executescript(schema_sql)
    finally:
        conn.close()


def save_transaction(db_path: str, transaction: dict) -> str:
    """
    Menyimpan data transaksi ke SQLite.
    Mengembalikan UUID transaksi yang dibuat.
    """
    tx_id = transaction.get("id") or str(uuid.uuid4())
    created_at = transaction.get("created_at") or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    user_id = str(transaction["user_id"]).strip()
    amount = int(transaction["amount"])
    historical_average = int(transaction["historical_average"])
    destination_new = 1 if transaction["destination_new"] else 0
    transfers_10min = int(transaction["transfers_10min"])
    score = int(transaction["score"])
    level = str(transaction["level"])
    reasons_json = json.dumps(transaction.get("reasons", []), ensure_ascii=False)

    conn = _get_connection(db_path)
    try:
        with conn:
            conn.execute(
                """
                INSERT INTO transactions (
                    id, created_at, user_id, amount, historical_average,
                    destination_new, transfers_10min, score, level, reasons
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tx_id,
                    created_at,
                    user_id,
                    amount,
                    historical_average,
                    destination_new,
                    transfers_10min,
                    score,
                    level,
                    reasons_json,
                ),
            )
        return tx_id
    finally:
        conn.close()


def list_transactions(db_path: str, limit: int = 100) -> list[dict]:
    """
    Mengambil daftar transaksi terbaru dari SQLite.
    Limit maksimal record yang ditampilkan (default 100).
    """
    conn = _get_connection(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, created_at, user_id, amount, historical_average,
                   destination_new, transfers_10min, score, level, reasons
            FROM transactions
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        )
        rows = cursor.fetchall()
        
        results = []
        for row in rows:
            results.append({
                "id": row["id"],
                "created_at": row["created_at"],
                "user_id": row["user_id"],
                "amount": row["amount"],
                "historical_average": row["historical_average"],
                "destination_new": bool(row["destination_new"]),
                "transfers_10min": row["transfers_10min"],
                "score": row["score"],
                "level": row["level"],
                "reasons": json.loads(row["reasons"]),
            })
        return results
    finally:
        conn.close()

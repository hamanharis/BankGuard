"""Pengujian unit logika skor risiko BankGuard."""

import pytest
from backend.risk_engine import score_transaction


def test_score_0_rendah():
    res = score_transaction(amount=100000, historical_average=100000, destination_new=False, transfers_10min=1)
    assert res["score"] == 0
    assert res["level"] == "RENDAH"
    assert res["reasons"] == []


def test_score_25_rendah():
    res = score_transaction(amount=100000, historical_average=100000, destination_new=False, transfers_10min=4)
    assert res["score"] == 25
    assert res["level"] == "RENDAH"
    assert res["reasons"] == ["Frekuensi tinggi"]


def test_score_35_rendah():
    res = score_transaction(amount=400000, historical_average=100000, destination_new=False, transfers_10min=1)
    assert res["score"] == 35
    assert res["level"] == "RENDAH"
    assert res["reasons"] == ["Nominal tidak biasa"]


def test_score_40_sedang():
    res = score_transaction(amount=100000, historical_average=100000, destination_new=True, transfers_10min=1)
    assert res["score"] == 40
    assert res["level"] == "SEDANG"
    assert res["reasons"] == ["Rekening tujuan baru"]


def test_score_60_tinggi():
    res = score_transaction(amount=400000, historical_average=100000, destination_new=False, transfers_10min=4)
    assert res["score"] == 60
    assert res["level"] == "TINGGI"
    assert res["reasons"] == ["Nominal tidak biasa", "Frekuensi tinggi"]


def test_score_65_tinggi():
    res = score_transaction(amount=100000, historical_average=100000, destination_new=True, transfers_10min=4)
    assert res["score"] == 65
    assert res["level"] == "TINGGI"
    assert res["reasons"] == ["Rekening tujuan baru", "Frekuensi tinggi"]


def test_score_75_tinggi():
    res = score_transaction(amount=10000000, historical_average=500000, destination_new=True, transfers_10min=1)
    assert res["score"] == 75
    assert res["level"] == "TINGGI"
    assert res["reasons"] == ["Rekening tujuan baru", "Nominal tidak biasa"]


def test_score_100_tinggi():
    res = score_transaction(amount=5000000, historical_average=500000, destination_new=True, transfers_10min=5)
    assert res["score"] == 100
    assert res["level"] == "TINGGI"
    assert res["reasons"] == ["Rekening tujuan baru", "Nominal tidak biasa", "Frekuensi tinggi"]


def test_boundary_exact_3():
    # Tepat 3 kali rata-rata dan tepat 3 transfer tidak boleh menambah skor
    res = score_transaction(amount=300000, historical_average=100000, destination_new=False, transfers_10min=3)
    assert res["score"] == 0
    assert res["level"] == "RENDAH"
    assert res["reasons"] == []


def test_invalid_inputs():
    with pytest.raises(ValueError):
        score_transaction("100000", 100000, False, 1)
    with pytest.raises(ValueError):
        score_transaction(100000, "100000", False, 1)
    with pytest.raises(ValueError):
        score_transaction(100000, 100000, "true", 1)
    with pytest.raises(ValueError):
        score_transaction(100000, 100000, False, "1")
    with pytest.raises(ValueError):
        score_transaction(0, 100000, False, 1)
    with pytest.raises(ValueError):
        score_transaction(10**13, 100000, False, 1)

"""Mesin kalkulasi skor risiko transaksi BankGuard."""

def score_transaction(amount, historical_average, destination_new, transfers_10min) -> dict:
    """
    Menghitung skor risiko berdasarkan aturan transaksi fiktif.
    - amount: integer rupiah 1..10^12
    - historical_average: integer rupiah 1..10^12
    - destination_new: boolean true/false
    - transfers_10min: integer 1..10^6
    Mengembalikan dict berisi score (int), level (str: RENDAH/SEDANG/TINGGI), reasons (list[str]).
    Raises ValueError jika tipe data atau batas nilai tidak sesuai.
    """
    if not isinstance(destination_new, bool):
        raise ValueError("destination_new harus berupa boolean.")
    
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 1 or amount > 10**12:
        raise ValueError("amount harus berupa bilangan bulat antara 1 dan 10^12.")
        
    if isinstance(historical_average, bool) or not isinstance(historical_average, int) or historical_average < 1 or historical_average > 10**12:
        raise ValueError("historical_average harus berupa bilangan bulat antara 1 dan 10^12.")
        
    if isinstance(transfers_10min, bool) or not isinstance(transfers_10min, int) or transfers_10min < 1 or transfers_10min > 10**6:
        raise ValueError("transfers_10min harus berupa bilangan bulat antara 1 dan 10^6.")

    score = 0
    reasons = []

    # 1. Rekening tujuan baru (+40)
    if destination_new:
        score += 40
        reasons.append("Rekening tujuan baru")

    # 2. Nominal tidak biasa (+35 jika > 3 kali rata-rata; tepat 3 tidak menambah skor)
    if amount > 3 * historical_average:
        score += 35
        reasons.append("Nominal tidak biasa")

    # 3. Frekuensi tinggi (+25 jika > 3 transfer dalam 10 menit; tepat 3 tidak menambah skor)
    if transfers_10min > 3:
        score += 25
        reasons.append("Frekuensi tinggi")

    if score >= 60:
        level = "TINGGI"
    elif score >= 40:
        level = "SEDANG"
    else:
        level = "RENDAH"

    return {
        "score": score,
        "level": level,
        "reasons": reasons,
    }

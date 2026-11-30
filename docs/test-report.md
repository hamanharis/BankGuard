# Laporan Pengujian BankGuard

Rincian kasus pengujian otomatis dan status verifikasi sistem BankGuard.

| Kasus | Target | Berkas / Metrik | Status |
|---|---|---|---|
| Unit Test Skor Risiko (8 Kombinasi) | Skor 0, 25, 35, 40, 60, 65, 75, 100 dan validasi batas | `tests/test_risk.py` | Siap dijalankan (`pytest`) |
| API Session & CSRF Token | GET `/api/session` menghasilkan token acak dan status unauth | `tests/test_api.py::test_session_initial` | Siap dijalankan (`pytest`) |
| API Login & Proteksi CSRF | POST `/api/login` menolak tanpa CSRF (403), password salah (401), sukses (200) | `tests/test_api.py::test_login_flow` | Siap dijalankan (`pytest`) |
| Analisis Transaksi TX-001 | Skor 75 TINGGI dengan alasan "Rekening tujuan baru" dan "Nominal tidak biasa" | `tests/test_api.py` & `risk_engine.py` | Terverifikasi dalam rancangan test |
| Proteksi Rute Transaksi | Akses GET & POST `/api/transactions` ditolak (401) tanpa login | `tests/test_api.py` | Siap dijalankan (`pytest`) |
| Route Navigation Guard Frontend | Halaman `/dashboard` dan `/simulator` mengarahkan ke `/login` jika belum ada sesi | `frontend/src/router/index.js` | Terintegrasi |
| Build Frontend (Vite) | Kompilasi bundle siap saji ke `frontend/dist` | `npm run build` | Siap dijalankan di env Node.js 22+ |
| Nginx Reverse Proxy /api/health | Meneruskan port 80 ke Gunicorn 127.0.0.1:8000 | `infrastructure/nginx.conf` | Siap dideploy pada VM |
| Otomasi 3 VM VirtualBox | BankGuard-01, 02, 03 aktif dengan port NAT 8081-8083 | `infrastructure/clone.ps1` | Siap dieksekusi di host |

# Catatan pengerjaan
Arsitektur telah disesuaikan menjadi Vue 3 + Flask REST API + SQLite lokal per VM. Semua modul backend, pengujian, frontend terintegrasi, dan skrip kloning infrastruktur telah selesai diimplementasikan.

| Tanggal | Peran | Pekerjaan | Kendala/solusi | Bukti |
|---|---|---|---|---|
| 2026-11-30 | Database | Pembuatan skema SQLite `transactions` dan modul `database.py` (`init_db`, `save_transaction`, `list_transactions`) | Menggunakan parameterized SQL query, format ISO UTC, dan JSON encoding untuk kolom reasons. | `backend/schema.sql`, `backend/database.py` |
| 2026-11-30 | Backend | Pembuatan mesin risiko `risk_engine.py` (8 kombinasi aturan) dan Flask REST API `app.py` | Validasi tipe ketat, CSRF header double-submit, cookie session HttpOnly, hashing password Werkzeug, status kode 200/201/400/401/403/415/503. | `backend/risk_engine.py`, `backend/app.py` |
| 2026-11-30 | QA | Pembuatan pengujian otomatis unit skor risiko dan integrasi API Flask | Mencakup 8 kombinasi skor, batas tepat 3 kali / 3 transfer, proteksi CSRF, alur login/logout, dan isolasi DB sementara. | `tests/test_risk.py`, `tests/test_api.py` |
| 2026-11-30 | Frontend | Integrasi `api.js` in-memory CSRF & session state, Route Guards, penyambungan `LoginView.vue`, `DashboardView.vue`, `SimulatorView.vue`, serta modularisasi `Navbar.vue` & `Sidebar.vue` | Menghapus seluruh data mock; menghubungkan fetch reactive ke endpoint backend dan sinkronisasi nama instance dinamis. | `frontend/src/` |
| 2026-11-30 | Infrastruktur | Pembuatan skrip PowerShell kloning otomatis VirtualBox | Menggunakan `VBoxManage` untuk Full Clone 3 VM, regenerasi MAC address otomatis, dan pemetaan port NAT 8081-8083. | `infrastructure/clone.ps1` |

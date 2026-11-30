# Panduan Langkah Lanjutan — BankGuard (Kelompok 3)

Dokumen ini berisi panduan teknis langkah demi langkah untuk melanjutkan proyek BankGuard setelah seluruh kode backend, database, frontend, dan unit test selesai dibuat. Alur ini mencakup proses **Build Frontend**, **Automated Testing**, **Setup VM Template Ubuntu**, **Full Clone ke 3 VM**, hingga **Validasi Skenario Demo**.

---

## Daftar Isi
1. [Langkah 1: Persiapan Environment & Build Frontend di Komputer Pengembang](#langkah-1-persiapan-environment--build-frontend-di-komputer-pengembang)
2. [Langkah 2: Setup VM Template (Ubuntu Server 24.04 LTS)](#langkah-2-setup-vm-template-ubuntu-server-2404-lts)
3. [Langkah 3: Penggandaan VM (Full Clone ke 3 VM)](#langkah-3-penggandaan-vm-full-clone-ke-3-vm)
4. [Langkah 4: Pengujian Multi-VM & Validasi Skenario Demo](#langkah-4-pengujian-multi-vm--validasi-skenario-demo)
5. [Checklist Final Sebelum Presentasi](#checklist-final-sebelum-presentasi)

---

## Langkah 1: Persiapan Environment & Build Frontend di Komputer Pengembang

Sebelum aplikasi disalin ke server VM Ubuntu, file *production build* frontend (`dist`) harus dikompilasi terlebih dahulu di laptop pengembang.

### 1.1 Siapkan File Konfigurasi `.env` Lokal
Buat file bernama `.env` di folder root proyek (`C:\BG\.env`) dengan isi berikut:
```ini
BANKGUARD_SECRET_KEY=kunci-rahasia-demo-lokal-acak-12345
BANKGUARD_DEMO_USER=petugas
BANKGUARD_DEMO_PASSWORD_HASH=scrypt:32768:8:1$v1v7bY5z7H9w$945ec37d6e872c67676747bb7712ba627448d3db0c58e727e53f19154f8b00ba8462a6e902b9f697420e6dc3599a80e159048a6058e388147d10e53a516bb5f2
BANKGUARD_DB_PATH=instance/bankguard.sqlite3
BANKGUARD_COOKIE_SECURE=0
BANKGUARD_INSTANCE_NAME=BankGuard-01
```
> **Catatan Kredensial Demo:**
> * Username: `petugas`
> * Password: `petugas123` *(hash di atas adalah hasil enkripsi scrypt Werkzeug)*

### 1.2 Instal Dependensi & Bangun File Frontend
Pastikan **Node.js versi 22.18+** sudah terpasang di komputer Anda. Buka terminal (PowerShell / Command Prompt), masuk ke direktori `frontend`:
```bash
cd C:\BG\frontend
npm install
npm run build
```
* **Hasil:** Folder `frontend/dist` akan dibuat secara otomatis, berisi `index.html`, aset JavaScript, dan CSS yang siap disajikan oleh Nginx.

### 1.3 Jalankan Pengujian Otomatis (QA Test Suite)
Dari root proyek `C:\BG` (pastikan Python 3.12 dan pytest aktif di virtual environment):
```powershell
pytest
```
* **Target Kelulusan:**
  * `tests/test_risk.py`: 8 variasi kombinasi skor risiko (0, 25, 35, 40, 60, 65, 75, 100) dan validasi batas input harus lulus.
  * `tests/test_api.py`: Endpoint health check, inisialisasi sesi, proteksi token CSRF, alur login/logout, dan CRUD transaksi harus lulus.

---

## Langkah 2: Setup VM Template (Ubuntu Server 24.04 LTS)

### 2.1 Spesifikasi VM Template di VirtualBox
* **Nama VM:** `BankGuard-Template`
* **Sistem Operasi:** Ubuntu Server 24.04 LTS (64-bit)
* **Memori (RAM):** 2048 MB (2 GB)
* **Prosesor:** 2 vCPU
* **Hard Disk:** Dynamic VDI 15 GB
* **Jaringan (Network):** Adapter 1 diatur ke mode **NAT**

### 2.2 Salin Proyek ke VM
Salin folder proyek `C:\BG` (termasuk folder `frontend/dist` hasil build) ke dalam VM menggunakan SCP atau Git/Shared Folder:
```bash
# Contoh perintah SCP dari laptop ke VM:
scp -r C:\BG username@<IP-VM>:~/BankGuard-Perbankan
```

### 2.3 Jalankan Skrip Persiapan Server
Masuk ke terminal Ubuntu VM, buka direktori repo, lalu jalankan:
```bash
cd ~/BankGuard-Perbankan
sudo bash infrastructure/setup.sh
```
*Skrip ini akan menginstal Python3 venv, Nginx, membuat akun sistem `bankguard`, menyalin file ke `/opt/bankguard`, dan mengatur perizinan.*

### 2.4 Konfigurasi File Environment Server VM
Buat file environment khusus VM:
```bash
sudo nano /etc/bankguard/bankguard.env
```
Isi konfigurasi produksi VM:
```ini
BANKGUARD_SECRET_KEY=rahasia-vm-template-kunci-unik-987654321
BANKGUARD_DEMO_USER=petugas
BANKGUARD_DEMO_PASSWORD_HASH=scrypt:32768:8:1$v1v7bY5z7H9w$945ec37d6e872c67676747bb7712ba627448d3db0c58e727e53f19154f8b00ba8462a6e902b9f697420e6dc3599a80e159048a6058e388147d10e53a516bb5f2
BANKGUARD_DB_PATH=/var/lib/bankguard/bankguard.sqlite3
BANKGUARD_COOKIE_SECURE=0
BANKGUARD_INSTANCE_NAME=BankGuard-Template
```
Kunci izin file:
```bash
sudo chmod 600 /etc/bankguard/bankguard.env
sudo chown bankguard:bankguard /etc/bankguard/bankguard.env
```

### 2.5 Aktifkan Nginx & Service Backend
1. Aktifkan konfigurasi Nginx:
   ```bash
   sudo ln -sf /etc/nginx/sites-available/bankguard /etc/nginx/sites-enabled/bankguard
   sudo rm -f /etc/nginx/sites-enabled/default
   sudo nginx -t
   sudo systemctl reload nginx
   ```
2. Nyalakan service BankGuard:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable --now bankguard
   ```
3. Uji kesehatan API dari dalam VM:
   ```bash
   curl -s http://127.0.0.1/api/health
   # Respon yang diharapkan: {"instance":"BankGuard-Template","status":"ok"}
   ```

---

## Langkah 3: Penggandaan VM (Full Clone ke 3 VM)

Setelah VM Template berhasil berjalan normal, matikan VM sebelum proses penggandaan.

### 3.1 Matikan VM Template
Di dalam terminal VM:
```bash
sudo poweroff
```

### 3.2 Jalankan Skrip Kloning Otomatis dari Laptop
Buka PowerShell di laptop host (Run as Administrator), arahkan ke root proyek:
```powershell
cd C:\BG
.\infrastructure\clone.ps1 -TemplateName "BankGuard-Template"
```
Skrip ini secara otomatis akan:
1. Melakukan **Full Clone** menghasilkan 3 VM baru: `BankGuard-01`, `BankGuard-02`, dan `BankGuard-03`.
2. Mengacak ulang MAC address setiap antarmuka jaringan agar tidak bentrok.
3. Mengonfigurasi NAT Port Forwarding:
   * **BankGuard-01:** Host Port `8081` $\to$ Guest Port `80`
   * **BankGuard-02:** Host Port `8082` $\to$ Guest Port `80`
   * **BankGuard-03:** Host Port `8083` $\to$ Guest Port `80`

### 3.3 Penyesuaian Identitas pada Masing-Masing VM
Nyalakan ketiga VM di VirtualBox Manager, lalu lakukan penyesuaian pada masing-masing VM:

#### Pada VM BankGuard-01:
```bash
sudo hostnamectl set-hostname BankGuard-01
sudo rm -f /etc/machine-id && sudo systemd-machine-id-setup
sudo sed -i 's/BankGuard-Template/BankGuard-01/g' /etc/bankguard/bankguard.env
sudo systemctl restart bankguard
```

#### Pada VM BankGuard-02:
```bash
sudo hostnamectl set-hostname BankGuard-02
sudo rm -f /etc/machine-id && sudo systemd-machine-id-setup
sudo sed -i 's/BankGuard-Template/BankGuard-02/g' /etc/bankguard/bankguard.env
sudo systemctl restart bankguard
```

#### Pada VM BankGuard-03:
```bash
sudo hostnamectl set-hostname BankGuard-03
sudo rm -f /etc/machine-id && sudo systemd-machine-id-setup
sudo sed -i 's/BankGuard-Template/BankGuard-03/g' /etc/bankguard/bankguard.env
sudo systemctl restart bankguard
```

---

## Langkah 4: Pengujian Multi-VM & Validasi Skenario Demo

### 4.1 Uji Akses dari Browser Host (Laptop)
Buka peramban di laptop Anda dengan membuka 3 tab sekaligus:
* `http://localhost:8081` $\to$ Membuka aplikasi BankGuard-01
* `http://localhost:8082` $\to$ Membuka aplikasi BankGuard-02
* `http://localhost:8083` $\to$ Membuka aplikasi BankGuard-03

Periksa apakah lencana nama instance di pojok kanan atas menunjukkan nama VM masing-masing (`BankGuard-01`, `BankGuard-02`, `BankGuard-03`).

### 4.2 Skenario Demo Utama (Simulasi Transaksi TX-001)
1. **Login:**
   * Username: `petugas`
   * Password: `petugas123`
2. **Kirim Transaksi Fiktif:**
   * Masuk ke menu **Simulator**.
   * Klik tombol **Isi contoh** (Data terisi otomatis: Nominal Rp10.000.000, Rata-rata historis Rp500.000, Rekening tujuan baru: Ya, Frekuensi 10 menit: 1).
   * Klik tombol **Analisis transaksi**.
3. **Verifikasi Hasil:**
   * Kartu skor risiko menunjukkan **75 / 100** berwarna **Merah (TINGGI)**.
   * Muncul dua indikator alasan:
     1. *"Rekening tujuan baru"* (+40)
     2. *"Nominal tidak biasa"* (+35)
   * Teks keterangan: *"Dianalisis oleh BankGuard-01"*.
4. **Verifikasi Persistensi Data:**
   * Masuk ke menu **Dashboard**.
   * Pastikan total transaksi bertambah dan record transaksi baru muncul di riwayat transaksi serta grafik diagram batang.
   * Buka VM lain (misal `http://localhost:8082`) $\to$ Pastikan transaksi tidak saling bercampur (karena masing-masing VM memiliki basis data SQLite lokal sendiri).

### 4.3 Uji Akses Lintas Perangkat (Smartphone / Laptop Lain di LAN)
1. Dapatkan alamat IP laptop host di jaringan WiFi yang sama:
   ```powershell
   ipconfig
   # Contoh IPv4: 192.168.1.15
   ```
2. Dari browser ponsel yang terhubung ke WiFi yang sama, buka:
   * `http://192.168.1.15:8081`
3. Pastikan tampilan responsif mobile (navigasi di bagian bawah layar) berjalan dengan baik dan login dapat dilakukan.

---

## Checklist Final Sebelum Presentasi

- [ ] Seluruh pengujian otomatis `pytest` berstatus lulus 100%.
- [ ] Folder `frontend/dist` berhasil dibangun via `npm run build`.
- [ ] Tiga VM (`BankGuard-01`, `BankGuard-02`, `BankGuard-03`) aktif bersamaan di VirtualBox.
- [ ] Tangkapan layar (*screenshot*) bukti 3 VM aktif berjalan simultan.
- [ ] Tangkapan layar simulasi transaksi skor 75 TINGGI.
- [ ] Tangkapan layar pembukaan aplikasi dari peramban smartphone di jaringan LAN yang sama.
- [ ] Slide presentasi PPT/PDF siap (maksimal 10 menit presentasi + 3–5 menit tanya jawab).
- [ ] Matikan ketiga VM (`sudo poweroff`) setelah sesi demo selesai untuk menghemat penggunaan memori host.

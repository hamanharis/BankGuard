<#
.SYNOPSIS
    Skrip otomatisasi Full Clone VirtualBox untuk BankGuard (Kelompok 3).
.DESCRIPTION
    Menggandakan template VM Ubuntu Server menjadi BankGuard-01, BankGuard-02, dan BankGuard-03
    dengan MAC address baru dan konfigurasi port forwarding unik (8081, 8082, 8083).
#>

[CmdletBinding()]
param (
    [string]$TemplateName = "BankGuard-Template",
    [string[]]$CloneNames = @("BankGuard-01", "BankGuard-02", "BankGuard-03"),
    [int[]]$HostPorts = @(8081, 8082, 8083),
    [string]$VBoxManage = "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
)

# 1. Validasi keberadaan VBoxManage
if (-not (Test-Path $VBoxManage)) {
    $vboxCmd = Get-Command "VBoxManage" -ErrorAction SilentlyContinue
    if ($vboxCmd) {
        $VBoxManage = $vboxCmd.Source
    } else {
        Write-Error "VBoxManage.exe tidak ditemukan di '$VBoxManage' atau sistem PATH."
        exit 1
    }
}

Write-Host "Menggunakan VBoxManage: $VBoxManage" -ForegroundColor Cyan

# 2. Periksa apakah VM Template terdaftar
$vms = & $VBoxManage list vms
if ($vms -notmatch "`"$TemplateName`"") {
    Write-Warning "VM Template '$TemplateName' belum terdaftar di VirtualBox."
    Write-Host "Daftar VM yang tersedia:"
    Write-Host $vms
    Write-Host "`nSilakan pastikan nama VM template sesuai, atau jalankan dengan parameter: .\clone.ps1 -TemplateName 'NamaVMTemplateAnda'"
    exit 1
}

# 3. Pastikan VM Template dalam keadaan mati (powered off)
$runningVMs = & $VBoxManage list runningvms
if ($runningVMs -match "`"$TemplateName`"") {
    Write-Host "Mematikan VM template '$TemplateName' secara aman..." -ForegroundColor Yellow
    & $VBoxManage controlvm $TemplateName acpipowerbutton
    Start-Sleep -Seconds 5
}

# 4. Lakukan proses Full Clone untuk setiap clone
for ($i = 0; $i -lt $CloneNames.Length; $i++) {
    $clone = $CloneNames[$i]
    $port = $HostPorts[$i]

    Write-Host "`n==========================================" -ForegroundColor Green
    Write-Host "Memproses Kloning: $clone (Port Host: $port -> Guest 80)" -ForegroundColor Green
    Write-Host "==========================================" -ForegroundColor Green

    # Periksa apakah clone sudah ada
    if ($vms -match "`"$clone`"") {
        Write-Warning "VM '$clone' sudah ada. Melewati proses kloning."
    } else {
        Write-Host "Menjalankan Full Clone dari '$TemplateName' ke '$clone'..."
        & $VBoxManage clonevm $TemplateName --name $clone --register --mode all
        if ($LASTEXITCODE -ne 0) {
            Write-Error "Gagal melakukan clone VM '$clone'."
            continue
        }

        # Regenerasi MAC Address agar unik
        Write-Host "Mengatur ulang MAC address adaptor jaringan..."
        & $VBoxManage modifyvm $clone --macaddress1 auto
    }

    # Atur Port Forwarding NAT
    Write-Host "Mengonfigurasi NAT Port Forwarding: Host $port -> Guest 80..."
    # Hapus aturan lama jika ada
    & $VBoxManage modifyvm $clone --natpf1 delete "bankguard-http" 2>$null
    & $VBoxManage modifyvm $clone --natpf1 "bankguard-http,tcp,,$port,,80"

    Write-Host "Pengaturan untuk $clone selesai." -ForegroundColor Cyan
}

Write-Host "`nProses kloning selesai!" -ForegroundColor Green
Write-Host "Langkah selanjutnya pada setiap VM setelah dinyalakan:" -ForegroundColor Yellow
Write-Host "1. Ubah hostname di VM (sudo hostnamectl set-hostname <Nama-VM>)"
Write-Host "2. Reset machine-id (sudo rm -f /etc/machine-id && sudo systemd-machine-id-setup)"
Write-Host "3. Perbarui /etc/bankguard/bankguard.env dengan BANKGUARD_INSTANCE_NAME dan secret key unik"
Write-Host "4. Jalankan: sudo systemctl restart bankguard nginx"

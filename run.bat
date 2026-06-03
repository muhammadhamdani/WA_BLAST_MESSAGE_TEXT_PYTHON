@echo off
setlocal

title WhatsApp Blasting Message

cd /d "%~dp0"

echo ==================================================
echo          WHATSAPP BLASTING APPLICATION
echo ==================================================
echo.

echo [STEP 1/6] Memeriksa Python...
python --version >nul 2>&1

if errorlevel 1 (
    echo.
    echo [ERROR] Python tidak ditemukan.
    echo Silakan install Python terlebih dahulu.
    echo.
    pause
    exit /b 1
)

echo [OK] Python ditemukan.
echo.

echo [STEP 2/6] Memeriksa Virtual Environment...

if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
    echo [OK] Virtual Environment aktif.
) else (
    echo [INFO] Virtual Environment tidak ditemukan.
)

echo.

echo [STEP 3/6] Membuat folder log...

if not exist logs (
    mkdir logs
    echo [OK] Folder logs berhasil dibuat.
) else (
    echo [OK] Folder logs sudah tersedia.
)

echo.

echo [STEP 4/6] Menyiapkan file log...

for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do (
    set DATETIME=%%i
)

set LOGFILE=logs\blast_%DATETIME%.log

echo [OK] Log File:
echo %LOGFILE%
echo.

echo [STEP 5/6] Menginstall / memeriksa dependency...
echo.

pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo [ERROR] Gagal menginstall dependency.
    pause
    exit /b 1
)

echo.
echo [OK] Dependency siap digunakan.
echo.

echo [STEP 6/6] Menjalankan proses blasting...
echo ==================================================
echo.

python blast.py

set EXIT_CODE=%ERRORLEVEL%

echo.
echo ==================================================
echo               PROSES SELESAI
echo ==================================================
echo.

echo Ringkasan:
echo ------------------------------------------
echo Exit Code : %EXIT_CODE%
echo Log File  : %LOGFILE%
echo ------------------------------------------

if %EXIT_CODE% neq 0 (
    echo.
    echo [WARNING] Program selesai dengan error.
) else (
    echo.
    echo [SUCCESS] Program selesai tanpa error.
)

echo.
pause
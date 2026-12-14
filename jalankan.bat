@echo off
setlocal
cd /d "%~dp0"
title Churn Predictor
echo ============================================
echo   Churn Predictor - menyiapkan dan menjalankan
echo ============================================

where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo [GAGAL] Python tidak ditemukan. Pasang Python 3.11 atau lebih baru dari python.org
  echo         dan centang "Add Python to PATH" saat instalasi.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo.
  echo [1/4] Membuat lingkungan virtual...
  python -m venv .venv
  if errorlevel 1 ( echo [GAGAL] Tidak bisa membuat lingkungan virtual. & pause & exit /b 1 )
) else (
  echo [1/4] Lingkungan virtual sudah ada.
)

echo.
echo [2/4] Memasang library (pertama kali bisa beberapa menit)...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 ( echo [GAGAL] Pemasangan library gagal. Kirim pesan error di atas ke pembuat. & pause & exit /b 1 )

if not exist ".venv\model_siap.txt" (
  echo.
  echo [3/4] Membuat model dengan library di komputer ini...
  ".venv\Scripts\python.exe" train_model.py
  if errorlevel 1 ( echo [GAGAL] Pembuatan model gagal. & pause & exit /b 1 )
  echo ok> ".venv\model_siap.txt"
) else (
  echo [3/4] Model sudah siap.
)

echo.
echo [4/4] Menjalankan aplikasi di http://127.0.0.1:8000
echo       Browser akan terbuka otomatis. Tutup jendela ini untuk menghentikan aplikasi.
start "" cmd /c "timeout /t 4 >nul & start http://127.0.0.1:8000"
".venv\Scripts\python.exe" -m uvicorn app.main:app
pause

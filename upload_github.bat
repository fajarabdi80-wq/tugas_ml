@echo off
setlocal
cd /d "%~dp0"
title Upload ke GitHub
echo ============================================
echo   Upload aplikasi ke GitHub (folder ikut terbawa)
echo ============================================

where git >nul 2>nul
if errorlevel 1 (
  echo.
  echo [GAGAL] Git belum terpasang.
  echo         Pasang dari https://git-scm.com/download/win ^(klik Next terus^),
  echo         lalu jalankan file ini lagi.
  pause
  exit /b 1
)

echo.
echo Buka repository Anda di GitHub, klik tombol hijau "Code", salin alamat HTTPS-nya.
echo Contoh: https://github.com/fajarabdi80-wq/churn-predictor.git
echo.
set "REPO="
set /p REPO=Tempel alamat repository di sini lalu tekan Enter: 
if not defined REPO ( echo [GAGAL] Alamat kosong. & pause & exit /b 1 )

if not exist ".git" git init
git branch -M main

set "GUN="
for /f "delims=" %%i in ('git config user.name') do set "GUN=%%i"
if not defined GUN (
  set /p GUN=Nama Anda: 
  git config user.name "%GUN%"
)
set "GUE="
for /f "delims=" %%i in ('git config user.email') do set "GUE=%%i"
if not defined GUE (
  set /p GUE=Email akun GitHub Anda: 
  git config user.email "%GUE%"
)

echo.
echo Menyiapkan file...
git add .
git commit -m "Aplikasi churn predictor"

git remote remove origin >nul 2>nul
git remote add origin "%REPO%"

echo.
echo Mengunggah ke GitHub. Jika jendela browser muncul, login lalu izinkan.
git push -u origin main --force
if errorlevel 1 (
  echo.
  echo [GAGAL] Unggahan gagal. Kirim screenshot pesan di atas ke pembuat.
  pause
  exit /b 1
)

echo.
echo [BERHASIL] Selesai. Refresh halaman repository di GitHub.
pause

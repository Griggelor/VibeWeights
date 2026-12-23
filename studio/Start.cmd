@echo off
setlocal
cd /d "%~dp0"
if not exist "runtime\python.exe" (
  echo Bitte das gesamte ZIP-Archiv in einen eigenen Ordner entpacken.
  pause
  exit /b 1
)
title VibeWeights Studio - PT11BB
echo VibeWeights Studio startet lokal. Dieses Fenster bitte offen lassen.
"runtime\python.exe" -B -X utf8 "scripts\studio11ay.py"
if errorlevel 1 pause

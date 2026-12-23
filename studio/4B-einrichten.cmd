@echo off
setlocal
cd /d "%~dp0"
echo Optionaler Download von Qwen3-Embedding-4B von huggingface.co
echo Rund 8,1 GB. Bitte 10 GB freien Speicher vorsehen.
echo Dieses Fenster vor dem Download zum Abbrechen schliessen.
pause
"runtime\python.exe" -B -X utf8 "scripts\install11az.py"
if errorlevel 1 echo Installation fehlgeschlagen. Das kleine Studio bleibt nutzbar.
pause

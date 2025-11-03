@echo off
echo ================================
echo       Building BC Launcher
echo ================================

python -m nuitka ^
  --mode=standalone ^
  --windows-icon-from-ico=icons/icon-512.png ^
  --output-dir=build ^
  --remove-output ^
  --follow-imports ^
  --windows-console-mode=disable ^
  main.py

echo.
echo ================================
echo              DONE
echo ================================
pause

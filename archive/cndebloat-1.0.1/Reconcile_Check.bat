@echo off
cd /d "%~dp0"
echo Drift check only (DRY RUN). Nothing on the device changes.
py -3 tool\cndebloat.py reconcile
pause

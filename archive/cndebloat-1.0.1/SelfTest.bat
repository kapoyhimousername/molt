@echo off
cd /d "%~dp0"
py -3 tool\cndebloat.py selftest
pause

@echo off
cd /d "%~dp0"
py -3 -m venv .venv || goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
.venv\Scripts\python.exe pipeline.py || goto fail
.venv\Scripts\python.exe -m unittest discover -s tests -v || goto fail
echo Setup complete. Double-click start_dashboard.bat.
pause
exit /b 0
:fail
echo Setup failed. Review the error above; see README.md.
pause
exit /b 1

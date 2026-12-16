@echo off
cd /d "%~dp0"
py -3.11 -m venv .venv || exit /b 1
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip || exit /b 1
python -m pip install -r requirements.txt || exit /b 1
python main.py --download-model || exit /b 1
 echo Setup complete. Run run_windows.bat
pause

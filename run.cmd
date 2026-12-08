@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  python -m venv .venv || exit /b 1
)
.venv\Scripts\python -c "import fastapi,uvicorn" >nul 2>nul
if errorlevel 1 (
  if exist tools\wheels\pydantic_core-*.whl (
    .venv\Scripts\python -m pip install --no-index --find-links tools\wheels -r 03_src\requirements.txt || exit /b 1
  ) else (
    .venv\Scripts\python -m pip install -r 03_src\requirements.txt || exit /b 1
  )
)
.venv\Scripts\python 03_src\projection.py || exit /b 1
echo Open http://127.0.0.1:8765 in your browser. Press Ctrl+C here to stop.
.venv\Scripts\python -m uvicorn app:app --app-dir 03_src --host 127.0.0.1 --port 8765


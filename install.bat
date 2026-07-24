@echo off
setlocal
cd /d C:\Users\slig_ma\crewai-next

echo [1/3] Creating venv...
if exist .venv rmdir /s /q .venv
uv venv

echo [2/3] Installing CrewAI + deps (this may take 5-10 minutes)...
.venv\Scripts\python.exe -m pip install -e ".[dev]"

echo [3/3] Verifying install...
.venv\Scripts\python.exe -c "import crewai; print('CrewAI', crewai.__version__)"

echo.
echo Done. Run with: .venv\Scripts\python.exe src\main.py
pause

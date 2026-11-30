@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ==================================================
echo   HE THONG TRA CUU THONG TIN TIEU THUONG
echo ==================================================

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [LOI] May chua cai Python. Vui long cai Python 3.9+ truoc.
    pause
    exit /b
)

if not exist ".venv\Scripts\python.exe" (
    echo Dang khoi tao moi truong lan dau, vui long doi...
    python -m venv .venv
    call ".venv\Scripts\activate.bat"
    pip install -r requirements.txt
) else (
    call ".venv\Scripts\activate.bat"
)

echo Dang mo trinh duyet tra cuu...
start "" http://localhost:8502
streamlit run app.py --server.address 0.0.0.0 --server.port 8502

pause
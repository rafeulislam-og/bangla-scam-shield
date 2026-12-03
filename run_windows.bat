@echo off
setlocal
cd /d "%~dp0"

echo ====================================================================
echo   BANGLA SCAM SHIELD - Local Launcher
echo   SPOT THE TRAP. BEFORE YOU TAP.  ^|  Developed by RAFEUL
echo ====================================================================

set "PATH=%LOCALAPPDATA%\Programs\nodejs;%PATH%"

if not exist ".venv\Scripts\python.exe" (
    echo [INFO] Virtual environment not found. Running setup_windows.bat first...
    call setup_windows.bat
    if errorlevel 1 exit /b 1
)

if not exist "models\scam_shield_model.joblib" (
    echo [INFO] Local ML model not found. Training model now...
    ".venv\Scripts\python.exe" -m backend.ml.datasets --download --prepare
    ".venv\Scripts\python.exe" -m backend.ml.train
    if errorlevel 1 exit /b 1
)

echo [1/2] Starting local FastAPI ML backend on http://127.0.0.1:8000 ...
start "Bangla Scam Shield - Backend API" cmd /k "cd /d "%~dp0" && .venv\Scripts\uvicorn.exe backend.app.main:app --host 127.0.0.1 --port 8000"

timeout /t 3 /nobreak >nul

echo [2/2] Starting local React frontend on http://127.0.0.1:5173 ...
start "Bangla Scam Shield - Frontend UI" cmd /k "cd /d "%~dp0frontend" && set PATH=%LOCALAPPDATA%\Programs\nodejs;%PATH% && npm.cmd run dev"

echo.
echo ====================================================================
echo   Application URL : http://127.0.0.1:5173
echo   Local API URL   : http://127.0.0.1:8000/api/health
echo   No external AI APIs or API keys required.
echo ====================================================================
endlocal

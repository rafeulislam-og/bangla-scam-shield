@echo off
setlocal
cd /d "%~dp0"

echo ====================================================================
echo   BANGLA SCAM SHIELD - Windows Setup
echo   Developed by RAFEUL
echo ====================================================================

set "PYTHON_BIN=python"
where python >nul 2>&1
if errorlevel 1 (
    if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
        set "PYTHON_BIN=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    ) else (
        echo [ERROR] Python 3.11+ was not found. Please install Python 3.11+ first.
        exit /b 1
    )
)

set "PATH=%LOCALAPPDATA%\Programs\nodejs;%PATH%"
where npm.cmd >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js / npm was not found. Please install Node.js LTS first.
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/4] Creating Python virtual environment...
    "%PYTHON_BIN%" -m venv .venv
    if errorlevel 1 exit /b 1
)

echo [2/4] Installing Python dependencies...
".venv\Scripts\pip.exe" install -r requirements.txt
if errorlevel 1 exit /b 1

echo [3/4] Installing frontend dependencies...
pushd frontend
call npm.cmd install
if errorlevel 1 (
    popd
    exit /b 1
)
popd

if not exist "models\scam_shield_model.joblib" (
    echo [4/4] Downloading genuine datasets and training local ML model...
    ".venv\Scripts\python.exe" -m backend.ml.datasets --download --prepare
    if errorlevel 1 exit /b 1
    ".venv\Scripts\python.exe" -m backend.ml.train
    if errorlevel 1 exit /b 1
) else (
    echo [4/4] Local ML model artifact already present in models\scam_shield_model.joblib
)

echo.
echo Setup complete! Run run_windows.bat to start Bangla Scam Shield locally.
endlocal

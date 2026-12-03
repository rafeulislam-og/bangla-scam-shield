$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$env:PATH = "$env:LOCALAPPDATA\Programs\nodejs;" + $env:PATH

Write-Host "====================================================================" -ForegroundColor DarkRed
Write-Host "  BANGLA SCAM SHIELD - PowerShell Dev Launcher" -ForegroundColor White
Write-Host "  SPOT THE TRAP. BEFORE YOU TAP. | Developed by RAFEUL" -ForegroundColor Gray
Write-Host "====================================================================" -ForegroundColor DarkRed

if (-not (Test-Path ".\.venv\Scripts\python.exe")) {
    throw "Python virtual environment not found. Run .\setup_windows.bat first."
}

if (-not (Test-Path ".\models\scam_shield_model.joblib")) {
    Write-Host "Local ML model not found. Running dataset preparation & model training..." -ForegroundColor Yellow
    .\.venv\Scripts\python.exe -m backend.ml.datasets --download --prepare
    .\.venv\Scripts\python.exe -m backend.ml.train
}

Write-Host "Starting FastAPI backend at http://127.0.0.1:8000 ..." -ForegroundColor Cyan
$backend = Start-Process -FilePath ".\.venv\Scripts\uvicorn.exe" -ArgumentList "backend.app.main:app", "--host", "127.0.0.1", "--port", "8000" -PassThru

Start-Sleep -Seconds 2

Write-Host "Starting Vite frontend at http://127.0.0.1:5173 ..." -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop the frontend and backend." -ForegroundColor Gray

try {
    Push-Location ".\frontend"
    npm.cmd run dev
}
finally {
    Pop-Location
    if ($backend -and -not $backend.HasExited) {
        Stop-Process -Id $backend.Id -Force -ErrorAction SilentlyContinue
    }
}

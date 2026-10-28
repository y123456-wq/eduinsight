$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

$url = "http://127.0.0.1:5000/"

try {
    $response = Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 1
    if ($response.StatusCode -eq 200) {
        Write-Host "EduInsight is already running. Opening $url"
        Start-Process $url
        return
    }
} catch {
    # The service is not running yet.
}

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "Python 3 was not found. Install Python and add it to PATH." -ForegroundColor Red
    Read-Host "Press Enter to close"
    exit 1
}

Write-Host "Starting EduInsight..." -ForegroundColor Cyan
Write-Host "Browser URL: $url"
Write-Host "Keep this window open. Press Ctrl+C to stop the service."

$openCommand = "Start-Sleep -Milliseconds 900; Start-Process '$url'"
Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoProfile", "-Command", $openCommand

try {
    & $python.Source "app.py"
    if ($LASTEXITCODE -ne 0) {
        throw "Python exit code: $LASTEXITCODE"
    }
} catch {
    Write-Host "Startup failed: $($_.Exception.Message)" -ForegroundColor Red
    Read-Host "Press Enter to close"
    exit 1
}

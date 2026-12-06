# CanaryGate — run the app and the 40-check end-to-end suite from one PowerShell window.
# Usage (from this folder):  .\run_tests.ps1
$ErrorActionPreference = "Stop"

$project = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $project

$py = Join-Path $project ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $py)) {
    $py = "python"
}

$stdout = Join-Path $project "app.stdout.log"
$stderr = Join-Path $project "app.stderr.log"

$busy = Get-NetTCPConnection -LocalPort 5000 -State Listen -ErrorAction SilentlyContinue
if ($busy) {
    Write-Host "Port 5000 is already in use. Stop the other CanaryGate instance first." -ForegroundColor Red
    exit 1
}

$proc = Start-Process -FilePath $py -ArgumentList "app.py" `
    -WorkingDirectory $project `
    -RedirectStandardOutput $stdout `
    -RedirectStandardError $stderr `
    -PassThru -WindowStyle Hidden

try {
    $ready = $false
    for ($i = 0; $i -lt 40; $i++) {
        Start-Sleep -Milliseconds 500
        try {
            $status = Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/status" -TimeoutSec 2
            if ($status) { $ready = $true; break }
        } catch { }
    }
    if (-not $ready) {
        Write-Host "CanaryGate did not start. See $stderr" -ForegroundColor Red
        if (Test-Path -LiteralPath $stderr) { Get-Content -LiteralPath $stderr }
        exit 1
    }

    Write-Host "CanaryGate is up; running test_e2e.py ..." -ForegroundColor Cyan
    & $py test_e2e.py
    exit $LASTEXITCODE
}
finally {
    # venv python.exe is a redirector on Windows: kill the whole tree so the
    # real Flask child does not keep port 5000.
    if ($proc) {
        & taskkill.exe /PID $proc.Id /T /F 2>$null | Out-Null
    }
}

# Caption Composer - persistent Windows desktop launcher
$ErrorActionPreference = "Stop"
$projectRoot = $PSScriptRoot
Set-Location $projectRoot

$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    $python = (Get-Command python.exe -ErrorAction Stop).Source
}

& $python -c "import flask, flask_cors, yfinance, pandas" 2>$null
if ($LASTEXITCODE -ne 0) {
    & $python -m pip install -r (Join-Path $projectRoot "requirements.txt")
    if ($LASTEXITCODE -ne 0) {
        throw "Could not install Caption Composer dependencies."
    }
}

$server = Start-Process -FilePath $python `
    -ArgumentList @((Join-Path $projectRoot "app.py")) `
    -WorkingDirectory $projectRoot `
    -WindowStyle Hidden `
    -PassThru

$ready = $false
for ($attempt = 0; $attempt -lt 30; $attempt++) {
    if ($server.HasExited) {
        throw "Caption Composer stopped before the web server became ready."
    }

    try {
        $health = Invoke-RestMethod "http://localhost:5000/api/health" -TimeoutSec 2
        if ($health.status -eq "healthy") {
            $ready = $true
            break
        }
    } catch {
        Start-Sleep -Milliseconds 500
    }
}

if (-not $ready) {
    Stop-Process -Id $server.Id -ErrorAction SilentlyContinue
    throw "Caption Composer did not start within 15 seconds."
}

Start-Process "http://localhost:5000"
$server.WaitForExit()

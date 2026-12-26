# Start the S3 Workbench with Live Analysis (real engine) and open it in the browser.
# First start: asks for an operator access code and keeps only its SHA-256 in .s3-live-code.sha256
# (git-ignored). Later starts reuse it. Delete that file to choose a new code.
$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..")
Set-Location $root
$codeFile = if ($env:S3_LIVE_CODE_FILE) { $env:S3_LIVE_CODE_FILE } else { Join-Path $root ".s3-live-code.sha256" }

if (-not (Test-Path $codeFile)) {
    Write-Host "First start: choose an operator access code for Live Analysis."
    Write-Host "You type it in the Live form each time you start a paid run. Only its SHA-256 is saved."
    $secure = Read-Host "Access code" -AsSecureString
    $plain = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure))
    if (-not $plain) { throw "Access code cannot be empty." }
    $bytes = [Text.Encoding]::UTF8.GetBytes($plain)
    $hash = ([BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($bytes)) -replace "-", "").ToLower()
    $plain = $null
    Set-Content -Path $codeFile -Value $hash -Encoding ascii -NoNewline
}

$env:S3_LIVE_ACCESS_CODE_SHA256 = (Get-Content $codeFile -Raw).Trim()
$env:S3_LIVE_ENABLED = "1"
Remove-Item Env:S3_LIVE_ENGINE -ErrorAction SilentlyContinue
$env:PYTHONUTF8 = "1"
$port = if ($env:S3_PORT) { $env:S3_PORT } else { "8501" }

Write-Host ""
Write-Host "S3 Workbench (Live Analysis on): http://localhost:$port"
$perRun = if ($env:S3_LIVE_PER_RUN_USD) { $env:S3_LIVE_PER_RUN_USD } else { "0.27" }
$perDay = if ($env:S3_LIVE_DAILY_USD) { $env:S3_LIVE_DAILY_USD } else { "1.00" }
Write-Host "Per run USD $perRun, per day USD $perDay. Close this window to stop the Workbench."
& "$root\.venv-app\Scripts\python.exe" -m streamlit run app/streamlit_app.py --server.port $port --server.headless false

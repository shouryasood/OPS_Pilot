param([string]$LocalPort = "5433")
$ErrorActionPreference = "Stop"
if ((kubectl config current-context).Trim() -ne "kind-opspilot") { throw "Expected context kind-opspilot." }
$secret = kubectl get secret data-credentials -n data -o json | ConvertFrom-Json
$password = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($secret.data.'app-password'))
$env:OPSPILOT_BACKEND_DATABASE_URL = "postgresql+asyncpg://opspilot_app:$password@127.0.0.1:$LocalPort/opspilot"
Push-Location backend
try { .\.venv\Scripts\python.exe -m alembic -c alembic.ini upgrade head }
finally { Pop-Location; Remove-Item Env:OPSPILOT_BACKEND_DATABASE_URL -ErrorAction SilentlyContinue }

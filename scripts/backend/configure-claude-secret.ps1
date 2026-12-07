[CmdletBinding()]
param()
Write-Warning 'This helper is retained for compatibility. Use configure-ai-provider.ps1 and set OPSPILOT_BACKEND_AI_PROVIDER in .env.'
& (Join-Path $PSScriptRoot 'configure-ai-provider.ps1')
exit $LASTEXITCODE

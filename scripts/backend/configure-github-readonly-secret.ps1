[CmdletBinding()]
param([string]$EnvFile = (Join-Path $PSScriptRoot '..\\..\\.env'))
$ErrorActionPreference = 'Stop'
$EnvFile = [IO.Path]::GetFullPath($EnvFile)
if (-not (Test-Path -LiteralPath $EnvFile)) { throw 'Local .env file not found.' }
$token = $null
foreach ($line in Get-Content -LiteralPath $EnvFile) {
    if ($line -match '^\s*OPSPILOT_BACKEND_MCP_GITHUB_TOKEN\s*=(.*)$') { $token = $Matches[1].Trim() }
}
if ([string]::IsNullOrWhiteSpace($token)) {
    $secureValue = Read-Host 'Enter a fine-grained GitHub token with read-only Actions and Contents access' -AsSecureString
    $bstr = [IntPtr]::Zero
    try { $bstr=[Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureValue); $token=[Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr) }
    finally { if ($bstr -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }; $secureValue.Dispose() }
}
if ([string]::IsNullOrWhiteSpace($token)) { throw 'GitHub token cannot be blank.' }
$context=kubectl config current-context
if ($LASTEXITCODE -ne 0 -or $context.Trim() -ne 'kind-opspilot') { throw 'Expected kubectl context kind-opspilot.' }
kubectl get namespace opspilot *> $null
if ($LASTEXITCODE -ne 0) { throw 'Namespace opspilot is not available.' }
$bytes=[Text.Encoding]::UTF8.GetBytes($token)
try {
    $encoded=[Convert]::ToBase64String($bytes)
    $manifest=@"
apiVersion: v1
kind: Secret
metadata:
  name: github-readonly-credentials
  namespace: opspilot
type: Opaque
data:
  token: $encoded
"@
    $manifest | kubectl apply -f -
    if ($LASTEXITCODE -ne 0) { throw 'Could not apply the GitHub read-only Secret.' }
} finally {
    [Array]::Clear($bytes,0,$bytes.Length)
    $token=$null; $encoded=$null; $manifest=$null
}
kubectl rollout restart deployment/opspilot-worker -n opspilot
if ($LASTEXITCODE -ne 0) { throw 'Could not restart the worker.' }
kubectl rollout status deployment/opspilot-worker -n opspilot --timeout=180s
if ($LASTEXITCODE -ne 0) { throw 'Worker did not become Ready.' }
Write-Host 'Read-only GitHub credential applied; token value was not printed.'

[CmdletBinding()]
param(
    [string]$EnvFile = (Join-Path $PSScriptRoot '..\\..\\.env')
)
$ErrorActionPreference = 'Stop'
$EnvFile = [IO.Path]::GetFullPath($EnvFile)
if (-not (Test-Path -LiteralPath $EnvFile)) { throw "Local env file not found: $EnvFile" }
$values = @{}
foreach ($line in Get-Content -LiteralPath $EnvFile) {
    if ($line -match '^\s*#' -or $line -notmatch '^\s*([^=\s]+)\s*=(.*)$') { continue }
    $values[$Matches[1].Trim()] = $Matches[2].Trim()
}
$prefix = 'OPSPILOT_BACKEND_'
$provider = $values["${prefix}AI_PROVIDER"]
if ($provider -notin @('meta', 'anthropic')) { throw 'OPSPILOT_BACKEND_AI_PROVIDER must be meta or anthropic.' }
$keyName = if ($provider -eq 'meta') { "${prefix}META_API_KEY" } else { "${prefix}ANTHROPIC_API_KEY" }
$key = $values[$keyName]
if ([string]::IsNullOrWhiteSpace($key)) { throw "The selected provider key ($keyName) is blank. Add a newly rotated key to the ignored local .env file." }
$context = kubectl config current-context
if ($LASTEXITCODE -ne 0 -or $context.Trim() -ne 'kind-opspilot') { throw "Expected kubectl context kind-opspilot; found '$($context.Trim())'." }
kubectl get namespace opspilot *> $null
if ($LASTEXITCODE -ne 0) { throw 'Namespace opspilot is not available. Start the local cluster first.' }

$configKeys = @(
    'AI_PROVIDER','ANTHROPIC_MODEL','META_MODEL','AI_MAX_COST_USD',
    'ANTHROPIC_INPUT_USD_PER_MILLION_TOKENS','ANTHROPIC_OUTPUT_USD_PER_MILLION_TOKENS',
    'META_INPUT_USD_PER_MILLION_TOKENS','META_OUTPUT_USD_PER_MILLION_TOKENS',
    'MCP_GITHUB_OWNER','MCP_GITHUB_REPOSITORY','MCP_GITHUB_API'
)
$configArgs = @('create','configmap','opspilot-ai-config','-n','opspilot')
foreach ($name in $configKeys) {
    $envName = "${prefix}${name}"
    $value = $values[$envName]
    if ([string]::IsNullOrWhiteSpace($value)) {
        $defaults = @{
            OPSPILOT_BACKEND_ANTHROPIC_MODEL='claude-opus-5-5'
            OPSPILOT_BACKEND_META_MODEL='muse-spark-1.3'
            OPSPILOT_BACKEND_AI_MAX_COST_USD='1.0'
            OPSPILOT_BACKEND_ANTHROPIC_INPUT_USD_PER_MILLION_TOKENS='4.0'
            OPSPILOT_BACKEND_ANTHROPIC_OUTPUT_USD_PER_MILLION_TOKENS='20.0'
            OPSPILOT_BACKEND_META_INPUT_USD_PER_MILLION_TOKENS='1.25'
            OPSPILOT_BACKEND_META_OUTPUT_USD_PER_MILLION_TOKENS='4.25'
            OPSPILOT_BACKEND_MCP_GITHUB_OWNER='shouryasood'
            OPSPILOT_BACKEND_MCP_GITHUB_REPOSITORY='OPS_Pilot'
            OPSPILOT_BACKEND_MCP_GITHUB_API='https://api.github.com'
        }
        if ($envName -ne "${prefix}AI_PROVIDER") { $value = $defaults[$envName] }
    }
    $configArgs += "--from-literal=${envName}=${value}"
}
$configArgs += @('--dry-run=client','-o','yaml')
$manifest = & kubectl @configArgs
if ($LASTEXITCODE -ne 0) { throw 'Could not prepare provider ConfigMap.' }
$manifest | kubectl apply -f -
if ($LASTEXITCODE -ne 0) { throw 'Could not apply provider ConfigMap.' }

$bytes = [Text.Encoding]::UTF8.GetBytes($key)
try {
    $encoded = [Convert]::ToBase64String($bytes)
    $secretManifest = @"
apiVersion: v1
kind: Secret
metadata:
  name: ai-credentials
  namespace: opspilot
type: Opaque
data:
  api-key: $encoded
"@
    $secretManifest | kubectl apply -f -
    if ($LASTEXITCODE -ne 0) { throw 'Could not apply the selected provider Secret.' }
} finally {
    [Array]::Clear($bytes, 0, $bytes.Length)
    $key = $null
    $encoded = $null
    $secretManifest = $null
}

foreach ($deployment in @('opspilot-worker','opspilot-backend')) {
    kubectl rollout restart "deployment/$deployment" -n opspilot
    if ($LASTEXITCODE -ne 0) { throw "Could not restart $deployment." }
    kubectl rollout status "deployment/$deployment" -n opspilot --timeout=180s
    if ($LASTEXITCODE -ne 0) { throw "$deployment did not become Ready." }
}
Write-Host "Selected provider configuration applied ($provider). Only the selected provider key was placed in the Kubernetes Secret; key value was not printed."

[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

$context = kubectl config current-context
if ($LASTEXITCODE -ne 0 -or $context.Trim() -ne 'kind-opspilot') {
    throw "Expected kubectl context kind-opspilot; found '$($context.Trim())'."
}

$null = kubectl get namespace opspilot
if ($LASTEXITCODE -ne 0) {
    throw 'Namespace opspilot is not available. Start the local cluster first.'
}

$secureValue = Read-Host 'Enter the Anthropic API key (input is masked)' -AsSecureString
$bstr = [IntPtr]::Zero
$secretBytes = $null
$plainValue = $null
$encodedValue = $null

try {
    $bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureValue)
    $plainValue = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
    if ([string]::IsNullOrWhiteSpace($plainValue)) {
        throw 'The API key cannot be blank.'
    }

    $secretBytes = [Text.Encoding]::UTF8.GetBytes($plainValue)
    $encodedValue = [Convert]::ToBase64String($secretBytes)
    $manifest = @"
apiVersion: v1
kind: Secret
metadata:
  name: claude-credentials
  namespace: opspilot
type: Opaque
data:
  api-key: $encodedValue
"@

    $manifest | kubectl apply -f -
    if ($LASTEXITCODE -ne 0) {
        throw 'kubectl could not apply the local Secret.'
    }

    kubectl rollout restart deployment/opspilot-worker -n opspilot
    if ($LASTEXITCODE -ne 0) {
        throw 'Secret was applied, but worker restart failed.'
    }

    kubectl rollout status deployment/opspilot-worker -n opspilot --timeout=180s
    if ($LASTEXITCODE -ne 0) {
        throw 'Worker did not become Ready after the restart.'
    }

    Write-Host 'Credential Secret applied and worker restarted. The key was not printed.'
}
finally {
    if ($bstr -ne [IntPtr]::Zero) {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    }
    if ($secretBytes) {
        [Array]::Clear($secretBytes, 0, $secretBytes.Length)
    }
    $plainValue = $null
    $encodedValue = $null
    $manifest = $null
    $secureValue.Dispose()
}

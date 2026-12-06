$ErrorActionPreference = "Stop"
if ((kubectl config current-context).Trim() -ne "kind-opspilot") { throw "Expected context kind-opspilot." }
$bytes = [byte[]]::new(32)
[System.Security.Cryptography.RandomNumberGenerator]::Fill($bytes)
$postgresPassword = [Convert]::ToBase64String($bytes).Replace('+', '-').Replace('/', '_').TrimEnd('=')
[System.Security.Cryptography.RandomNumberGenerator]::Fill($bytes)
$appPassword = [Convert]::ToBase64String($bytes).Replace('+', '-').Replace('/', '_').TrimEnd('=')
[System.Security.Cryptography.RandomNumberGenerator]::Fill($bytes)
$redisPassword = [Convert]::ToBase64String($bytes).Replace('+', '-').Replace('/', '_').TrimEnd('=')
kubectl create secret generic data-credentials -n data --from-literal="postgres-password=$postgresPassword" --from-literal="app-password=$appPassword" --from-literal="redis-password=$redisPassword" --dry-run=client -o yaml | kubectl apply -f -
if ($LASTEXITCODE -ne 0) { throw "Failed to create local-only credentials." }
Write-Host "Created data-credentials in namespace data; values were not written to files or printed."

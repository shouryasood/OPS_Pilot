$ErrorActionPreference = "Stop"
if ((kubectl config current-context).Trim() -ne "kind-opspilot") { throw "Expected context kind-opspilot." }
if (-not (kubectl get secret data-credentials -n data --ignore-not-found -o name)) {
    & "$PSScriptRoot\create-data-secrets.ps1"
    if ($LASTEXITCODE -ne 0) { throw "Secret creation failed." }
}
$secret = kubectl get secret data-credentials -n data -o json | ConvertFrom-Json
$postgresPassword = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($secret.data.'postgres-password'))
$appPassword = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($secret.data.'app-password'))
$redisPassword = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($secret.data.'redis-password'))
kubectl create secret generic data-credentials -n opspilot --from-literal="postgres-password=$postgresPassword" --from-literal="app-password=$appPassword" --from-literal="redis-password=$redisPassword" --dry-run=client -o yaml | kubectl apply -f - | Out-Null
if ($LASTEXITCODE -ne 0) { throw "Could not sync credentials into opspilot namespace." }
kubectl create configmap postgresql-bootstrap -n data --from-file=01-create-app-role.sh=infrastructure/data/postgres-init.sh --dry-run=client -o yaml | kubectl apply -f -
if ($LASTEXITCODE -ne 0) { throw "PostgreSQL bootstrap ConfigMap creation failed." }
kubectl apply -f infrastructure/data/postgres.yaml
if ($LASTEXITCODE -ne 0) { throw "PostgreSQL apply failed." }
kubectl apply -f infrastructure/data/redis.yaml
if ($LASTEXITCODE -ne 0) { throw "Redis apply failed." }

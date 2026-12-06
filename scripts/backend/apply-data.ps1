$ErrorActionPreference = "Stop"
if ((kubectl config current-context).Trim() -ne "kind-opspilot") { throw "Expected context kind-opspilot." }
if (-not (kubectl get secret data-credentials -n data --ignore-not-found -o name)) {
    & "$PSScriptRoot\create-data-secrets.ps1"
    if ($LASTEXITCODE -ne 0) { throw "Secret creation failed." }
}
kubectl create configmap postgresql-bootstrap -n data --from-file=01-create-app-role.sh=infrastructure/data/postgres-init.sh --dry-run=client -o yaml | kubectl apply -f -
if ($LASTEXITCODE -ne 0) { throw "PostgreSQL bootstrap ConfigMap creation failed." }
kubectl apply -f infrastructure/data/postgres.yaml
if ($LASTEXITCODE -ne 0) { throw "PostgreSQL apply failed." }
kubectl apply -f infrastructure/data/redis.yaml
if ($LASTEXITCODE -ne 0) { throw "Redis apply failed." }

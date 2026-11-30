Phase 0 — Open the repo and check your starting point

Set-Location "C:\Users\shour\OneDrive\Desktop\New folder\OPS_Pilot"
git status --short --branch
git remote -v
git branch --show-current



Phase 1 — Install the local development tools

wsl --status
wsl --update
winget install --exact --id Docker.DockerDesktop
winget install Kubernetes.kind
winget install Helm.Helm
winget install --exact --id Python.Python.3.12
winget install --exact --id OpenJS.NodeJS.LTS

Close and reopen PowerShell, then verify:

docker version
docker run --rm hello-world
kind version
helm version --short
kubectl version --client
py -3.12 --version
node --version
npm --version
gh auth status



Phase 2 — Create the folder structure, cluster, and namespaces

$dirs = @(
  "sample-app/app", "sample-app/k8s",
  "infrastructure/kind", "infrastructure/helm", "infrastructure/monitoring",
  "scenarios/database-timeout", "scripts",
  "docs/architecture", "docs/operations/runbooks"
)
$dirs | ForEach-Object { New-Item -ItemType Directory -Force $_ | Out-Null }


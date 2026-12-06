# OPS_Pilot setup phases

These commands remain useful for a fresh setup. The current owner-reported
checkpoint is later in the project: the local kind cluster and payment
service work, Prometheus scrapes the app, and Loki/Alloy are installed.
Continue with Phase 4 in `TODO.md`; structured application logs and alert
verification are the current work. Detailed progress and screenshot
evidence are also recorded in `TODO.md`.

## Phase 0 — Open the repo and check your starting point

Set-Location "D:\Study\New folder\OPS_Pilot"
git status --short --branch
git remote -v
git branch --show-current



## Phase 1 — Install the local development tools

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



## Phase 2 — Create the folder structure, cluster, and namespaces

$dirs = @(
  "sample-app/app", "sample-app/k8s",
  "infrastructure/kind", "infrastructure/helm", "infrastructure/monitoring",
  "scenarios/database-timeout", "scripts",
  "docs/architecture", "docs/operations/runbooks"
)
$dirs | ForEach-Object { New-Item -ItemType Directory -Force $_ | Out-Null }


# OpsPilot prerequisites

This repository targets local Windows development with WSL 2, Docker Desktop, and kind. Use PowerShell as the primary shell for Windows and cluster setup. Bash notes are included for Ubuntu/WSL.

> Current project status: Phase 8 supports either Meta Model API or Anthropic Claude with provider-specific keys/models, provider-specific cost estimates, and a local Kubernetes credential helper. Phase 9 adds local read-only MCP servers for Kubernetes, observability, and configured GitHub metadata. Live provider requests, live MCP authorization against the cluster, and optional GitHub token validation require local credentials/runtime verification. The previously exposed Meta credential was cleared from `.env.example` and local `.env`; revoke it and create a replacement before use. See [TODO.md Phase 8](TODO.md#8-claude-integration) and [Phase 9](TODO.md#9-mcp-integrations).

Meta Model API uses pay-as-you-go billing; free credits are account-specific. Verify pricing and contributor-mode data-use terms in the [official Meta docs](https://dev.meta.ai/docs/pricing-rate-limits). Claude API access is separately billed; see the [Anthropic API key guide](https://platform.claude.com/docs/en/get-api-key).

## Machine requirements

- Windows 11 64-bit or a currently supported Windows 10 release.
- Hardware virtualization enabled in BIOS/UEFI.
- WSL 2 with Ubuntu (recommended).
- Recommended for the full stack: 8 CPU cores, 16 GB RAM, and 40–60 GB free disk.
- Docker Desktop using its WSL 2 engine.

Docker Desktop currently requires WSL 2.1.5 or later and at least 8 GB RAM on Windows. OpsPilot’s full local stack needs more headroom. Review the current [Docker Windows requirements](https://docs.docker.com/desktop/setup/install/windows-install/).

## Required for v0.1

| Tool | Purpose |
|---|---|
| Git | Existing OPS_Pilot repository |
| Docker Desktop and CLI | Build images and run kind |
| kubectl | Apply manifests and inspect cluster |
| kind | Local Kubernetes |
| Helm | Install Prometheus, Grafana, Alertmanager, Loki, and Alloy |
| Python 3.12+ | FastAPI payment sample |
| Python 3.12+ with `venv` and `pip` | Backend development and API tests |
| Backend MCP dependencies | Installed from `backend/pyproject.toml` for Kubernetes, Prometheus/Loki, and GitHub read-only integrations |

Tool availability depends on the workstation and may change. Run the verification commands below in the same Windows/WSL environment that you use for the project; do not rely on an old tool inventory. Python 3.14 satisfies the README’s >=3.12 requirement; use Python 3.12 if a chosen dependency does not support 3.14.

## Install on Windows

In elevated PowerShell, install WSL if missing, then restart when prompted:

```powershell
wsl --install
```

After restart:

```powershell
wsl --update; wsl --status; wsl --list --verbose
```

Install each package separately so you can handle any prompt/reboot before continuing:

```powershell
winget install --id Docker.DockerDesktop --exact
winget install --id Kubernetes.kubectl --exact
winget install --id Kubernetes.kind --exact
winget install --id Helm.Helm --exact
```

Start Docker Desktop, select the WSL 2 engine, and enable integration for your Ubuntu distribution. Docker Desktop shows its subscription terms when first opened; review and accept them yourself if they apply to your use.

Python is already installed here. If your active Python is below 3.12:

```powershell
winget install --id Python.Python.3.12 --exact
```

GitHub CLI is optional; install it only for GitHub administration:

```powershell
winget install --id GitHub.cli --exact
```

Install Node.js LTS when starting the React frontend phase:

```powershell
winget install --id OpenJS.NodeJS.LTS --exact
```

Reopen PowerShell after installation to refresh PATH.

## Verify Windows tools

```powershell
git --version; python --version; kubectl version --client; kind version; helm version; docker version; wsl --status
```

Start Docker Desktop, then verify the daemon and image execution:

```powershell
docker info; docker run --rm hello-world
```

One-line tool inventory:

```powershell
'git','python','kubectl','docker','kind','helm','node','gh' | ForEach-Object { $c=Get-Command $_ -ErrorAction SilentlyContinue; if($c){"$_ : $($c.Source)"}else{"$_ : missing"} }
```

## Bash / WSL

Keep Docker Desktop on Windows and enable its WSL integration. Do not install a second Docker daemon inside Ubuntu. Confirm the integrated CLI works:

```bash
docker version && docker run --rm hello-world
```

Use official Linux install instructions for Linux builds of kubectl, kind, and Helm, or run cluster administration in PowerShell. Do not mix Windows and Linux Python virtual environments.

Repository path from Ubuntu/WSL:

```bash
cd "/mnt/[YOUR_PATH]/OPS_Pilot"
```

## Phase 5 local simulation requirements

Use the same Windows or WSL environment that owns the kind-opspilot context. The scenario scripts require kubectl and the local kind cluster; Docker must be running for image rebuilds, but no external registry is needed for Phase 5. Bash examples require Git Bash or WSL with curl installed.

The scenarios are bounded to the failure-scenarios namespace by a ResourceQuota: 10 pods, 500m CPU requests, 384Mi memory requests, 1 CPU limits, and 512Mi memory limits. The tested local service ports are payment-service `8002`, OpsPilot API `18080`, PostgreSQL `5433`, Redis `16379`, Prometheus `19091`, Alertmanager `9093`, Grafana `13000`, and Loki gateway `13100`. See the [stepwise port-forward table](TODO.md#local-port-forward-map) for each `kubectl port-forward` command, browser URL, and health/database check. These ports can change when occupied; use the selected local port consistently in the command and URL.

Follow [scenarios/README.md](scenarios/README.md) for the trigger, telemetry query, alert expectation, reset, and post-reset health check for every scenario.

## Backend development environment

The backend project metadata is in `backend/pyproject.toml`. Create an isolated virtual environment and install runtime and development dependencies from the repository root:

~~~powershell
py -3.12 -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install --upgrade pip
backend\.venv\Scripts\python.exe -m pip install -e "backend[dev]"
backend\.venv\Scripts\python.exe -m pytest backend\tests
~~~

~~~bash
python3.12 -m venv backend/.venv
backend/.venv/bin/python -m pip install --upgrade pip
backend/.venv/bin/python -m pip install -e 'backend[dev]'
backend/.venv/bin/python -m pytest backend/tests
~~~

To run the API locally, set the working directory to `backend` and run `python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8080`. The interactive API schema is at `http://127.0.0.1:8080/docs`; liveness and readiness are `/health/live` and `/health/ready`. The tested local data stack uses PostgreSQL 16.6, Redis 7.4.2, the default `standard` local-path StorageClass, and namespace-scoped Kubernetes Secrets. Incident endpoints are under `/api/v1/incidents` for create/list/get, lifecycle transitions, and alert ingestion/deduplication. Follow [TODO.md](TODO.md#62-database-and-queue) and [TODO.md](TODO.md#63-incident-domain) for commands.
## Needed in later phases

| Tool / account | Needed when |
|---|---|
| Node.js LTS and npm | React frontend |
| Meta Model API or Anthropic API account/key | Provider-selectable incident investigation |
| Fine-grained GitHub token with read-only Actions and Contents access | Optional for private-repository metadata or increased API limits |
| GitHub CLI | Optional GitHub administration |
| Trivy | Image scanning |
| kubeconform / Checkov | Kubernetes and IaC validation |

Choose Meta or Anthropic in local provider configuration. Keep the selected API key in ignored `.env` or a secret store; never commit it. Redact sensitive incident evidence before sending it to the selected provider’s external API. The GitHub token is optional and must remain read-only; setup instructions are in [TODO.md Phase 9](TODO.md#phase-9-setup-and-verification-powershell).

## MCP integrations

The Kubernetes, observability, and deployment MCP servers run as local stdio child processes launched by the backend. Their Python dependencies install with `backend/pyproject.toml`; no global MCP executable is required. For cluster use, apply `infrastructure/rbac/mcp-readonly.yaml` before rolling out the worker so its dedicated ServiceAccount receives read-only access only to the project namespaces and node health. Run the MCP contract suite with `backend\.venv\Scripts\pytest.exe backend\tests\test_mcp_contracts.py -q`. See the Phase 9 section in [TODO.md](TODO.md#9-mcp-integrations) for build, rollout, optional GitHub token, and evidence details.

## Starter directories

Create only what the active phase needs; the README advises against empty placeholder packages.

```text
docs/architecture
docs/operations/runbooks
infrastructure/kind
infrastructure/helm
infrastructure/monitoring
sample-app/app
sample-app/k8s
scenarios/database-timeout
scripts
```

PowerShell one-liner from the repository root:

```powershell
@('docs/architecture','docs/operations/runbooks','infrastructure/kind','infrastructure/helm','infrastructure/monitoring','sample-app/app','sample-app/k8s','scenarios/database-timeout','scripts') | ForEach-Object { New-Item -ItemType Directory -Force $_ | Out-Null }
```

Bash one-liner:

```bash
mkdir -p docs/{architecture,operations/runbooks} infrastructure/{kind,helm,monitoring} sample-app/{app,k8s} scenarios/database-timeout scripts
```

## Official references

- [WSL setup](https://learn.microsoft.com/windows/wsl/install)
- [Docker Desktop for Windows](https://docs.docker.com/desktop/setup/install/windows-install/)
- [kind quick start and Windows install](https://kind.sigs.k8s.io/docs/user/quick-start/)
- [kubectl for Windows](https://kubernetes.io/docs/tasks/tools/install-kubectl-windows/)
- [Helm installation](https://helm.sh/docs/intro/install/)
- [Python for Windows](https://www.python.org/downloads/windows/)
- [Node.js downloads](https://nodejs.org/en/download)

Recheck vendor docs when setting up a new machine because supported versions and installers can change.





## AI investigation provider (Phase 8)

Choose either Anthropic Claude or Meta Model API with
`OPSPILOT_BACKEND_AI_PROVIDER=anthropic|meta` in the ignored root `.env`.
Supply only the matching provider's key variable. Meta Model API is
pay-as-you-go; verify account credits, pricing, and contributor-mode data
use before submitting incident data. See the [Meta quickstart](https://dev.meta.ai/docs/quickstart),
[Meta authentication guide](https://dev.meta.ai/docs/authentication), and
[Meta pricing](https://dev.meta.ai/docs/pricing-rate-limits).

Never commit provider keys. A key was inadvertently exposed from the local
example file during a recent setup; revoke it and create a replacement before
running the live provider workflow.

# OpsPilot --- Project TODO and Implementation Tracker

> Purpose: execution checklist for building OpsPilot from an empty
> repository to a tested local release.
>
> Status legend: `[ ]` Not started · `[x]` Completed · `[~]` In progress
> · `[!]` Blocked
>
> Mark a task complete only after its acceptance criteria have been
> verified. The local kind cluster, payment service, Phase 4 observability,
> Phase 5 failure scenarios, Phase 6 backend and incident domain, Phase 7
> Alertmanager intake, and Phase 8 provider-selectable investigation foundation
> have been implemented. Live provider execution remains pending credentials.
## Project metadata

-   **Project:** OpsPilot --- AI-Powered SRE Incident Response Platform
-   **Objective:** Production-minded local implementation
-   **Initial environment:** Windows / WSL2 / Docker Desktop / kind
-   **AI provider:** Anthropic Claude API
-   **Primary language:** Python
-   **Frontend:** React + TypeScript
-   **Target first release:** v0.1 infrastructure foundation

## Progress snapshot

-   **Completed:** local kind cluster, payment-service deployment, Phase 4 observability, Phase 5 failure-simulation acceptance checks, Phase 6 backend/domain foundation, and Phase 7 Alertmanager integration.
-   **Sections 0–3 audit:** recorded evidence-backed repository, workstation, cluster, namespace, application, container, and deployment status below; governance, security hardening, tests, and remaining acceptance gaps stay open.
-   **Verified in this update:** Alertmanager routed a synthetic firing alert to the backend webhook; PostgreSQL persisted one incident, alert, investigation, and two audit events; the worker consumed the job; two identical webhook replays did not create extra records. All 16 backend tests and Ruff passed.
-   **Phase 5 verification:** all seven custom scenario alerts fired; controlled 5xx, database-timeout, and high-latency traffic was exercised; Loki returned structured timeout records; the lab quota and worker-only placement were checked; reset preserved demo-app and monitoring.
-   **Current phase:** Phase 9 MCP integrations. Kubernetes, observability and GitHub read-only stdio servers, validated tool routes, lifecycle management and mocked contracts are implemented; live cluster permission checks, provider-backed investigation and optional GitHub credential verification remain environment-dependent.
-   **Verified in Phase 8:** Docker and the `opspilot` kind cluster restored; both nodes Ready; PostgreSQL, Redis, API, worker, payment-service, monitoring, Loki, and the database-timeout simulator Ready. Local API, Prometheus, Alertmanager, Grafana, Loki, and payment-service endpoints responded successfully. Ruff passed and pytest reported 23 passed.
-   **Local cluster note:** use the tested port map in Section 4.1. Loki runs monolithic with caches disabled for the small kind cluster.

------------------------------------------------------------------------

## Diagram color key

The diagrams share the Material Design palette used in `README.md`.

| Category | Material colors | Diagram class |
|---|---|---|
| People and interfaces | Blue 50 `#E3F2FD` / Blue 700 `#1976D2` | `people` |
| OpsPilot platform and domain | Indigo 50 `#E8EAF6` / Indigo 700 `#3949AB` | `platform` |
| AI and MCP tools | Purple 50 `#F3E5F5` / Purple 700 `#7B1FA2` | `ai` |
| Observability and evaluation | Orange 50 `#FFF3E0` / Orange 700 `#F57C00` | `observability` |
| Data and persistence | Green 50 `#E8F5E9` / Green 700 `#388E3C` | `data` |
| Security and human approval | Red 50 `#FFEBEE` / Red 700 `#D32F2F` | `safety` |
| Infrastructure and external systems | Blue Grey 50 `#ECEFF1` / Blue Grey 700 `#455A64` | `infrastructure` |

## Build roadmap at a glance

Follow this sequence from the local foundation through the tested release.
Each box uses the shared category colors above.

``` mermaid
flowchart LR
    Prereqs["01 · Workstation prerequisites"] --> Cluster["02 · kind and namespaces"]
    Cluster --> Sample["03 · Payment sample app"]
    Sample --> Observe["04 · Metrics, logs, alerts"]
    Observe --> Scenarios["05 · Failure simulations"]
    Scenarios --> Backend["06–07 · Incident API and alert intake"]
    Backend --> Claude["08 · Claude investigation"]
    Claude --> MCP["09 · Validated MCP tools"]
    MCP --> Runbooks["10 · Runbooks and deploy correlation"]
    Runbooks --> Approvals["11 · Human-approved remediation"]
    Approvals --> UI["12 · Incident UI"]
    UI --> Evaluation["13 · Tests and AI evaluation"]
    Evaluation --> Security["14 · Security hardening"]
    Security --> CI["15 · CI and release"]
    CI --> Docs["16–17 · Docs and release acceptance"]

    classDef people fill:#E3F2FD,stroke:#1976D2,color:#0D47A1
    classDef platform fill:#E8EAF6,stroke:#3949AB,color:#1A237E
    classDef ai fill:#F3E5F5,stroke:#7B1FA2,color:#4A148C
    classDef observability fill:#FFF3E0,stroke:#F57C00,color:#E65100
    classDef data fill:#E8F5E9,stroke:#388E3C,color:#1B5E20
    classDef safety fill:#FFEBEE,stroke:#D32F2F,color:#B71C1C
    classDef infrastructure fill:#ECEFF1,stroke:#455A64,color:#263238
    class Prereqs,Cluster infrastructure
    class Sample,Scenarios,Backend,Runbooks platform
    class Observe,Evaluation observability
    class Claude,MCP ai
    class Approvals,Security safety
    class UI,Docs people
    class CI infrastructure
```

------------------------------------------------------------------------

# 0. Project governance

-   [x] Confirm repository name and public/private visibility: the GitHub repository is `shouryasood/OPS_Pilot` and is public.
-   [x] Add project description.
-   [ ] Add GitHub topics.
-   [ ] Select and add an open-source license.
-   [ ] Add `CONTRIBUTING.md`.
-   [ ] Add `SECURITY.md`.
-   [ ] Add `CHANGELOG.md`.
-   [ ] Add issue templates.
-   [ ] Add pull request template.
-   [ ] Define branch protection for `main`.
-   [ ] Require CI checks before merge.
-   [~] Ensure the requested GitHub issue labels exist.
    -   Present: `bug`, `documentation`.
    -   Still needed: `feature`, `security`, `infrastructure`,
        `ai-evaluation`, and the exact `good-first-issue` label (GitHub
        currently has the default label named `good first issue`).
-   [ ] Create GitHub milestones for v0.1 through v1.0.

**How this status was checked:** `gh repo view` confirmed the repository
name, public visibility, description, and absence of topics/license metadata.
`gh label list` showed the current labels. The branch-protection API returned
`Branch not protected (404)` for `main`; no issue/PR templates or CI workflow
are present in the checkout. No governance files have been added yet.

Read-only audit commands (PowerShell):

```powershell
gh repo view shouryasood/OPS_Pilot --json name,visibility,description,url,repositoryTopics,licenseInfo
gh label list -R shouryasood/OPS_Pilot --limit 100
gh api repos/shouryasood/OPS_Pilot/branches/main/protection
gh api repos/shouryasood/OPS_Pilot/milestones?state=all
```

**Acceptance criteria:** Not met yet. Governance files, topics/license,
templates, milestones, branch protection, and required CI checks remain
outstanding.

# 1. Local development environment

## 1.1 Workstation prerequisites

-   [x] Install or update WSL2 (WSL version `3.0.5.0`; kind nodes report the WSL2 kernel).
-   [x] Install Docker Desktop.
-   [x] Enable and use Docker Desktop's WSL2 Linux engine (Docker reports `Docker Desktop`; the kind nodes use the WSL2 kernel).
-   [x] Verify Docker daemon is running.
-   [x] Install Git.
-   [x] Install GitHub CLI.
-   [x] Install Python 3.12+.
-   [x] Install Node.js (installed version `v26.13.1`).
-   [x] Install `kubectl`.
-   [x] Install kind.
-   [x] Install Helm.
-   [x] Install VS Code.
-   [x] Verify installed executable versions (captured below).
-   [x] Confirm adequate CPU, memory and disk capacity for the local kind stack (12 logical CPUs, about 15.7 GiB RAM, and 90 GiB free on the project D: drive were observed).

**Installed tool versions observed during workstation setup:**

| Tool | Version / evidence |
|---|---|
| WSL | `3.0.5.0` |
| Docker Desktop / Engine | `29.9.3` client and server |
| Git | `2.52.0.windows.1` |
| GitHub CLI | `2.103.3` |
| Python | `3.14.0` |
| Node.js / npm | `v26.13.1` / `11.20.0` |
| kubectl | `v1.35.3` |
| kind | `v0.33.0` |
| Helm | `v4.3.2` |
| VS Code | `1.149.0` |
| Host capacity | 12 logical CPUs, about 15.7 GiB RAM; project drive D: has 90 GiB free |

**How it was verified:** The CLI versions were queried in PowerShell.
`docker version` returned a client and server version, and `kubectl get
nodes` successfully reached the cluster. The Docker daemon is active and is
running the kind node containers. `docker run --rm hello-world` was not
rerun during this documentation audit.

PowerShell version-check command:

```powershell
wsl --version; docker version --format 'client={{.Client.Version}} server={{.Server.Version}}'; git --version; gh --version; python --version; node --version; npm --version; kubectl version --client; kind version; helm version --short; code --version
```

Cluster connectivity check:

```powershell
kubectl config current-context; kubectl get nodes -o wide
```

**Acceptance criteria:** The required tools are installed and return
versions, Docker's daemon responds, and Kubernetes tooling communicates
with the two-node cluster. The explicit `hello-world` smoke command was
not rerun during this documentation audit.

## 1.2 Repository initialization

-   [ ] Create the specifically planned `opspilot-ai-sre-platform` repository on GitHub. The existing repository is named `OPS_Pilot`; confirm/rename only if that canonical name is required.
-   [x] Clone or initialize the local repository (`origin` is `https://github.com/shouryasood/OPS_Pilot.git`).
-   [x] Create the root README.
-   [x] Create `.gitignore`.
-   [ ] Create `.env.example`.
-   [x] Create initial `docs/` directories, including `docs/operations/` and `docs/observability/evidence/`.
-   [~] Create the planned project directories.
    -   Present: `docs/`, `infrastructure/`, `sample-app/`, `scenarios/`,
        and `scripts/`.
    -   Not present: `backend/`, `frontend/`, and `mcp-servers/`.
-   [x] Configure Git username and email (`Shourya`, `shouryasoodib@gmail.com`).
-   [x] Create the initial commit (`6b0b1f1 Initial commit`).
-   [x] Push the repository history to GitHub (`origin` is configured and the current `Phase4` branch tracks `origin/Phase4`).
-   [ ] Confirm no secrets or local state were committed.

**Important repository hygiene finding:** `.gitignore` excludes Python
bytecode, but `sample-app/app/__pycache__/main.cpython-315.pyc` is already
tracked. Therefore the no-local-state acceptance item is intentionally still
unchecked; ignoring a file does not remove it from Git history or the index.

**How this was checked:** `git status --short --branch`, `git log`,
`git remote -v`, `git config user.name`, `git config user.email`, and
`git ls-files` were inspected. The working tree was clean at the time of
the audit, but the tracked bytecode artifact remains.

PowerShell repository checks:

```powershell
git status --short --branch; git log --oneline --reverse -4; git remote -v; git config user.name; git config user.email; git ls-files
```

**Acceptance criteria:** Partly met. The existing checkout and initial
history are on GitHub, but the planned canonical repository name, some
directories, `.env.example`, and repository hygiene verification remain
outstanding.

# 2. Kubernetes foundation

## 2.1 kind cluster

-   [x] Create `infrastructure/kind/cluster.yaml`.
-   [x] Configure one control-plane node.
-   [x] Configure one worker node.
-   [x] Configure required local service port access with `kubectl port-forward` (the temporary forwards are documented in the Phase 4 port map; static `extraPortMappings` are not needed for this setup).
-   [x] Create the `opspilot` kind cluster.
-   [x] Verify both nodes become `Ready`.
-   [x] Verify current kubectl context is `kind-opspilot`.
-   [ ] Document cluster deletion and recreation.
-   [ ] Test cluster recreation from a clean state.

**How it was done:** `infrastructure/kind/cluster.yaml` names the cluster
`opspilot` and declares one `control-plane` plus one `worker`. The running
cluster reports both nodes `Ready`, and its current context is
`kind-opspilot`. Local access uses temporary `kubectl port-forward`
sessions; the payment service and observability ports are listed in the
Phase 4 port map below. The cluster does not need static
`extraPortMappings` for this workflow.

PowerShell commands used to create and inspect the cluster:

```powershell
kind create cluster --config infrastructure/kind/cluster.yaml --wait 5m
kubectl config current-context; kubectl get nodes -o wide
```

**Acceptance criteria:** Cluster topology is running and reproducible from
the checked-in manifest. Local port-forward access is configured and
documented. Clean deletion/recreation has not been tested.

## 2.2 Namespaces and policies

-   [x] Create `opspilot` namespace.
-   [x] Create `monitoring` namespace.
-   [x] Create `data` namespace.
-   [x] Create `demo-app` namespace.
-   [x] Add common labels (`app.kubernetes.io/part-of: opspilot`).
-   [ ] Define dedicated ServiceAccounts.
-   [ ] Define least-privilege RBAC.
-   [ ] Add default-deny NetworkPolicies where supported.
-   [ ] Verify service-to-service connectivity requirements.
-   [ ] Document namespace ownership and boundaries.

**How it was done:** `infrastructure/kind/namespaces.yaml` defines the
four project namespaces and applies the common `app.kubernetes.io/part-of`
label. `kubectl get namespaces --show-labels` confirmed they are active.
The payment Deployment disables automatic ServiceAccount token mounting,
but dedicated identities, RBAC, NetworkPolicies, and cross-service policy
checks have not been completed.

PowerShell commands used:

```powershell
kubectl apply -f infrastructure/kind/namespaces.yaml; kubectl get namespaces --show-labels
```

**Acceptance criteria:** The four namespaces and common labels are present.
Security policies and ownership documentation remain outstanding.

# 3. Sample payment application

## 3.1 Application implementation

-   [x] Create Python FastAPI sample application.
-   [x] Implement `GET /health`.
-   [x] Implement `GET /ready`.
-   [x] Implement `GET /metrics`.
-   [x] Implement `POST /payments`.
-   [x] Add request IDs and return `X-Request-ID` (verified on the local `/health` response).
-   [x] Add structured JSON request logs with `request_id`, `method`, `path`, `status_code`, and `duration_ms` (owner verified deployed records in the pod and Loki).
-   [x] Add request latency instrumentation.
-   [x] Add request count and HTTP status metrics.
-   [ ] Add configurable database dependency.
-   [x] Add controlled deterministic demo behavior, gated by `OPSPILOT_DEMO_FAILURES=true` (`/demo/fail` and `/demo/slow`).
-   [ ] Add explicit graceful-shutdown handling.
-   [ ] Add unit tests.
-   [ ] Add API tests.

**How it was done:** `sample-app/app/main.py` implements the endpoints,
FastAPI request middleware, JSON request logs, and Prometheus
instrumentation. The request middleware creates or accepts `X-Request-ID`,
returns it in the response header, records status and elapsed time, and
does not log payment request bodies. Controlled failure/latency routes are
only registered when the demo environment variable is enabled.

PowerShell commands used for local verification after opening the port
forward:

```powershell
kubectl port-forward -n demo-app svc/payment-service 8002:8000
Invoke-WebRequest http://127.0.0.1:8002/health | Select-Object -ExpandProperty Headers
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8002/payments -ContentType 'application/json' -Body '{"amount":12.50,"currency":"USD"}'
Invoke-WebRequest http://127.0.0.1:8002/metrics
kubectl logs -n demo-app deployment/payment-service --tail=50
```

The port-forward command runs in its own terminal. Prometheus metric
queries and Loki log queries are documented in Phase 4.

## 3.2 Containerization

-   [x] Create the sample-app Dockerfile (tracked as `sample-app/dockerfile`).
-   [ ] Pin the base image to an immutable version/digest (`python:3.12-slim` is currently a movable tag).
-   [x] Run the application as non-root (`USER 10001:10001`).
-   [x] Add health-check behavior through Kubernetes `/ready` and `/health` probes.
-   [ ] Add a Dockerfile `HEALTHCHECK` instruction (optional for this Kubernetes deployment; no Docker health check is currently defined).
-   [x] Build the image locally (`opspilot/payment-service:0.1.0`).
-   [ ] Scan the image with Trivy.
-   [x] Load the image into kind.
-   [x] Verify the image is available to Kubernetes (the `payment-service` pod is `Running` and `1/1 Ready` using `opspilot/payment-service:0.1.0`).

**How it was done:** The Dockerfile installs the bounded dependency
ranges from `sample-app/requirements.txt`, creates UID/GID `10001`, and
switches to that non-root user. The image tag was built locally and loaded
into kind. The Deployment uses `imagePullPolicy: IfNotPresent`; the live
pod is running that image. Its mutable `python:3.12-slim` base tag still
needs an immutable patch version or digest before calling the image fully
pinned.

PowerShell build and kind-load commands:

```powershell
docker build -t opspilot/payment-service:0.1.0 -f .\sample-app\dockerfile .\sample-app
if ($LASTEXITCODE -eq 0) { kind load docker-image opspilot/payment-service:0.1.0 --name opspilot }
kubectl get pods -n demo-app -o wide
```

On case-sensitive systems, preserve the tracked lower-case filename
`sample-app/dockerfile` in the `-f` argument.

## 3.3 Kubernetes deployment

-   [x] Create Deployment manifest.
-   [x] Create Service manifest.
-   [x] Configure readiness probe (`/ready`).
-   [x] Configure liveness probe (`/health`).
-   [x] Set resource requests.
-   [x] Set resource limits.
-   [x] Configure environment variables (`OPSPILOT_DEMO_FAILURES=true`).
-   [x] Configure a ServiceMonitor for `/metrics` (target was verified `UP`).
-   [x] Deploy to `demo-app`.
-   [x] Verify pod readiness (`1/1 Ready`).
-   [x] Test service access through the Service and local port-forward.
-   [~] Document deployment and rollback.
    -   Deployment, rollout, health-check, and port-forward commands are
        documented in `README.md` and this tracker.
    -   A rollback command and its verification procedure still need to be
        documented.

**How it was done:** `sample-app/k8s/payment-service.yaml` defines the
Deployment and Service, security context, resource requests/limits,
environment setting, and HTTP probes. The
`infrastructure/monitoring/prometheus/payment-service-servicemonitor.yaml`
manifest selects the service and scrapes `/metrics` every 15 seconds.
The live Deployment reports one ready replica and a Service endpoint.

PowerShell deployment and verification commands:

```powershell
kubectl apply -f sample-app/k8s/payment-service.yaml
kubectl rollout status deployment/payment-service -n demo-app --timeout=180s
kubectl get deployment,pods,service -n demo-app -o wide
kubectl get endpoints payment-service -n demo-app
kubectl apply -f infrastructure/monitoring/prometheus/payment-service-servicemonitor.yaml
```

**Acceptance criteria:** The payment service is deployed and ready in
kind, its health probes pass, and its Prometheus scrape is configured.
Rollback documentation and tests remain to be added.

# 4. Observability stack

## 4.1 Prometheus and Alertmanager

-   [x] Pin kube-prometheus-stack chart version.
-   [x] Add Helm repository.
-   [x] Create local Helm values file.
-   [x] Install kube-prometheus-stack.
-   [x] Verify Prometheus pod readiness.
-   [x] Verify Alertmanager pod readiness.
-   [x] Verify Grafana pod readiness.
-   [x] Configure payment-service scraping.
-   [x] Verify application metrics appear in Prometheus.
-   [x] Define HTTP 5xx alert rule and verify it evaluates.
-   [x] Define high-latency alert rule and verify it evaluates.
-   [x] Define pod restart alert rule and verify it evaluates.
-   [x] Trigger and verify each payment alert from controlled sample-app behavior.
-   [x] Configure Alertmanager receiver.
-   [x] Test webhook delivery.
-   [x] Document alert labels and annotations in `docs/operations/alerts.md`.

### Progress notes and commands

The payment-service ServiceMonitor is `1 / 1 up`. Baseline screenshots
show request and latency series and all three rules evaluating as
`INACTIVE`; controlled tests later observed each payment alert firing.
The 5xx rule matches the Instrumentator's `status="5xx"` class label.
During the initial Phase 4 verification, Alertmanager delivered payment
alerts to the sample application's `local-webhook`. Phase 7 replaces that
temporary receiver with the version-controlled OpsPilot API receiver in
`alertmanager-opspilot.yaml`. Earlier screenshots showed some built-in kind
control-plane scrape targets down; triage those local cluster signals
separately from the payment service.

Commands used to add the chart repositories, install the pinned chart,
and inspect monitoring workloads:

```powershell
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install kube-prometheus-stack prometheus-community/kube-prometheus-stack --version 94.5.0 --namespace monitoring --create-namespace --values infrastructure/monitoring/prometheus/values.yaml --values infrastructure/monitoring/prometheus/alertmanager-opspilot.yaml --wait --timeout 10m
kubectl get pods -n monitoring
```

Commands used to apply the payment ServiceMonitor and alert rules and
check application metrics:

```powershell
kubectl apply -f infrastructure/monitoring/prometheus/payment-service-servicemonitor.yaml
kubectl apply -f infrastructure/monitoring/prometheus/payment-service-rules.yaml
kubectl get servicemonitor,prometheusrule -n demo-app
kubectl port-forward -n monitoring svc/kube-prometheus-stack-prometheus 19091:9090
```

The ServiceMonitor target was `UP`; request, latency, and restart
selectors returned data. The controlled traffic and webhook tests below
passed. `INACTIVE` is the expected baseline state when no condition is
met. If a rule returns to `UNKNOWN`, inspect its rule details and
evaluation error.

### Payment alert firing verification

Open Prometheus on local port 19091 (use another free local port if
needed), then visit `http://localhost:19091/alerts` and expand the
`payment-service` group:

```powershell
kubectl port-forward -n monitoring svc/kube-prometheus-stack-prometheus 19091:9090
```

Metric selectors used for baseline troubleshooting:

```promql
http_requests_total{namespace="demo-app",service="payment-service"}
http_request_duration_highr_seconds_bucket{namespace="demo-app",service="payment-service"}
kube_pod_container_status_restarts_total{namespace="demo-app",container="payment-service"}
```

The validated 5xx alert expression matches `status="5xx"`. If you change
the rule file, re-apply it and inspect the rule API:

```powershell
kubectl apply -f infrastructure/monitoring/prometheus/payment-service-rules.yaml
kubectl get prometheusrule payment-service-alerts -n demo-app -o yaml
```

An `INACTIVE` alert indicates successful evaluation with no current
incident; `UNKNOWN` is not a successful validation. The local-only test
routes now provide controlled failures without logging payment bodies.

### Alertmanager receiver history and current route

The initial Phase 4 test used the ignored `alertmanager.local.yaml` file to
forward notifications to the sample payment app. That file is now a legacy
local override and must not be included when deploying the current receiver.
The tracked `alertmanager-opspilot.yaml` routes
`service="payment-service"` notifications to
`http://opspilot-backend.opspilot.svc.cluster.local:8080/api/v1/alerts/webhook`;
all other alerts still go to the `null` receiver. Resolved notifications are
enabled, and the receiver caps each batch at 100 alerts with a 5-second
delivery timeout.

Use the pinned chart and tracked configuration:

```powershell
helm upgrade kube-prometheus-stack prometheus-community/kube-prometheus-stack --version 94.5.0 --namespace monitoring --reset-values --values infrastructure/monitoring/prometheus/values.yaml --values infrastructure/monitoring/prometheus/alertmanager-opspilot.yaml --wait --timeout 10m
```

See [Phase 7](#7-alertmanager-integration) for the live delivery test, the
backend payload schema, retry behavior, duplicate-delivery evidence, and
the current browser/API links. The earlier `local-webhook` screenshot and
request counts document the sample-receiver stage only.

### Controlled failure behavior and alert verification

`sample-app/app/main.py` now registers `/demo/fail`, `/demo/slow`, and the
webhook receiver only when `OPSPILOT_DEMO_FAILURES=true`. The flag defaults
to false; the local kind Deployment enables it. The request middleware
logs metadata as JSON and excludes bodies and credentials. This snippet
shows the two alert test routes:

```python
DEMO_FAILURES_ENABLED = os.getenv("OPSPILOT_DEMO_FAILURES", "false").lower() == "true"

if DEMO_FAILURES_ENABLED:
    @app.get("/demo/fail")
    def demo_fail():
        raise HTTPException(status_code=500, detail="controlled local demo failure")

    @app.get("/demo/slow")
    def demo_slow():
        time.sleep(1.0)
        return {"status": "slow-demo"}
```

The local Deployment sets this on the `payment-service` container:

```yaml
env:
  - name: OPSPILOT_DEMO_FAILURES
    value: "true"
```

Rebuild and deploy the changed sample image, running these one at a time:

```powershell
docker build -t opspilot/payment-service:0.1.0 -f .\sample-app\dockerfile .\sample-app
kind load docker-image opspilot/payment-service:0.1.0 --name opspilot
kubectl apply -f sample-app/k8s/payment-service.yaml
kubectl rollout status deployment/payment-service -n demo-app --timeout=180s
```

Keep the payment port-forward open at `localhost:8002` (local 8002 to
Service 8000). Generate enough 5xx traffic to exceed the 5% rule threshold:

```powershell
1..60 | ForEach-Object { try { Invoke-RestMethod http://localhost:8002/demo/fail | Out-Null } catch {}; Start-Sleep -Milliseconds 200 }
```

For the p95 latency rule, send 60 slow requests. Each takes about one
second; wait at least 2–3 minutes after the loop for the rule's `for: 2m`
period and Prometheus evaluation:

```powershell
1..60 | ForEach-Object { Invoke-RestMethod http://localhost:8002/demo/slow | Out-Null }
```

For the restart rule, terminate the app process inside its container; do
not merely delete the Pod, because a replacement Pod starts with a fresh
restart counter:

```powershell
$pod = kubectl get pods -n demo-app -l app=payment-service -o jsonpath='{.items[0].metadata.name}'; kubectl exec -n demo-app $pod -c payment-service -- sh -c 'kill -TERM 1'
```

Check container restart count and the Prometheus **Alerts** page:

```powershell
kubectl get pods -n demo-app -l app=payment-service
```

**Verified in the current cluster:** controlled 5xx traffic triggered
`PaymentServiceHigh5xxRate`; 60 one-second requests triggered
`PaymentServiceHighP95Latency`; terminating PID 1 increased the container
restart counter and triggered `PaymentServiceContainerRestarted`. All
three were observed firing. The payment alert notifications reached
`local-webhook`. Resolved notifications are enabled with
`send_resolved: true`; a separate full-resolution delivery was not awaited.

Screenshot evidence supplied by the project owner:

<p><strong>Payment-service scrape target is UP; some local kind control-plane targets are DOWN.</strong></p>
<img src="docs/observability/evidence/prometheus-target-health.png" alt="Prometheus target health showing payment-service UP and several kind control-plane targets DOWN" width="900">

<p><strong>Prometheus returns payment-service request metric samples.</strong></p>
<img src="docs/observability/evidence/prometheus-request-metrics.png" alt="Prometheus query results for http_requests_total from payment-service" width="900">

<p><strong>The three payment-service rule definitions are loaded, but their group reports UNKNOWN.</strong></p>
<img src="docs/observability/evidence/prometheus-payment-alert-rules.png" alt="Prometheus alert rules showing payment rules UNKNOWN and unrelated built-in local-cluster alerts" width="900">

Latest verification screenshots (the earlier `UNKNOWN` screenshot above
is retained as historical troubleshooting evidence):

<p><strong>Request counter selectors return four payment-service series.</strong></p>
<img src="docs/observability/evidence/payment-request-metric-series.png" alt="Prometheus returns payment-service request counter series for ready, health, metrics, and payments endpoints" width="900">

<p><strong>Latency histogram selector returns bucket series for percentile calculations.</strong></p>
<img src="docs/observability/evidence/payment-latency-histogram-series.png" alt="Prometheus returns payment-service request latency histogram bucket series" width="900">

<p><strong>Container restart metric exists and currently has value zero.</strong></p>
<img src="docs/observability/evidence/payment-container-restart-metric.png" alt="Prometheus shows the payment-service container restart counter at zero" width="900">

<p><strong>All three payment-service alert rules now evaluate as INACTIVE.</strong></p>
<img src="docs/observability/evidence/payment-alert-rules-inactive.png" alt="Prometheus alert page showing all three payment-service rules inactive" width="900">

The earlier baseline screenshots show the payment rules `INACTIVE` (and
the historical `UNKNOWN` screenshot is retained for troubleshooting).
Short bursts of test failures completed between Prometheus scrapes, so
they increased the counter without producing a nonzero `rate()`. Sustained
5xx traffic across scrape intervals, paired with slow calls, made both the
5xx and p95 rules enter `FIRING` in the Prometheus rule API. The restart
rule was separately observed firing during the controlled container
restart test.

<p><strong>API-backed evidence report: payment 5xx and p95 alerts were FIRING at capture time.</strong></p>
<img src="docs/observability/evidence/payment-alerts-firing.png" alt="Evidence report generated from Prometheus API showing 5xx and p95 payment alerts firing" width="900">

<p><strong>Prometheus shows the 5xx request counter increasing from controlled sample-app calls.</strong></p>
<img src="docs/observability/evidence/payment-5xx-metric.png" alt="Prometheus graph of payment-service requests labelled status 5xx" width="900">

The alert page also shows built-in alerts such as
`TargetDown`, `etcdMembersDown`, `etcdInsufficientMembers`,
`KubePodCrashLooping`, and `KubePodNotReady`. Check their matching
targets and pods; do not dismiss them as expected until the local kind
configuration explains each one. `Watchdog` is a default heartbeat
alert, not a payment-service incident.

### Local port-forward map

Start each `kubectl port-forward` command in its own PowerShell or Bash
terminal and leave that terminal running. Then open the URL or run the
health/database command in the final column. Reuse an existing forward; if
the port is occupied by a different process, select another free local port
and update the URL to match.

<h3 style="color:#1976D2">Local service access · Material Blue 700</h3>

<table>
<thead><tr><th style="background-color:#1976D2;color:#FFFFFF;">Tool</th><th style="background-color:#1976D2;color:#FFFFFF;">Step 1 · Start in a terminal</th><th style="background-color:#1976D2;color:#FFFFFF;">Step 2 · Open or verify</th></tr></thead>
<tbody>
<tr style="background-color:#E8EAF6;"><td>Payment Service<br><span style="color:#3949AB;">Application</span></td><td><code>kubectl port-forward -n demo-app svc/payment-service 8002:8000 --address 127.0.0.1</code></td><td><a href="http://127.0.0.1:8002/health">Open health</a> · <a href="http://127.0.0.1:8002/ready">Open readiness</a><br><code>Invoke-WebRequest http://127.0.0.1:8002/health</code></td></tr>
<tr style="background-color:#E8EAF6;"><td>OpsPilot Backend<br><span style="color:#3949AB;">API</span></td><td><code>kubectl port-forward -n opspilot svc/opspilot-backend 18080:8080 --address 127.0.0.1</code></td><td><a href="http://127.0.0.1:18080/docs">Open Swagger UI</a> · <a href="http://127.0.0.1:18080/health/ready">Check readiness</a></td></tr>
<tr style="background-color:#FFF3E0;"><td>Prometheus<br><span style="color:#F57C00;">Metrics and rules</span></td><td><code>kubectl port-forward -n monitoring svc/kube-prometheus-stack-prometheus 19091:9090 --address 127.0.0.1</code></td><td><a href="http://127.0.0.1:19091/alerts">Open alerts</a> · <a href="http://127.0.0.1:19091/targets">Open targets</a> · <a href="http://127.0.0.1:19091/query">Open query</a></td></tr>
<tr style="background-color:#FFF3E0;"><td>Alertmanager<br><span style="color:#F57C00;">Notification routing</span></td><td><code>kubectl port-forward -n monitoring svc/kube-prometheus-stack-alertmanager 9093:9093 --address 127.0.0.1</code></td><td><a href="http://127.0.0.1:9093">Open Alertmanager</a><br><code>Invoke-RestMethod http://127.0.0.1:9093/-/ready</code> · expect <code>OK</code></td></tr>
<tr style="background-color:#FFF3E0;"><td>Grafana<br><span style="color:#F57C00;">Dashboards and Explore</span></td><td><code>kubectl port-forward -n monitoring svc/kube-prometheus-stack-grafana 13000:80 --address 127.0.0.1</code></td><td><a href="http://127.0.0.1:13000/d/payment-service-overview/payment-service-overview?orgId=1">Open payment dashboard</a> · <a href="http://127.0.0.1:13000/explore">Open Explore</a></td></tr>
<tr style="background-color:#FFF3E0;"><td>Loki gateway<br><span style="color:#F57C00;">Log API</span></td><td><code>kubectl port-forward -n monitoring svc/loki-gateway 13100:80 --address 127.0.0.1</code></td><td><a href="http://127.0.0.1:13100/loki/api/v1/status/buildinfo">Open Loki build info</a><br><code>Invoke-RestMethod http://127.0.0.1:13100/loki/api/v1/status/buildinfo</code></td></tr>
<tr style="background-color:#E8F5E9;"><td>PostgreSQL<br><span style="color:#388E3C;">Database</span></td><td><code>kubectl port-forward -n data svc/postgresql 5433:5432 --address 127.0.0.1</code></td><td>Client: <code>127.0.0.1:5433</code>, database <code>opspilot</code>, role <code>opspilot_app</code>. Interactive shell: <code>kubectl exec -it -n data statefulset/postgresql -- sh -c 'PGPASSWORD="$OPSPILOT_APP_PASSWORD" psql -h 127.0.0.1 -U opspilot_app -d opspilot'</code></td></tr>
<tr style="background-color:#E8F5E9;"><td>Redis<br><span style="color:#388E3C;">Queue</span></td><td><code>kubectl port-forward -n data svc/redis 16379:6379 --address 127.0.0.1</code></td><td>Client: <code>127.0.0.1:16379</code>. In-cluster check: <code>kubectl exec -n data statefulset/redis -- sh -c 'REDISCLI_AUTH="$REDIS_PASSWORD" redis-cli ping'</code> · expect <code>PONG</code></td></tr>
<tr style="background-color:#ECEFF1;"><td>Investigation Worker<br><span style="color:#455A64;">Queue consumer</span></td><td>No port-forward is needed.</td><td><code>kubectl logs -f -n opspilot deployment/opspilot-worker</code> · look for <code>investigation_task_received</code></td></tr>
</tbody>
</table>

The Alertmanager start command is the fourth row. After its terminal says
`Forwarding from 127.0.0.1:9093 -> 9093`, open
[http://127.0.0.1:9093](http://127.0.0.1:9093). The live Phase 7 alert
receiver configuration is version controlled in
`infrastructure/monitoring/prometheus/alertmanager-opspilot.yaml`.

For Bash/WSL, the `kubectl port-forward` commands are identical. To verify
readiness from Bash instead of PowerShell, use `curl -fsS
http://127.0.0.1:9093/-/ready` for Alertmanager or
`curl -fsS http://127.0.0.1:18080/health/ready` for the API.

Grafana username: `admin`. In PowerShell, get its local chart password
with this one-liner:

```powershell
kubectl get secret -n monitoring kube-prometheus-stack-grafana -o jsonpath='{.data.admin-password}' | %{ [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($_)) }
```

In Bash, use:

```bash
kubectl get secret -n monitoring kube-prometheus-stack-grafana -o jsonpath='{.data.admin-password}' | base64 --decode
```

For payment logs, open Grafana Explore, select the Loki data source, and
run `{namespace="demo-app",container="payment-service"} | json`.

## 4.2 Loki and log collection

-   [x] Pin Loki chart version.
-   [x] Configure local single-binary/monolithic deployment.
-   [x] Deploy Loki.
-   [x] Deploy Grafana Alloy.
-   [x] Configure Kubernetes container log discovery.
-   [x] Configure log forwarding to Loki.
-   [x] Verify payment-service logs in Loki.
-   [x] Add structured log fields.
-   [x] Configure retention appropriate for local development.
-   [x] Test Loki unavailability behavior and recovery.

### Progress notes and commands

Alloy discovers Kubernetes pod logs and forwards them to Loki. A LogQL
query returned real payment-pod JSON records containing `request_id`,
`method`, `path`, `status_code`, and `duration_ms`. During a controlled
Loki outage the payment service stayed healthy and Alloy logged tailer
retries while the Loki pod was absent. After recovery, Loki returned
payment-service streams and entries again. The local Uvicorn process is
only a code-debugging path; Alloy collects from the Kubernetes container.

```powershell
helm repo add grafana-community https://grafana-community.github.io/helm-charts
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update
helm upgrade --install loki grafana-community/loki --version 21.6.5 --namespace monitoring --values infrastructure/monitoring/loki/values.yaml --wait --timeout 10m
helm upgrade --install alloy grafana/alloy --version 1.16.0 --namespace monitoring --values infrastructure/monitoring/alloy/values.yaml --wait --timeout 10m
kubectl get pods -n monitoring -l app.kubernetes.io/name=alloy
kubectl logs -n monitoring -l app.kubernetes.io/name=alloy --tail=100
```

### Completed task: JSON request logging

Implementation reference for `sample-app/app/main.py`: these imports
support the request logging middleware:

```python
import json
import logging
import time
```

`main.py` exposes the FastAPI ASGI object as `app`; it does not start an
HTTP server by itself. Do not run `python sample-app/app/main.py` to
launch it. For optional local debugging from the repository root, use a
virtual environment and Uvicorn on port 8001. Use port 8000 for the
Kubernetes port-forward when available; if 8000 is already occupied,
forward the Service to local port 8002 instead:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r sample-app\requirements.txt
python -m uvicorn app.main:app --app-dir sample-app --host 127.0.0.1 --port 8001 --access-log
```

The Uvicorn terminal should display the JSON request log lines after
requests. This local process does not feed Alloy; verify Loki using the
container deployment after rebuilding and redeploying below.

### Local health-check evidence and PowerShell command separation

The project owner verified `http://127.0.0.1:8001/health`; it returned
`{"status":"ok"}` and the terminal output showed an `X-Request-ID`
response header. The two screenshots show the same successful response
in raw and pretty-printed browser views.

<p><strong>Local health endpoint response.</strong></p>
<img src="docs/observability/evidence/payment-service-health-response-raw.png" alt="Raw JSON health response from the local FastAPI app" width="700">

<p><strong>The same health response with browser pretty-print enabled.</strong></p>
<img src="docs/observability/evidence/payment-service-health-response-pretty.png" alt="Pretty-printed JSON health response from the local FastAPI app" width="700">

The pasted PowerShell error came from pasting multiple commands together
without a newline or separator. PowerShell joined
`sample-app\requirements.txt` and `docker` into a single invalid path,
then interpreted later Python `-m` arguments as `kubectl` arguments.
Run each command in its own prompt, waiting for it to finish before the
next one:

```powershell
& 'C:\Users\shour\AppData\Local\Python\pythoncore-3.15-64\python.exe' -m pip install -r .\sample-app\requirements.txt
```

```powershell
& 'C:\Users\shour\AppData\Local\Python\pythoncore-3.15-64\python.exe' -m uvicorn app.main:app --app-dir .\sample-app --host 127.0.0.1 --port 8001 --access-log
```

Keep the second command running in its own terminal. To stop it, press
`Ctrl+C`; run request checks from a second terminal. Never paste
`pip install`, `docker build`, image loading, and rollout as adjacent
commands without explicit separators, and do not continue to image load
or rollout if `docker build` fails.

After `app = FastAPI(...)`, add a logger and middleware. This logs only
request metadata; it deliberately excludes request/response bodies.

```python
logger = logging.getLogger("payment_service")
logger.setLevel(logging.INFO)
logger.propagate = False
if not logger.handlers:
    logger.addHandler(logging.StreamHandler())


@app.middleware("http")
async def log_request(request, call_next):
    request_id = request.headers.get("x-request-id") or str(uuid4())
    started = time.perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["x-request-id"] = request_id
        return response
    finally:
        logger.info(
            json.dumps(
                {
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": status_code,
                    "duration_ms": round((time.perf_counter() - started) * 1000, 2),
                },
                separators=(",", ":"),
            )
        )
```

The project owner reports the following image build, load, and rollout
completed successfully. These commands reproduce that deployment. Keep
each command separate so later commands do not run after an error:

```powershell
docker build -t opspilot/payment-service:0.1.0 -f sample-app/dockerfile sample-app
kind load docker-image opspilot/payment-service:0.1.0 --name opspilot
kubectl rollout restart deployment/payment-service -n demo-app
kubectl rollout status deployment/payment-service -n demo-app --timeout=180s
```

**Docker build troubleshooting note:** An earlier build attempt returned
`failed to read dockerfile: open dockerfile: no such file or directory`,
but subsequent semicolon-separated `kind load` and rollout commands still
executed. Because `;` does not stop PowerShell after failure, that rollout
could have used the previously loaded image. The tracked path is lowercase
`sample-app/dockerfile`; build it successfully before loading. The guarded
command in Section 3.2 only loads the image if the build exits successfully.
The current local image inspect and live pod verify the tag is present and
running; they do not by themselves prove that every build invocation succeeded.

```powershell
docker build -t opspilot/payment-service:0.1.0 -f .\sample-app\dockerfile .\sample-app
```

After a successful build, load and roll it out:

```powershell
kind load docker-image opspilot/payment-service:0.1.0 --name opspilot
kubectl rollout restart deployment/payment-service -n demo-app
kubectl rollout status deployment/payment-service -n demo-app --timeout=180s
```

Confirm the deployed workload references the intended tag and has a
ready pod:

```powershell
kubectl get deployment payment-service -n demo-app -o jsonpath='{.spec.template.spec.containers[0].image}{"`n"}'
kubectl get pods -n demo-app -l app=payment-service -o wide
```

Generate sample requests. If local port 8000 is occupied, forward the
Kubernetes Service to port 8002. Leave this running in one terminal:

```powershell
kubectl port-forward -n demo-app svc/payment-service 8002:8000
```

In a second terminal, send sample requests:

```powershell
1..20 | ForEach-Object { Invoke-RestMethod -Method Post -Uri http://localhost:8002/payments -ContentType 'application/json' -Body '{"amount":12.5,"currency":"USD"}' | Out-Null; Start-Sleep -Milliseconds 250 }
```

Check the container output for JSON records and an `x-request-id` response
header:

```powershell
$pod = kubectl get pods -n demo-app -l app=payment-service -o jsonpath='{.items[0].metadata.name}'; kubectl logs -n demo-app $pod --since=5m
Invoke-WebRequest -Uri http://localhost:8002/health | Select-Object -ExpandProperty Headers
```

In Grafana **Explore**, select Loki and run:

```logql
{namespace="demo-app", container="payment-service"} | json
```

Verify the parsed `request_id`, `method`, `path`, `status_code`, and
`duration_ms` fields. The structured log query was verified against the
deployed payment container and is included in the evidence below.

<p><strong>Loki returned payment-service streams containing JSON request metadata.</strong></p>
<img src="docs/observability/evidence/loki-structured-log-query.png" alt="Loki query response with structured payment-service request logs" width="900">

If the pod logs show JSON but the Loki query returns nothing, check Alloy
first and retry the broad namespace query before narrowing to the
container label:

```powershell
kubectl logs -n monitoring -l app.kubernetes.io/name=alloy --since=10m --tail=200
```

```logql
{namespace="demo-app"}
```

The Loki outage/recovery check passed. The application continued serving
health requests while Loki was down; Alloy retried tailing after the pod
disappeared, and new application records were queryable after recovery.

For a controlled local Loki-outage check, first identify the StatefulSet
name, temporarily scale it to zero, observe Alloy's failed-push/retry
logs, and restore the same StatefulSet to one replica:

```powershell
kubectl get statefulsets -n monitoring
kubectl scale statefulset/loki -n monitoring --replicas=0
kubectl logs -n monitoring -l app.kubernetes.io/name=alloy --since=5m --tail=100
kubectl scale statefulset/loki -n monitoring --replicas=1
kubectl rollout status statefulset/loki -n monitoring --timeout=180s
```

The tested outage showed Alloy tailer retries while the Loki pod was
absent. New logs were queryable after recovery; do not assume every line
created during an outage is buffered indefinitely.

After restoration, confirm Loki is Ready and query the payment namespace
in Grafana Explore or the Loki API. The recovery query passed in this run.

## 4.3 Grafana dashboards

-   [x] Configure Prometheus data source.
-   [x] Configure Loki data source.
-   [x] Create payment-service overview dashboard.
-   [x] Add request rate panel.
-   [x] Add HTTP error rate panel.
-   [x] Add p95 and p99 latency panels.
-   [x] Add CPU and memory panels.
-   [x] Add pod restart panel.
-   [x] Store dashboard JSON in the repository.

The dashboard JSON is [`infrastructure/monitoring/grafana/dashboards/payment-service-overview.json`](infrastructure/monitoring/grafana/dashboards/payment-service-overview.json). It contains eight panels: request rate, 5xx rate, p95 and p99 latency, CPU, memory, restarts, and structured Loki logs. The Prometheus and Loki datasource UIDs are fixed as `prometheus` and `loki` in `infrastructure/monitoring/prometheus/values.yaml`.

Grafana data sources:

- Prometheus: `http://kube-prometheus-stack-prometheus.monitoring:9090/`
- Loki: `http://loki-gateway.monitoring.svc.cluster.local`

Recreate the dashboard by applying its labelled ConfigMap, then verify Grafana sees it and both data sources are healthy:

```powershell
kubectl create configmap payment-service-dashboard -n monitoring --from-file=payment-service-overview.json=infrastructure/monitoring/grafana/dashboards/payment-service-overview.json --dry-run=client -o yaml | kubectl label --local -f - grafana_dashboard=1 --overwrite -o yaml | kubectl apply -f -
kubectl rollout restart deployment/kube-prometheus-stack-grafana -n monitoring
kubectl rollout status deployment/kube-prometheus-stack-grafana -n monitoring --timeout=180s
kubectl port-forward -n monitoring svc/kube-prometheus-stack-grafana 13000:80
```

**Verified:** Grafana `/api/health` returned `database=ok`; its dashboard API returned `Payment Service Overview` with eight panels. Prometheus and Loki datasource health endpoints both returned `OK`. The Loki panel uses `{namespace="demo-app",container="payment-service"} | json`.

Open the running dashboard directly at
[http://localhost:13000/d/payment-service-overview/payment-service-overview?orgId=1](http://localhost:13000/d/payment-service-overview/payment-service-overview?orgId=1).

<p><strong>Static dashboard data preview from the tracked Grafana JSON and live Prometheus/Loki queries; this is not a screenshot of Grafana's browser UI.</strong></p>
<img src="docs/observability/evidence/grafana-payment-dashboard.png" alt="Static API-backed preview of the eight-panel payment-service dashboard and structured Loki logs" width="900">

Grafana's render endpoint returned HTTP 500 in this local setup, so the
image is explicitly labelled as a data preview rather than a browser
capture. The dashboard itself was confirmed through the Grafana API and
recreated from the Git-tracked JSON file above.

| Panel | PromQL |
|---|---|
| Request rate | `sum(rate(http_requests_total{namespace="demo-app",service="payment-service"}[5m]))` |
| HTTP 5xx rate (%) | `100 * sum(rate(http_requests_total{namespace="demo-app",service="payment-service",status="5xx"}[5m])) / clamp_min(sum(rate(http_requests_total{namespace="demo-app",service="payment-service"}[5m])), 0.001)` |
| p95 latency | `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_highr_seconds_bucket{namespace="demo-app",service="payment-service"}[5m])))` |
| p99 latency | `histogram_quantile(0.99, sum by (le) (rate(http_request_duration_highr_seconds_bucket{namespace="demo-app",service="payment-service"}[5m])))` |
| CPU | `sum(rate(container_cpu_usage_seconds_total{namespace="demo-app",container="payment-service",image!=""}[5m]))` |
| Memory | `sum(container_memory_working_set_bytes{namespace="demo-app",container="payment-service",image!=""})` |
| Pod restarts | `max(kube_pod_container_status_restarts_total{namespace="demo-app",container="payment-service"})` |

The dashboard JSON is tracked in Git and was provisioned from that version-controlled path.

**Acceptance criteria:** Metrics and logs are queryable; alert rules fire from real sample-app behavior; dashboards can be recreated from version-controlled files. These checks passed in the current local cluster.

# 5. Failure simulation

**Status: complete and verified** in the local kind-opspilot cluster. All workload scenarios were triggered together in the isolated failure-scenarios namespace; application traffic scenarios were exercised through the local payment-service port-forward. Prometheus observed the scenario rules, Loki returned the structured database-timeout event, and the lab was reset without deleting demo-app or monitoring.

- [x] Create CrashLoopBackOff scenario.
- [x] Create CPU saturation scenario.
- [x] Create memory growth scenario.
- [x] Create database timeout scenario.
- [x] Create high-latency scenario.
- [x] Create bad deployment scenario.
- [x] Create ImagePullBackOff scenario.
- [x] Create replica shortage scenario.
- [x] Add safe cleanup/reset scripts.
- [x] Document expected telemetry and alerts for every scenario.
- [x] Verify no scenario affects the host or unrelated namespaces.

Detailed runbook: [scenarios/README.md](scenarios/README.md). Manifests are in scenarios/kubernetes/, bounded alert rules are in infrastructure/monitoring/prometheus/failure-scenario-rules.yaml, and PowerShell/Bash apply, traffic, and reset helpers are in scripts/phase5/.

## Phase 5 topology and safety boundary

~~~mermaid
flowchart LR
    Operator[Developer terminal] -->|apply / reset| Lab[failure-scenarios workloads]
    Traffic[Local controlled HTTP traffic] -->|localhost port-forward :8002| Payment[demo-app payment-service]
    Lab -->|Kubernetes events and cAdvisor metrics| Prom[Prometheus]
    Payment -->|request metrics| Prom
    Payment -->|structured JSON logs| Loki[Loki]
    Prom --> Rules[Phase 5 alert rules]
    Rules --> Grafana[Grafana / Prometheus Alerts]
    Loki --> Grafana
    Lab --- Quota[failure-scenario-limits ResourceQuota]

    classDef operator fill:#E3F2FD,stroke:#1976D2,color:#0D47A1
    classDef workload fill:#F3E5F5,stroke:#7B1FA2,color:#4A148C
    classDef app fill:#E8EAF6,stroke:#3949AB,color:#1A237E
    classDef telemetry fill:#FFF3E0,stroke:#F57C00,color:#E65100
    classDef containment fill:#E8F5E9,stroke:#388E3C,color:#1B5E20
    class Operator,Traffic operator
    class Lab workload
    class Payment app
    class Prom,Rules,Loki,Grafana telemetry
    class Quota containment
~~~

The lab quota caps resources at 10 pods, 500m requested CPU, 384Mi requested memory, 1 CPU limit, and 512Mi memory limit. Individual test containers have lower limits; the replica-shortage pod is pinned to the kind worker. Traffic is sent only to the local sample payment service. The intentionally missing image points to 127.0.0.1 inside the kind node, so it does not pull from or contact an external registry.

## How Phase 5 was run

From the repository root, the active context was confirmed as kind-opspilot, all manifests passed Kubernetes server-side dry-run, and both PowerShell and Bash script syntax were checked.

~~~powershell
kubectl config current-context
kubectl get nodes -o wide
kubectl apply --dry-run=server -f scenarios/kubernetes/
kubectl apply --dry-run=server -f infrastructure/monitoring/prometheus/failure-scenario-rules.yaml
~~~

Apply every bounded workload and its PrometheusRule:

~~~powershell
.\scripts\phase5\apply.ps1 -All
kubectl get pods -n failure-scenarios -o wide
kubectl get resourcequota failure-scenario-limits -n failure-scenarios
kubectl get events -n failure-scenarios --sort-by=.lastTimestamp
~~~

The apply script rejects a different Kubernetes context and installs the version-controlled Phase 5 alert rules. -All creates only the lab namespace and test deployments/pod/service. To run one scenario, use -Scenario crashloop, -Scenario cpu-saturation, -Scenario memory-growth, -Scenario database-timeout, -Scenario bad-deployment, -Scenario image-pull-backoff, or -Scenario replica-shortage. High latency needs no extra Kubernetes workload; select -Scenario high-latency.

A local payment-service forward was available on port 8002. If it is not running, start this command in a separate terminal and keep it open:

~~~powershell
kubectl port-forward -n demo-app svc/payment-service 8002:8000 --address 127.0.0.1
~~~

Generate bounded traffic. The scripts default to 90 requests and 250ms between requests:

~~~powershell
.\scripts\phase5\traffic.ps1 -Scenario 5xx -Requests 120 -DelayMilliseconds 250
.\scripts\phase5\traffic.ps1 -Scenario database-timeout -Requests 90 -DelayMilliseconds 150
.\scripts\phase5\traffic.ps1 -Scenario high-latency -Requests 90 -DelayMilliseconds 0
~~~

Open [Prometheus Alerts](http://127.0.0.1:19091/alerts) while the port-forward on 19091 is running. Scenario rules have a 30-second pending period. The payment 5xx alert requires more than 5% 5xx responses for one minute; the payment p95 alert requires latency over 500ms for two minutes. Allow for the scrape interval and each rule's for period before expecting FIRING.

## Scenario evidence matrix

| Scenario | Trigger and bounded scope | Expected telemetry / evidence | Expected alert |
|---|---|---|---|
| CrashLoopBackOff | Apply crashloop.yaml; the test container exits non-zero. | kubectl get pods -n failure-scenarios; events show BackOff; previous logs contain controlled scenario crash loop; increase(kube_pod_container_status_restarts_total{namespace="failure-scenarios",container="crashloop"}[5m]) > 0. | KubeWorkloadCrashLooping |
| CPU saturation | Apply cpu-saturation.yaml; one busy loop is capped at 100m CPU and 64Mi memory. | rate(container_cpu_usage_seconds_total{namespace="failure-scenarios",pod=~"cpu-saturation-.*",container!="",image!=""}[2m]); inspect cAdvisor throttling if desired. | KubeWorkloadCPUHigh when usage exceeds 50m for 30s. |
| Memory growth | Apply memory-growth.yaml; allocates four 8MiB chunks, then sleeps; container limit is 64Mi. | container_memory_working_set_bytes{namespace="failure-scenarios",pod=~"memory-growth-.*"} crosses 30MiB. | KubeWorkloadMemoryHigh |
| Database timeout | Apply database-timeout.yaml, then call /demo/database-timeout; the in-namespace blackhole accepts the TCP request but withholds a reply. | HTTP 504; http_requests_total{namespace="demo-app",service="payment-service",handler="/demo/database-timeout",status="5xx"}; Loki JSON event dependency_timeout with dependency database-blackhole and timeout_ms=500. | PaymentServiceDatabaseTimeout; sustained traffic can also fire PaymentServiceHigh5xxRate. |
| High latency | Call /demo/slow; the sample route sleeps one second and returns 200. | histogram_quantile(0.95,sum by (le)(rate(http_request_duration_highr_seconds_bucket{namespace="demo-app",service="payment-service"}[5m]))). | PaymentServiceHighP95Latency |
| Bad deployment | Apply bad-deployment.yaml; its intentionally invalid readiness path keeps the pod unready while liveness remains valid. | Deployment desired replicas exceed available replicas; events show readiness probe HTTP 404; inspect kubectl describe deployment bad-deployment -n failure-scenarios. | KubeDeploymentUnavailable; generic Kubernetes pod/deployment alerts may also become pending. |
| ImagePullBackOff | Apply image-pull-backoff.yaml; image name points at an unavailable loopback registry in the kind node. | Pod waiting reason ImagePullBackOff; Kubernetes events show the failed local image pull. | KubeContainerImagePullBackOff |
| Replica shortage | Apply replica-shortage.yaml; requests two replicas with required same-app anti-affinity and pins both to the worker node. | One replica is Running and one Pending; scheduler event reports anti-affinity conflict; desired replicas exceed available replicas. | KubeDeploymentReplicasUnavailable; generic KubeDeploymentReplicasMismatch may also become pending. |

The alert rules use labels severity=warning, team=opspilot, environment=local, and a scenario name. The database rule also carries service=payment-service. Alert summaries and descriptions are stored with the PrometheusRule manifest. The cluster had pre-existing local kind control-plane scrape warnings; they are not Phase 5 scenario alerts.

### Verify request and log evidence

The local Loki gateway query below returns recent structured database-timeout records:

~~~powershell
$query = [uri]::EscapeDataString('{namespace="demo-app",container="payment-service"} | json | event="dependency_timeout"')
Invoke-RestMethod -Uri "http://127.0.0.1:13100/loki/api/v1/query_range?query=$query&limit=5"
~~~

The payment service remains available at /health during the isolated lab scenarios:

~~~powershell
Invoke-WebRequest http://127.0.0.1:8002/health | Select-Object -ExpandProperty StatusCode
kubectl rollout status deployment/payment-service -n demo-app --timeout=120s
~~~

### Repeatable reset and recovery

Reset one workload with -Scenario <name>. To remove every lab workload and its namespace, run:

~~~powershell
.\scripts\phase5\reset.ps1 -All
kubectl get namespace failure-scenarios
kubectl get pods -n demo-app -o wide
kubectl get pods -n monitoring -o wide
kubectl rollout status deployment/payment-service -n demo-app --timeout=120s
~~~

After cleanup, the namespace lookup should return NotFound. reset.ps1 -All checks the same kind-opspilot context and deletes only failure-scenarios; it does not delete the sample app, monitoring stack, or Phase 5 alert rules. High latency has no persistent workload to remove. The traffic script is bounded to the loopback port-forward.

Bash / Git Bash equivalents:

~~~bash
bash scripts/phase5/apply.sh --all
bash scripts/phase5/traffic.sh 5xx 120 0.25
bash scripts/phase5/traffic.sh database-timeout 90 0.15
bash scripts/phase5/traffic.sh high-latency 90 0
bash scripts/phase5/reset.sh --all
~~~

## Results and screenshots

All seven Phase 5 Prometheus alerts were observed FIRING during the aggregate workload run: KubeWorkloadCrashLooping, KubeWorkloadCPUHigh, KubeWorkloadMemoryHigh, PaymentServiceDatabaseTimeout, KubeDeploymentUnavailable, KubeContainerImagePullBackOff, and KubeDeploymentReplicasUnavailable. Controlled payment traffic also made the 5xx and p95 rules fire. The database timeout query returned actual JSON records from Loki. The payment /health check returned 200, the payment deployment rolled out successfully, and monitoring stayed available.

At the aggregate run snapshot, the lab used 8 pods, 610m CPU limits, and 464Mi memory limits within the 10-pod / 1-CPU / 512Mi quota. All scenario pods were on the kind worker; the intentionally unschedulable replica was Pending and the kind control-plane had no Phase 5 workload. Cleanup was followed by a second apply/reset pass to confirm the lab can be recreated and removed repeatedly.

![Prometheus API screenshot filtered to firing Phase 5 alert rules](docs/scenarios/evidence/phase5-alerts-firing.png)

![Loki query screenshot showing structured database timeout log events](docs/scenarios/evidence/phase5-loki-database-timeout.png)

**Acceptance criteria:** all scenarios can be triggered and reset repeatedly; expected metric, log, or event evidence is visible. Verified in the local kind cluster. See scenarios/README.md for the operator runbook and exact selectors.

# 6. Backend foundation

## 6.1 FastAPI service

**Status: implemented and verified.** The service foundation is under `backend/`; Python 3.12 environment installation, API tests, Ruff, container build, and in-cluster readiness checks passed.

- [x] Create backend `pyproject.toml` with runtime and development dependencies.
- [x] Create `backend/.venv` with Python 3.12 and install runtime/development dependencies.
- [x] Add FastAPI application entrypoint at `backend/app/main.py`.
- [x] Add validated settings in `backend/app/config.py` using the `OPSPILOT_BACKEND_` environment prefix.
- [x] Add JSON structured logging in `backend/app/logging_config.py`.
- [x] Add request ID middleware; echoes a valid `X-Request-ID` or generates one and returns it in the response header.
- [x] Add safe HTTP, validation, and unhandled exception responses.
- [x] Add `/health/live` and `/health/ready` endpoints.
- [x] Add OpenAPI title, summary, description, version, contact, and license metadata.
- [x] Add a configurable CORS allowlist for the local frontend origin (`http://localhost:5173` by default); wildcard origins are rejected.
- [x] Add API tests in `backend/tests/test_main.py` for health, request IDs, HTTP errors, CORS, and OpenAPI metadata.
- [x] Add a Python 3.12 slim Dockerfile that runs as a non-root user.

### Local setup and verification commands

Run from the repository root. The virtual environment is ignored by Git.

~~~powershell
py -3.12 -m venv backend\.venv
& backend\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e "backend[dev]"
python -m pytest backend\tests
python -m ruff check backend
~~~

If PowerShell blocks activation, install without activating it:

~~~powershell
backend\.venv\Scripts\python.exe -m pip install --upgrade pip
backend\.venv\Scripts\python.exe -m pip install -e "backend[dev]"
backend\.venv\Scripts\python.exe -m pytest backend\tests
~~~

Start the API and check its endpoints from a second terminal:

~~~powershell
Set-Location backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
~~~

~~~powershell
Invoke-RestMethod http://127.0.0.1:8080/health/live
Invoke-RestMethod http://127.0.0.1:8080/health/ready
Invoke-WebRequest http://127.0.0.1:8080/openapi.json | Select-Object -ExpandProperty StatusCode
~~~

Build the local image after tests pass:

~~~powershell
docker build -t opspilot/backend:0.1.0 -f backend/Dockerfile backend
~~~

Bash / Git Bash equivalents:

~~~bash
python3.12 -m venv backend/.venv
source backend/.venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e 'backend[dev]'
python -m pytest backend/tests
python -m ruff check backend
~~~

~~~bash
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
~~~

~~~bash
docker build -t opspilot/backend:0.1.0 -f backend/Dockerfile backend
~~~

### Configuration

Settings use the `OPSPILOT_BACKEND_` prefix. Defaults are suitable for local development; override them in the environment or a local, untracked `backend/.env` file. `CORS_ORIGINS` is a JSON array when set through the environment.

| Variable | Default | Purpose |
|---|---|---|
| `OPSPILOT_BACKEND_APP_NAME` | `OpsPilot API` | OpenAPI service title |
| `OPSPILOT_BACKEND_ENVIRONMENT` | `local` | Runtime environment label |
| `OPSPILOT_BACKEND_LOG_LEVEL` | `INFO` | Validated logging level |
| `OPSPILOT_BACKEND_CORS_ORIGINS` | `http://localhost:5173` | Allowed frontend origins; wildcard is rejected |

Example PowerShell override:

~~~powershell
$env:OPSPILOT_BACKEND_CORS_ORIGINS='["http://localhost:5173","http://127.0.0.1:5173"]'
~~~

### Service flow

~~~mermaid
flowchart LR
    Browser[Local frontend] -->|allowlisted CORS| API[FastAPI backend]
    API --> Middleware[Request ID and timing middleware]
    Middleware --> Routes[Health and API routes]
    Middleware --> Logs[JSON request logs]
    Routes --> Errors[Safe exception responses]
    Config[Validated environment settings] --> API
    classDef people fill:#E3F2FD,stroke:#1976D2,color:#0D47A1
    classDef app fill:#E8EAF6,stroke:#3949AB,color:#1A237E
    classDef safety fill:#FFEBEE,stroke:#D32F2F,color:#B71C1C
    classDef observe fill:#FFF3E0,stroke:#F57C00,color:#E65100
    class Browser people
    class API,Routes app
    class Middleware,Errors safety
    class Config,Logs observe
~~~

**Verification results:** `5 passed` in `backend/.venv`; `ruff check backend` passed; Docker built `opspilot/backend:0.1.0`; the API and worker Pods ran as UID 10001. `/health/ready` returned `ready` after PostgreSQL and Redis became available. The TestClient emitted a Starlette/httpx deprecation warning; it does not fail the current tests.

**Acceptance criteria:** environment installation, tests, lint, health endpoints, OpenAPI, and non-root image build passed.

## 6.2 Database and queue

**Status: complete and verified** in `kind-opspilot`. PostgreSQL and Redis are in `data`; API and worker run in `opspilot`. Generated credentials are stored in namespace-scoped Kubernetes Secrets, not Git. Both databases use the default `standard` StorageClass backed by `rancher.io/local-path`.

- [x] Add PostgreSQL StatefulSet and Service.
- [x] Configure a 2Gi PVC using the cluster default StorageClass.
- [x] Bootstrap `opspilot` database and restricted `opspilot_app` login using Secret-backed credentials.
- [x] Add SQLAlchemy async engine, session factory, pool pre-ping, and bounded pool settings.
- [x] Add Alembic configuration and an initial `backend_metadata` migration.
- [x] Add Redis StatefulSet and Service with a 1Gi PVC, append-only persistence, and Secret-backed password.
- [x] Add Redis queue producer and worker; `POST /jobs/probe` queues a harmless probe.
- [x] Make `/health/ready` check PostgreSQL and Redis; `/health/live` checks process health.
- [x] Deploy manifests and verify Pods/PVCs Ready.
- [x] Apply Alembic migration and verify schema version `1`.
- [x] Restart PostgreSQL and verify persisted data (`restart_check=persisted`).
- [x] Enqueue a worker probe, restart the worker, and verify it consumes a new job.
- [x] Verify API readiness checks both PostgreSQL and Redis.
- [x] Verify `opspilot_app` has neither superuser nor database-creation privileges.

### Deploy and verify (PowerShell)

Run from the repository root. The helper creates random credentials in `data-credentials` without printing them and only modifies the `data` and `opspilot` namespaces.

~~~powershell
& .\scripts\backend\apply-data.ps1
kubectl rollout status statefulset/postgresql -n data --timeout=240s
kubectl rollout status statefulset/redis -n data --timeout=240s
kubectl get pvc,pods -n data -o wide
~~~

~~~powershell
docker build -t opspilot/backend:0.1.0 -f backend/Dockerfile backend
kind load docker-image opspilot/backend:0.1.0 --name opspilot
kubectl apply -f infrastructure/data/backend.yaml
kubectl rollout status deployment/opspilot-backend -n opspilot --timeout=180s
kubectl rollout status deployment/opspilot-worker -n opspilot --timeout=180s
~~~

Keep this forward in a separate terminal for local migrations; leave it open while using the migration helper:

~~~powershell
kubectl port-forward -n data svc/postgresql 5433:5432 --address 127.0.0.1
~~~

~~~powershell
& .\scripts\backend\run-migrations.ps1
kubectl port-forward -n opspilot svc/opspilot-backend 18080:8080 --address 127.0.0.1
Invoke-RestMethod http://127.0.0.1:18080/health/ready
Invoke-RestMethod -Method Post http://127.0.0.1:18080/jobs/probe
kubectl logs -n opspilot deployment/opspilot-worker --tail=30
~~~

<h3 style="color:#1976D2">Local service links and database terminals · Material Blue 700</h3>

These addresses are available while the matching port-forward command remains
running in its own PowerShell terminal. Use database clients or the in-cluster
CLI for PostgreSQL and Redis; they do not provide browser dashboards. Never
commit passwords from Kubernetes Secrets.

<table>
<thead>
<tr>
<th style="background-color:#1976D2;color:#FFFFFF">Service</th>
<th style="background-color:#1976D2;color:#FFFFFF">Open in browser or client</th>
<th style="background-color:#1976D2;color:#FFFFFF">Start the local forward</th>
<th style="background-color:#1976D2;color:#FFFFFF">Open an interactive terminal</th>
</tr>
</thead>
<tbody>
<tr>
<td>Backend API / 6.3 incident routes</td>
<td><a href="http://127.0.0.1:18080/docs">Swagger UI</a><br><a href="http://127.0.0.1:18080/health/ready">Dependency readiness</a></td>
<td><code>kubectl port-forward -n opspilot svc/opspilot-backend 18080:8080 --address 127.0.0.1</code></td>
<td><code>Invoke-RestMethod http://127.0.0.1:18080/health/ready</code></td>
</tr>
<tr>
<td>PostgreSQL</td>
<td><code>127.0.0.1:5433</code> · database <code>opspilot</code>, role <code>opspilot_app</code>; password stays in the Kubernetes Secret</td>
<td><code>kubectl port-forward -n data svc/postgresql 5433:5432 --address 127.0.0.1</code></td>
<td><code>kubectl exec -it -n data statefulset/postgresql -- sh -c 'PGPASSWORD="$OPSPILOT_APP_PASSWORD" psql -h 127.0.0.1 -U opspilot_app -d opspilot'</code></td>
</tr>
<tr>
<td>Redis</td>
<td><code>127.0.0.1:16379</code> · Redis DB <code>0</code>; authentication required</td>
<td><code>kubectl port-forward -n data svc/redis 16379:6379 --address 127.0.0.1</code></td>
<td><code>kubectl exec -it -n data statefulset/redis -- sh -c 'REDISCLI_AUTH="$REDIS_PASSWORD" redis-cli -h 127.0.0.1'</code></td>
</tr>
<tr>
<td>Grafana payment dashboard</td>
<td><a href="http://127.0.0.1:13000/d/payment-service-overview/payment-service-overview?orgId=1">Payment Service Overview</a> · <a href="http://127.0.0.1:13000/explore">Grafana Explore / Loki</a></td>
<td><code>kubectl port-forward -n monitoring svc/kube-prometheus-stack-grafana 13000:80</code></td>
<td>Use the browser links; Grafana credentials remain in the monitoring Secret.</td>
</tr>
<tr>
<td>Prometheus</td>
<td><a href="http://127.0.0.1:19091/targets">Targets</a> · <a href="http://127.0.0.1:19091/alerts">Alerts</a> · <a href="http://127.0.0.1:19091/query">Query</a></td>
<td><code>kubectl port-forward -n monitoring svc/kube-prometheus-stack-prometheus 19091:9090</code></td>
<td>Use the browser links while the forward is running.</td>
</tr>
<tr>
<td>Alertmanager</td>
<td><a href="http://127.0.0.1:9093">Alertmanager status</a></td>
<td><code>kubectl port-forward -n monitoring svc/kube-prometheus-stack-alertmanager 9093:9093</code></td>
<td>Use the browser link while the forward is running.</td>
</tr>
</tbody>
</table>

For the existing sample-app port map and dashboard links, see
[Phase 4 local port-forward map](#local-port-forward-map). If a port is
occupied, keep its existing forward or choose another free port and change the
local address to match. PostgreSQL/Redis use TCP clients, not browser pages.

### Restart and persistence checks

~~~powershell
kubectl exec -n data statefulset/postgresql -- sh -c 'PGPASSWORD="$OPSPILOT_APP_PASSWORD" psql -h 127.0.0.1 -U opspilot_app -d opspilot -c "INSERT INTO backend_metadata (key,value) VALUES (''restart_check'',''persisted'') ON CONFLICT (key) DO UPDATE SET value=EXCLUDED.value;"'
kubectl rollout restart statefulset/postgresql -n data
kubectl rollout status statefulset/postgresql -n data --timeout=240s
kubectl exec -n data statefulset/postgresql -- sh -c 'PGPASSWORD="$OPSPILOT_APP_PASSWORD" psql -h 127.0.0.1 -U opspilot_app -d opspilot -Atc "SELECT value FROM backend_metadata WHERE key = ''restart_check'';"'
kubectl rollout restart deployment/opspilot-worker -n opspilot
kubectl rollout status deployment/opspilot-worker -n opspilot --timeout=180s
kubectl logs -n opspilot deployment/opspilot-worker --tail=30
~~~

Observed PostgreSQL result after restart: `persisted`; PVC `data-postgresql-0` remained Bound at 2Gi. Worker returned Ready after restart and logs showed `worker_started` and `job_processed` for probe `d0364dfd-3423-415e-a9a2-8cfac917a359`. Both pods ran on the kind worker. Postgres and Redis PVCs remained Bound at 2Gi and 1Gi. An initial Redis UID mismatch and missing namespace-scoped Secret were corrected before successful rollout; the credential values were rotated and were not committed.

#### Phase 6.2 execution screenshot

The live API readiness response is `ready`, confirming the API can reach its
PostgreSQL and Redis dependencies. Chrome's Pretty print option is enabled in
this capture.

![Backend readiness response with Chrome Pretty print enabled](docs/backend/evidence/backend-readiness-postgres-redis-pretty.jpg)

### Data and queue topology

~~~mermaid
flowchart LR
    API[FastAPI API<br/>namespace opspilot] -->|SQLAlchemy async pool<br/>size 5, overflow 2| PG[(PostgreSQL<br/>namespace data)]
    API -->|enqueue probe| Redis[(Redis AOF<br/>namespace data)]
    Worker[Redis queue worker<br/>namespace opspilot] -->|BLPOP jobs| Redis
    PG --- PGV[(2Gi PVC)]
    Redis --- RV[(1Gi PVC)]
    classDef app fill:#E8EAF6,stroke:#3949AB,color:#1A237E
    classDef data fill:#E8F5E9,stroke:#388E3C,color:#1B5E20
    class API,Worker app
    class PG,Redis,PGV,RV data
~~~

### Bash / Git Bash equivalents

~~~bash
test "$(kubectl config current-context)" = kind-opspilot
DB_ADMIN_PASSWORD="$(openssl rand -hex 32)"
DB_APP_PASSWORD="$(openssl rand -hex 32)"
REDIS_PASSWORD="$(openssl rand -hex 32)"
for namespace in data opspilot; do
  kubectl create secret generic data-credentials -n "$namespace" \\
    --from-literal="postgres-password=$DB_ADMIN_PASSWORD" \\
    --from-literal="app-password=$DB_APP_PASSWORD" \\
    --from-literal="redis-password=$REDIS_PASSWORD" \\
    --dry-run=client -o yaml | kubectl apply -f -
done
kubectl create configmap postgresql-bootstrap -n data \\
  --from-file=01-create-app-role.sh=infrastructure/data/postgres-init.sh \\
  --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f infrastructure/data/postgres.yaml
kubectl apply -f infrastructure/data/redis.yaml
docker build -t opspilot/backend:0.1.0 -f backend/Dockerfile backend
kind load docker-image opspilot/backend:0.1.0 --name opspilot
kubectl apply -f infrastructure/data/backend.yaml
kubectl rollout status statefulset/postgresql -n data --timeout=240s
kubectl rollout status statefulset/redis -n data --timeout=240s
kubectl rollout status deployment/opspilot-backend -n opspilot --timeout=180s
kubectl rollout status deployment/opspilot-worker -n opspilot --timeout=180s
~~~

In a separate Bash terminal, keep the database forward running, then apply the migration using the same app password variable:

~~~bash
kubectl port-forward -n data svc/postgresql 5433:5432 --address 127.0.0.1
~~~

~~~bash
OPSPILOT_BACKEND_DATABASE_URL="postgresql+asyncpg://opspilot_app:${DB_APP_PASSWORD}@127.0.0.1:5433/opspilot" \\
  (cd backend && .venv/bin/python -m alembic -c alembic.ini upgrade head)
~~~

For Bash persistence and worker-restart commands, use the equivalent `kubectl exec`, `kubectl rollout restart`, and `kubectl logs` commands from the PowerShell block above; namespace names and expected result (`persisted`, then `job_processed`) are the same.

## 6.3 Incident domain

**Status: implemented and verified** in the local `kind-opspilot`
cluster. The backend stores incidents and related domain records in PostgreSQL,
supports incident create/list/get/state transition and alert ingestion, and
deduplicates incidents by `dedup_key` and alerts by stable `fingerprint`.

- [x] Add Incident, Alert, Investigation, Evidence, RootCauseHypothesis,
      RemediationPlan, Approval, Execution, and AuditEvent SQLAlchemy models.
- [x] Add indexes for incident status/severity, service/environment, creation
      time, alert receipt, evidence, hypotheses, and audit history.
- [x] Add database checks for incident severity/status, investigation status,
      hypothesis confidence, and remediation/approval state.
- [x] Add unique incident `dedup_key`, alert `fingerprint`, and execution
      `idempotency_key` constraints.
- [x] Add the incident lifecycle state machine and reject illegal transitions.
- [x] Persist and retrieve incidents through the versioned REST API.
- [x] Ingest alert records; repeated fingerprints increment `occurrence_count`
      and return the original incident.
- [x] Persist audit events for incident creation, status changes, and alert
      receipt.
- [x] Add Alembic revision `0002_incident_domain` and upgrade the local database.
- [x] Add database-backed API tests and an Alembic upgrade test using a
      disposable SQLite database.
- [x] Build/load the updated backend image and roll out API and worker.

### Domain model and workflow

~~~mermaid
flowchart LR
  Alert[Alert fingerprint] -->|deduplicates| Incident[Incident dedup_key]
  Incident --> Investigation
  Investigation --> Evidence
  Incident --> Hypothesis[Root cause hypothesis]
  Incident --> Plan[Remediation plan]
  Plan --> Approval
  Plan --> Execution[Idempotent execution]
  Incident --> Audit[Audit events]
  Incident --> State[Open → Acknowledged → Investigating → Mitigated → Resolved → Closed]
  classDef intake fill:#FFF3E0,stroke:#EF6C00,color:#E65100
  classDef record fill:#E3F2FD,stroke:#1E88E5,color:#0D47A1
  classDef control fill:#E8F5E9,stroke:#43A047,color:#1B5E20
  class Alert intake
  class Incident,Investigation,Evidence,Hypothesis,Plan record
  class Approval,Execution,Audit,State control
~~~

### Apply the migration and update the local backend

The PostgreSQL port-forward must run in a separate terminal. Re-create it if
the forwarding process ended after the database Pod restarted, and leave it
open while applying migrations.

~~~powershell
kubectl port-forward -n data svc/postgresql 5433:5432 --address 127.0.0.1
~~~

~~~powershell
& ./scripts/backend/run-migrations.ps1
kubectl exec -n data statefulset/postgresql -- psql -U postgres_admin -d opspilot -c 'SELECT version_num FROM alembic_version;'
docker build -t opspilot/backend:0.1.0 -f backend/Dockerfile backend
kind load docker-image opspilot/backend:0.1.0 --name opspilot
kubectl rollout restart deployment/opspilot-backend deployment/opspilot-worker -n opspilot
kubectl rollout status deployment/opspilot-backend -n opspilot --timeout=180s
kubectl rollout status deployment/opspilot-worker -n opspilot --timeout=180s
kubectl get pods -n opspilot -o wide
~~~

Expected migration revision is `0002_incident_domain`; both deployments should
finish with Ready Pods. The helper reads the app password from Kubernetes
Secret in memory and clears its environment variable on exit.

### Verify API persistence, lifecycle transitions, and alert deduplication

Keep this API forward open in a separate terminal; re-create it after the
rollout if the prior forward stopped:

~~~powershell
kubectl port-forward -n opspilot svc/opspilot-backend 18080:8080 --address 127.0.0.1
~~~

~~~powershell
$base = 'http://127.0.0.1:18080'
Invoke-RestMethod "$base/health/ready"
$tag = [guid]::NewGuid().ToString('N')
$body = @{dedup_key="manual:$tag"; title='Manual incident API check'; service='payment-service'; environment='local'; severity='low'}
$incident = Invoke-RestMethod -Method Post -Uri "$base/api/v1/incidents" -ContentType 'application/json' -Body ($body | ConvertTo-Json)
$duplicate = Invoke-WebRequest -Method Post -Uri "$base/api/v1/incidents" -ContentType 'application/json' -Body ($body | ConvertTo-Json)
if (($duplicate.Content | ConvertFrom-Json).id -ne $incident.id) { throw 'Dedup key returned a different incident.' }
Invoke-RestMethod "$base/api/v1/incidents/$($incident.id)"
Invoke-RestMethod "$base/api/v1/incidents?limit=20"
Invoke-RestMethod -Method Post -Uri "$base/api/v1/incidents/$($incident.id)/transitions" -ContentType 'application/json' -Body (@{status='investigating'; actor='manual-check'} | ConvertTo-Json)
try { Invoke-RestMethod -Method Post -Uri "$base/api/v1/incidents/$($incident.id)/transitions" -ContentType 'application/json' -Body (@{status='closed'; actor='manual-check'} | ConvertTo-Json); throw 'Invalid transition unexpectedly succeeded.' } catch { if ($_.Exception.Response.StatusCode.value__ -ne 409) { throw } }
$alert = @{fingerprint="manual-fingerprint:$tag"; dedup_key="manual-alert:$tag"; title='Manual alert dedup check'; service='payment-service'; environment='local'; severity='medium'; labels=@{alertname='ManualCheck'}; annotations=@{summary='Controlled validation'}}
$first = Invoke-RestMethod -Method Post -Uri "$base/api/v1/incidents/alerts" -ContentType 'application/json' -Body ($alert | ConvertTo-Json -Depth 5)
$second = Invoke-RestMethod -Method Post -Uri "$base/api/v1/incidents/alerts" -ContentType 'application/json' -Body ($alert | ConvertTo-Json -Depth 5)
[pscustomobject]@{incidentId=$incident.id; duplicateIncidentHttpStatus=$duplicate.StatusCode; transitionedStatus='investigating'; firstAlertDeduplicated=$first.deduplicated; secondAlertDeduplicated=$second.deduplicated; alertOccurrences=$second.alert_occurrences} | ConvertTo-Json -Compress
~~~

Expected results: readiness `ready`; incident create `201`, repeated
`dedup_key` returns `200`; GET returns the same ID; valid transition returns
`investigating`; alert ingest returns `deduplicated=false` then `true`, with
`alert_occurrences=2`. Invalid state transitions return HTTP `409`.

### Re-run automated validation

~~~powershell
backend/.venv/Scripts/python.exe -m pip install -e "backend[dev]"
backend/.venv/Scripts/ruff.exe check backend
backend/.venv/Scripts/python.exe -m pytest backend/tests -q
~~~

**Observed results:** Ruff passed; all 9 backend tests passed, including API
create/list/get/transition, repeated incident key, repeated alert fingerprint,
execution idempotency uniqueness, and Alembic upgrade on a disposable SQLite
database. The live migration query returned `0002_incident_domain`. PostgreSQL
API smoke checks returned `/health/ready = ready`, transitioned an incident
to `investigating`, and returned alert occurrence count `2` for the repeated
fingerprint. PostgreSQL contained 2 incidents, 1 alert, and 4 audit events
after the smoke check; these local verification records are retained.

#### Phase 6.3 execution screenshot

The live Swagger UI shows the running service's incident create/list/get,
transition, and alert-ingest routes.

![Live OpsPilot API Swagger UI showing incident routes](docs/backend/evidence/incident-domain-api-swagger.jpg)

**Visual evidence:** The Mermaid domain diagram above documents relationships
and lifecycle. These screenshots supplement the recorded test and live
smoke-check results.

**Acceptance criteria:** API persists, retrieves, deduplicates, and transitions
incidents without AI integration. **Complete.**

# 7. Alertmanager integration

-   [x] Define the Alertmanager v4 webhook request schema.
-   [x] Validate payload status, receiver, timestamps, labels, annotations, and alert batch bounds.
-   [x] Normalize labels and annotations with allowlists and secret-pattern redaction.
-   [x] Calculate stable alert fingerprints and incident deduplication keys.
-   [x] Persist incoming alerts and audit events in PostgreSQL.
-   [x] Create or update the incident and severity.
-   [x] Persist and enqueue a deterministic investigation task.
-   [x] Return HTTP 202 after persistence and bounded queue delivery.
-   [x] Handle duplicate webhook delivery idempotently.
-   [x] Handle malformed payload with a generic HTTP 422 response.
-   [x] Handle database and Redis failure with safe HTTP 503 responses and `Retry-After: 5`.
-   [x] Add integration tests for valid, duplicate, batched, resolved, malformed, and failure cases.
-   [x] Route a firing Prometheus payment alert through Alertmanager into the backend in the live kind cluster.

**Acceptance criteria:** Met. The Prometheus `PaymentServiceHigh5xxRate`
alert fired from controlled sample-app behavior, Alertmanager selected the
`opspilot-webhook` receiver, and the API persisted exactly one matching
incident, alert, investigation, and two audit records. The worker consumed
the investigation. Two identical webhook replays reused the incident and
investigation; no duplicate rows were added.

### Alert-to-incident flow

```mermaid
flowchart LR
    Prom[Prometheus alert rule] --> AM[Alertmanager v4 notification]
    AM --> API[Validate and normalize webhook]
    API -->|one DB transaction| DB[(PostgreSQL: alert, incident, audit, investigation)]
    DB -->|HTTP 202 after persist| AM
    API -->|stable investigation ID, Redis SET NX + RPUSH| Queue[(Redis job queue)]
    Queue --> Worker[Investigation worker]
    Retry[Repeated webhook delivery] --> API
    API -->|same fingerprint and IDs| DB

    classDef observability fill:#FFF3E0,stroke:#F57C00,color:#E65100
    classDef platform fill:#E8EAF6,stroke:#3949AB,color:#1A237E
    classDef data fill:#E8F5E9,stroke:#388E3C,color:#1B5E20
    classDef infrastructure fill:#ECEFF1,stroke:#455A64,color:#263238
    class Prom,AM observability
    class API,Worker platform
    class DB,Queue data
    class Retry infrastructure
```

### Request, normalization, and retry behavior

`backend/app/alertmanager.py` accepts the Alertmanager v4 envelope fields
`version`, `status`, `receiver`, `groupKey`, `externalURL`, `groupLabels`,
`commonLabels`, `commonAnnotations`, and `alerts`. Each alert is validated
for firing/resolved state, a start time, bounded metadata maps, and optional
fingerprint/end time/generator URL. A batch contains 1–100 alerts.

Only operational labels (`alertname`, `cluster`, `environment`, `job`,
`namespace`, `scenario`, `service`, `severity`, and `team`) and annotations
(`summary`, `description`, and `runbook_url`) are stored. Disallowed
high-cardinality labels such as `pod` are dropped. Text matching common
credential forms is redacted before persistence. The alert fingerprint is
SHA-256-derived from Alertmanager's supplied fingerprint (or normalized
labels if absent). The incident key groups by alert name, environment,
namespace, scenario, and service so multiple pod alerts can share one
incident while preserving separate alert rows.

PostgreSQL commits the alert, incident update/create, audit events, and
deterministic investigation row before Redis enqueue. A Redis Lua script
uses `SET NX` plus `RPUSH` atomically with the investigation ID, making a
retry after a queue outage safe. Database failures return HTTP 503 before
acknowledgement; Redis failures return HTTP 503 after the durable incident
is saved, so Alertmanager can retry without creating another incident or
task. Malformed payloads return HTTP 422 without echoing the raw body.

### Files and live port map

<table>
<thead><tr><th style="background-color:#1976D2;color:#FFFFFF;">Area</th><th style="background-color:#1976D2;color:#FFFFFF;">Path or local link</th><th style="background-color:#1976D2;color:#FFFFFF;">How to open / verify</th></tr></thead>
<tbody>
<tr><td>Webhook implementation</td><td><code>backend/app/alertmanager.py</code></td><td>Schema, normalization, persistence, deduplication, response and retry handling.</td></tr>
<tr><td>Tracked Alertmanager route</td><td><code>infrastructure/monitoring/prometheus/alertmanager-opspilot.yaml</code></td><td>Version-controlled `opspilot-webhook` receiver for payment-service alerts.</td></tr>
<tr><td>Integration tests</td><td><code>backend/tests/test_alertmanager.py</code></td><td><code>backend/.venv/Scripts/python.exe -m pytest backend/tests/test_alertmanager.py -q</code></td></tr>
<tr><td>OpsPilot API and Swagger</td><td><a href="http://127.0.0.1:18080/docs">http://127.0.0.1:18080/docs</a></td><td><code>kubectl port-forward -n opspilot svc/opspilot-backend 18080:8080 --address 127.0.0.1</code></td></tr>
<tr><td>Alertmanager</td><td><a href="http://127.0.0.1:9093">http://127.0.0.1:9093</a></td><td><code>kubectl port-forward -n monitoring svc/kube-prometheus-stack-alertmanager 9093:9093 --address 127.0.0.1</code></td></tr>
<tr><td>Prometheus alert rule</td><td><a href="http://127.0.0.1:19091/alerts">http://127.0.0.1:19091/alerts</a></td><td><code>kubectl port-forward -n monitoring svc/kube-prometheus-stack-prometheus 19091:9090 --address 127.0.0.1</code></td></tr>
<tr><td>Payment sample service</td><td><a href="http://127.0.0.1:8002/health">http://127.0.0.1:8002/health</a></td><td><code>kubectl port-forward -n demo-app svc/payment-service 8002:8000 --address 127.0.0.1</code></td></tr>
</tbody>
</table>

Reuse the existing port-forward terminals. Start a new forward only when
that local port is not already listening. The active PostgreSQL forward is
`127.0.0.1:5433` and remains open for database inspection.

### Rebuild and deploy the webhook backend

Run from the repository root after changing the webhook, API, or worker:

```powershell
docker build -t opspilot/backend:0.1.0 -f backend/Dockerfile backend
kind load docker-image opspilot/backend:0.1.0 --name opspilot
kubectl rollout restart deployment/opspilot-backend deployment/opspilot-worker -n opspilot
kubectl rollout status deployment/opspilot-backend -n opspilot --timeout=180s
kubectl rollout status deployment/opspilot-worker -n opspilot --timeout=180s
helm upgrade kube-prometheus-stack prometheus-community/kube-prometheus-stack --version 94.5.0 --namespace monitoring --reset-values --values infrastructure/monitoring/prometheus/values.yaml --values infrastructure/monitoring/prometheus/alertmanager-opspilot.yaml --wait --timeout 10m
```

### Live end-to-end verification performed

The live test generated 30 controlled HTTP 500 responses through
`/demo/fail`. Prometheus evaluated the 5xx ratio at approximately 22.4%,
and `PaymentServiceHigh5xxRate` transitioned to `firing`. Alertmanager's
API showed the active alert routed to `opspilot-webhook`. The backend then
created the payment incident, persisted the alert and investigation, and
the worker logged `investigation_task_received`.

PowerShell commands used to create and inspect the live alert:

```powershell
$codes = @(1..30 | ForEach-Object { (Invoke-WebRequest -Uri 'http://127.0.0.1:8002/demo/fail' -SkipHttpErrorCheck -TimeoutSec 5).StatusCode }); "requests=$($codes.Count) controlled_5xx=$(@($codes | Where-Object { $_ -ge 500 }).Count)"
$query = 'ALERTS{alertname="PaymentServiceHigh5xxRate"}'; $uri = 'http://127.0.0.1:19091/api/v1/query?query=' + [uri]::EscapeDataString($query); (Invoke-RestMethod -Uri $uri).data.result | ConvertTo-Json -Depth 5
$alerts = Invoke-RestMethod -Uri 'http://127.0.0.1:9093/api/v2/alerts'; $alerts | Where-Object { $_.labels.alertname -eq 'PaymentServiceHigh5xxRate' } | Select-Object -First 1 | ConvertTo-Json -Depth 5
Invoke-RestMethod -Uri 'http://127.0.0.1:18080/api/v1/incidents?limit=200' | Where-Object { $_.title -eq 'Payment service is returning HTTP 5xx responses' } | ConvertTo-Json -Depth 5
```

Two identical Alertmanager v4 payload replays were posted to the webhook.
Both returned `status=accepted`, `deduplicated_alerts=1`,
`incidents_created=0`, and `investigations_queued=0`, with the same incident
ID. PostgreSQL reported one matching incident, one alert row with
`occurrence_count=3` (the real delivery plus two replays), one investigation,
and two audit events. The worker log showed one investigation job for that
incident.

For a focused automated verification, run:

```powershell
backend/.venv/Scripts/ruff.exe check backend
backend/.venv/Scripts/python.exe -m pytest backend/tests -q
```

**Observed results:** All 16 backend tests passed; Ruff reported “All checks
passed!”. Helm revision 5 deployed with chart `kube-prometheus-stack-94.5.0`;
the API readiness endpoint returned `ready`, the webhook route appeared in
OpenAPI, Alertmanager returned `OK` from `/-/ready`, and the worker consumed
the investigation. The integration-test file covers malformed payloads,
safe redaction/allowlisting, duplicate delivery, one-incident grouping for
multiple pod alerts, resolved alerts, database failure, and Redis retry.

#### Phase 7 execution evidence

This visual is rendered from the actual command and live API/database
outputs. The following five supplied images are screenshots of
Prometheus and Alertmanager and are included as supplementary observability
evidence.

![Alertmanager grouped alert view; the payment-service receiver is not visible in this capture](docs/backend/evidence/phase7/alertmanager-grouped-alerts.png)

Alertmanager groups are visible; this capture does not show the payment-service webhook receiver.

![Prometheus Alerts page showing payment alert rules inactive and failure-scenario alerts firing](docs/backend/evidence/phase7/prometheus-alerts-overview.png)

Payment 5xx, latency, and restart rules are inactive in this capture; failure-scenario alerts are firing.

![Prometheus rule health showing payment-service rules evaluating successfully](docs/backend/evidence/phase7/prometheus-rule-health.png)

The payment-service alert rules report healthy evaluations in Prometheus.

![Prometheus target health showing payment-service and Alertmanager scrape targets up](docs/backend/evidence/phase7/prometheus-target-health.png)

Prometheus reports the payment-service and Alertmanager scrape targets as UP.

![Prometheus query results for ALERTS with alertstate firing](docs/backend/evidence/phase7/prometheus-firing-alerts-query.png)

The query returns firing alert series; the visible results are cluster and failure-scenario alerts.

The SVG below is a generated visual report, not a browser or desktop
screenshot. The supplied captures above are direct screenshots.

![Phase 7 Prometheus, Alertmanager, backend persistence, worker, and duplicate-delivery execution evidence](docs/backend/evidence/phase7-alertmanager-webhook-execution.svg)

# 8. Claude integration

## 8.1 API client

-   [x] Obtain Anthropic API access.
-   [x] Store API key in local secret configuration.
-   [x] Add Anthropic Python SDK.
-   [x] Make model ID configurable.
-   [x] Add API timeout.
-   [x] Add retry policy for transient errors.
-   [x] Handle rate limits.
-   [x] Track token usage.
-   [x] Estimate cost per investigation.
-   [x] Add per-incident cost ceiling.
-   [x] Redact secrets before model transmission.
-   [x] Add mocked Claude tests.

## 8.2 Investigation orchestration

-   [x] Create versioned SRE system prompt.
-   [x] Define investigation context schema.
-   [x] Define allowed tool schemas.
-   [x] Implement bounded tool-use loop.
-   [x] Validate every tool request.
-   [x] Enforce maximum turns.
-   [x] Enforce maximum tool calls.
-   [x] Enforce wall-clock timeout.
-   [x] Persist tool-call audit events.
-   [x] Preserve partial evidence.
-   [x] Validate final report schema.
-   [x] Reject malformed output.
-   [x] Add prompt-injection test cases.
-   [x] Record model and prompt versions.

## 8.3 Structured RCA

-   [x] Define evidence schema.
-   [x] Define observation schema.
-   [x] Define hypothesis schema.
-   [x] Define confidence enum.
-   [x] Define alternative explanation schema.
-   [x] Require evidence references for factual claims.
-   [x] Add missing-information field.
-   [x] Add report validation.
-   [x] Add RCA evaluation dataset.

**Acceptance criteria:** Claude can investigate a known failure using
read-only tools and return a validated, evidence-linked report.

### Phase 8 implementation and execution notes

**Status:** the API client, bounded read-only orchestration, structured
report, database persistence, and mocked tests are implemented. Provider
selection now supports Anthropic Claude and Meta Model API. The selector
chooses the matching provider key/model; the worker maps only that selected
key into the Kubernetes Secret. A live provider call is still pending a
fresh, rotated credential and has not been made from this work session.

Implemented in backend/app/investigation.py and
backend/app/prompts/sre_investigator_v1.md. The two available model tools
are query_metrics (three fixed payment-service PromQL signals) and
search_logs (payment-service LogQL, at most 60 minutes). There is no
arbitrary query, shell, Kubernetes write, or remediation tool. Requests
are capped by input size, output tokens, four turns, six tool calls, a
60-second wall clock, SDK retry/timeout settings, and a cumulative per-
incident cost ceiling. Tool calls, model/prompt versions, usage, estimates,
evidence, and validated hypotheses are stored against the incident.

Migration 0003_investigation_usage adds model, prompt version, token
usage, estimated cost, and error-code fields. The manual endpoint is
POST /api/v1/incidents/{incident_id}/investigations; check results with
GET /api/v1/incidents/{incident_id}/investigations. API docs are at
[Swagger](http://127.0.0.1:18080/docs) while the backend port-forward in
the [local port table](#local-port-forward-map) is running.

Install and validate the backend package from PowerShell:

~~~powershell
Set-Location backend
.\.venv\Scripts\python.exe -m pip install -e '.[dev]'
.\.venv\Scripts\ruff.exe check app tests migrations
.\.venv\Scripts\pytest.exe
Set-Location ..
~~~

Build and deploy the backend after code changes:

~~~powershell
docker build -t opspilot/backend:0.1.0 -f backend/Dockerfile backend
kind load docker-image opspilot/backend:0.1.0 --name opspilot
kubectl apply -f infrastructure/data/backend.yaml
kubectl rollout status deployment/opspilot-backend -n opspilot --timeout=180s
kubectl rollout status deployment/opspilot-worker -n opspilot --timeout=180s
~~~

To select a provider, set `OPSPILOT_BACKEND_AI_PROVIDER=meta` or
`anthropic` in the ignored root `.env`. Set the matching key
(`OPSPILOT_BACKEND_META_API_KEY` or
`OPSPILOT_BACKEND_ANTHROPIC_API_KEY`) and leave the other key empty. Set
provider-specific model names and token rates there as needed. Configure the
selected local Kubernetes credential and restart the deployments with:

~~~powershell
.\scripts\backend\configure-ai-provider.ps1
~~~

The helper creates/updates `ai-credentials` in namespace `opspilot` with
only the selected API key and writes non-secret provider settings to
`opspilot-ai-config`. The worker uses the Anthropic SDK for both vendors;
Meta uses `https://api.meta.ai` and defaults to `muse-spark-1.3`. A new
migration records provider name on each investigation. Queue an investigation
for a known incident only after reviewing your provider account's billing
mode; confirm status=completed, evidence IDs, hypotheses, provider/model,
prompt version, token counts, and estimated cost. No live provider request
was made while implementing the selector.

Security follow-up: a live Meta key was found in `.env.example` and exposed
during inspection. It has been removed from the example and both old
malformed credential entries have been cleared from the local `.env`. Revoke
that key in Meta's Model API dashboard, create a replacement, and enter the
replacement only in ignored `.env`. Do not reuse the exposed key.

The Meta Model API uses pay-as-you-go billing. The currently documented
standard Muse Spark rate is $1.25/1M input tokens and $4.25/1M output tokens;
Meta contributor mode is discounted in exchange for permission to use
submitted content for model training. Verify current rates and data-use mode
at [Meta pricing](https://dev.meta.ai/docs/pricing-rate-limits) before use.
The [Meta quickstart](https://dev.meta.ai/docs/quickstart) documents the
Anthropic-compatible Messages API base URL and Muse Spark model.

The Phase 8 image in docs/backend/evidence/phase8-runtime-status.svg
summarizes the actual local service checks and open ports. It is a
generated diagram, not a browser screenshot.

#### Phase 8 local execution evidence

The backend changes were linted and tested, built into the local image,
loaded into kind, and rolled out to both backend Deployments. Existing
port-forward terminals were preserved. Actual command results:

~~~text
Ruff: All checks passed
pytest: 23 passed, 1 Starlette/httpx deprecation warning
OpsPilot API /health/ready: ready
Payment Service /health: ok
Prometheus /-/ready: Prometheus Server is Ready
Alertmanager /-/ready: OK
Grafana /api/health: database ok, version 13.3.2
Loki /loki/api/v1/status/buildinfo: version 3.7.11
Read-only query_metrics(http_5xx_rate): 0 series (no recent 5xx traffic)
Read-only search_logs(10 minutes): 10 log streams
~~~

A live API/worker queue smoke test created an isolated local incident and
enqueued one investigation. With no Anthropic credential configured, the
worker persisted status `failed`, error code `ai_provider_not_configured`, model
`claude-opus-5-5`, and prompt version `sre-investigator-v1`; its structured
log recorded the same safe failure. No request was sent to Anthropic. The
run was a deliberate fail-closed check, not a successful Claude analysis.

Commands used from the repository root in PowerShell:

~~~powershell
docker build -t opspilot/backend:0.1.0 -f backend/Dockerfile backend
kind load docker-image opspilot/backend:0.1.0 --name opspilot
kubectl apply -f infrastructure/data/backend.yaml
kubectl rollout status deployment/opspilot-backend -n opspilot --timeout=180s
kubectl rollout status deployment/opspilot-worker -n opspilot --timeout=180s
Invoke-RestMethod http://127.0.0.1:18080/health/ready
Invoke-RestMethod http://127.0.0.1:8002/health
Invoke-RestMethod http://127.0.0.1:19091/-/ready
Invoke-RestMethod http://127.0.0.1:9093/-/ready
Invoke-RestMethod http://127.0.0.1:13000/api/health
Invoke-RestMethod http://127.0.0.1:13100/loki/api/v1/status/buildinfo
kubectl logs -n opspilot deployment/opspilot-worker --since=2m
~~~

The read-only Prometheus/Loki adapter was also invoked directly with
`ReadOnlyEvidenceTools` and local endpoint overrides; it returned a valid
Prometheus result envelope and Loki log streams. Repeat the unit suite with
`Set-Location backend; .\\.venv\\Scripts\\ruff.exe check app tests migrations; .\\.venv\\Scripts\\pytest.exe`.

![Phase 8 endpoint checks, read-only metrics/log smoke results, and safe Claude credential gate](docs/backend/evidence/phase8-runtime-status.svg)

#### Phase 8 endpoint screenshots and execution image

The two supplied browser captures show the Loki build-info response and
payment-service health response with Chrome's Pretty-print option enabled.
They are stored as-is in the Phase 8 evidence folder. I did not control the
desktop or take browser screenshots. The additional endpoint image below is
generated from fresh terminal/API checks and is explicitly labeled as an
evidence graphic.

![Loki build-info JSON at the local gateway with Pretty-print enabled](docs/backend/evidence/phase8/loki-buildinfo-pretty.png)

*Loki gateway returned version 3.7.11 at port 13100; the supplied capture shows JSON pretty-print enabled.*

![Payment-service health JSON with Pretty-print enabled](docs/backend/evidence/phase8/payment-health-pretty.png)

*Payment service health endpoint returned {"status":"ok"} at port 8002; the supplied capture shows JSON pretty-print enabled.*

![Fresh terminal verification of the API, payment service, Prometheus, Alertmanager, Grafana, Loki, and backend workloads](docs/backend/evidence/phase8/live-endpoint-checks.svg)

*Generated evidence graphic from fresh PowerShell endpoint requests and `kubectl get pods`; it is not a desktop/browser screenshot.*

#### Live provider verification gate

**Current choice:** Meta Model API is selected in the local `.env`; Claude
(Anthropic) remains an available alternative. The key selector and Meta SDK
base URL are implemented, but the credential found during setup was exposed
in an example file. That key has been removed from the tracked example and
cleared from local `.env`; revoke it and create a replacement before running
the helper. Do not reuse the disclosed key.

The setup guide requires provider credentials to be stored under one of these
local environment names, never in chat or Git:

- `OPSPILOT_BACKEND_AI_PROVIDER=meta` with `OPSPILOT_BACKEND_META_API_KEY`
- `OPSPILOT_BACKEND_AI_PROVIDER=anthropic` with `OPSPILOT_BACKEND_ANTHROPIC_API_KEY`

Set the matching key in the ignored root `.env`, leave the other key blank,
then run this from the repository root. The helper creates the ConfigMap and
Secret in `opspilot` and restarts the API and worker without printing the key:

~~~powershell
docker build -t opspilot/backend:0.1.0 -f backend/Dockerfile backend
kind load docker-image opspilot/backend:0.1.0 --name opspilot
kubectl apply -f infrastructure/data/ai-provider-config.yaml
kubectl apply -f infrastructure/data/backend.yaml
# Keep PostgreSQL forwarded on localhost:5433 before running migrations.
.\scripts\backend\run-migrations.ps1
.\scripts\backend\configure-ai-provider.ps1
kubectl get configmap opspilot-ai-config -n opspilot -o name
kubectl get secret ai-credentials -n opspilot -o name
kubectl rollout status deployment/opspilot-backend -n opspilot --timeout=180s
kubectl rollout status deployment/opspilot-worker -n opspilot --timeout=180s
~~~

The config map contains provider selection, model names, token rates, and the
application-side `$1` estimated cost ceiling. The `ai-credentials` Secret
contains just the selected credential. Meta uses the Anthropic-compatible
Messages API at `https://api.meta.ai` and defaults to `muse-spark-1.3`.
Meta Model API is pay-as-you-go: free credits are account-specific. Current
standard Muse Spark rates are $1.25 per million input tokens and $4.25 per
million output tokens. Meta Contributor mode is discounted in exchange for
permission to use submitted content to train models. Review [current pricing
and data-use terms](https://dev.meta.ai/docs/pricing-rate-limits) before a
live request. Claude uses a separate Anthropic Developer API key and billing
account; see the [Anthropic API key guide](https://platform.claude.com/docs/en/get-api-key).

After rotating the Meta key and applying configuration, create a controlled
5xx incident and queue its investigation. Verify the completed report,
provider/model, evidence IDs, hypotheses, token usage, estimated cost, and
audit events in Swagger/API and the database. No live request was sent while
implementing this selector; a completed provider-backed report remains
pending. The local [API docs](http://127.0.0.1:18080/docs), [Grafana
dashboard](http://127.0.0.1:13000/d/payment-service-overview/payment-service-overview?orgId=1),
[Prometheus alerts](http://127.0.0.1:19091/alerts), and [Grafana
Explore](http://127.0.0.1:13000/explore) work when their port forwards run.

![Current Phase 8 provider credential gate: choose Meta or Anthropic, rotate the exposed Meta credential, then run the provider setup helper](docs/backend/evidence/phase8/claude-credential-gate.svg)

*This previously generated graphic describes an older Claude-only gate; update it when capturing the provider selection after credential rotation. It is not evidence of a live provider request.*

# 9. MCP integrations

## 9.1 Kubernetes MCP

-   [x] Add MCP SDK (`mcp>=1.28,<2.0`) and Kubernetes async client.
-   [x] Implement local Kubernetes MCP stdio server.
-   [x] Implement bounded pod status and deployment status tools.
-   [x] Implement namespace event and container log tools.
-   [x] Implement node readiness and pressure tool.
-   [x] Validate namespaces against `opspilot`, `monitoring`, `data`, and `demo-app` allowlist.
-   [x] Limit output and Kubernetes calls (5-second API cap; log tail maximum 200 lines and 24 KB).
-   [x] Define read-only RBAC in `infrastructure/rbac/mcp-readonly.yaml`; apply it before the worker deployment when enabling cluster access.
-   [x] Add tool contract tests, including real local stdio process discovery.

## 9.2 Observability MCP

-   [x] Implement Prometheus query tool using fixed, allowlisted signals rather than caller-supplied PromQL.
-   [x] Validate query parameters and cap time range to 60 minutes.
-   [x] Limit results to 20 series and 30 samples per series.
-   [x] Implement Loki JSON log search with namespace allowlist.
-   [x] Restrict log search windows to 60 minutes maximum.
-   [x] Limit log responses to 100 lines and 32 KB.
-   [x] Implement firing-alert lookup.
-   [x] Add bounded contract tests and verify observability server tool registration over stdio.

## 9.3 Deployment MCP

-   [~] Optional read-only GitHub token setup is implemented in `scripts/backend/configure-github-readonly-secret.ps1`; do not commit the token. Public metadata can be read without it. Apply a fine-grained token with only Actions and Contents read access for private repos or higher API limits.
-   [x] Implement workflow history, release metadata, and commit metadata tools.
-   [x] Restrict repository identity to configured owner/repository; callers cannot select another repository.
-   [x] Keep GitHub integration GET-only with bounded result counts and response fields.
-   [x] Handle rate-limit responses with one bounded retry.
-   [x] Add mockable integration boundaries; API network/auth remains unverified until configured.

## 9.4 MCP client manager

-   [x] Implement local MCP client lifecycle with one stdio process per server.
-   [x] Configure segregated child-process environments; only the deployment process receives the optional GitHub token.
-   [x] Add startup and reverse-order shutdown handling.
-   [x] Add connection, tool-call, and output-size bounds.
-   [x] Add health checks and one reconnect for read-only calls.
-   [x] Map the 11 provider tools to an explicit internal authorization allowlist and strict Pydantic input schemas.
-   [x] Validate and redact server output before returning evidence to the AI provider.
-   [x] Persist investigation tool calls and evidence through existing audit/evidence records; tests check single-record audit updates.
-   [x] Test server discovery, transport loss/reconnect, result bounds, namespace denial, and tool allowlisting.

**Acceptance criteria:** The integration code lets the configured investigation provider request authorized diagnostic tools through OpsPilot; backend validation and audit persistence are implemented. Live provider-driven invocation and in-cluster RBAC authorization still require credentials and an enabled local cluster.

### Phase 9 architecture

```mermaid
flowchart LR
    AI[Meta or Claude investigation] --> API[OpsPilot worker / policy gate]
    API --> K[Kubernetes MCP\nread-only allowlisted namespaces]
    API --> O[Observability MCP\nfixed PromQL + bounded Loki]
    API --> G[Deployment MCP\nconfigured GitHub repository, GET only]
    K --> E[Validated and redacted evidence]
    O --> E
    G --> E
    E --> DB[(PostgreSQL evidence and audit events)]
    classDef ai fill:#F3E5F5,stroke:#7B1FA2,color:#4A148C
    classDef platform fill:#E8EAF6,stroke:#3949AB,color:#1A237E
    classDef observability fill:#FFF3E0,stroke:#F57C00,color:#E65100
    classDef infrastructure fill:#ECEFF1,stroke:#455A64,color:#263238
    classDef safety fill:#FFEBEE,stroke:#D32F2F,color:#B71C1C
    class AI ai
    class API,DB platform
    class O observability
    class K,G infrastructure
    class E safety
```

### Phase 9 setup and verification (PowerShell)

Run from the repository root. These commands install the dependencies, run local checks, build and load the backend image, then apply the dedicated reader RBAC before the worker deployment. Keep each `kubectl port-forward` or long-running process in its own terminal; this checklist does not stop any existing terminal.

```powershell
Set-Location 'D:\Study\New folder\OPS_Pilot\backend'
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\ruff.exe check app mcp_servers tests
.\.venv\Scripts\pytest.exe tests\test_mcp_contracts.py -q
docker build -t opspilot/backend:0.1.0 -f Dockerfile .
kind load docker-image opspilot/backend:0.1.0 --name opspilot
Set-Location ..
kubectl apply -f infrastructure/rbac/mcp-readonly.yaml
kubectl apply -f infrastructure/data/backend.yaml
kubectl rollout status deployment/opspilot-worker -n opspilot --timeout=180s
kubectl get role,rolebinding -n opspilot,monitoring,data,demo-app
```

For GitHub metadata on private repositories or increased rate limits, add a fine-grained token with read-only Actions and Contents permissions to ignored local `.env` as `OPSPILOT_BACKEND_MCP_GITHUB_TOKEN`, then run:

```powershell
Set-Location 'D:\Study\New folder\OPS_Pilot'
./scripts/backend/configure-github-readonly-secret.ps1
```

The helper accepts a masked prompt when the local value is missing, writes the token into a namespace-scoped Kubernetes Secret, restarts only the worker, and never prints the token. Confirm the setting in `.env.example` for the expected key name; never paste the credential into Markdown or source control.

### Phase 9 execution evidence

**Commands run from the repository root:** `backend\.venv\Scripts\ruff.exe check backend\app backend\mcp_servers backend\tests backend\migrations`, `backend\.venv\Scripts\pytest.exe backend\tests -o addopts='' -q`, and `backend\.venv\Scripts\python.exe -m compileall -q backend\app backend\mcp_servers backend\tests backend\migrations`. Ruff passed; pytest reported **31 passed** with one upstream Starlette/httpx deprecation warning; bytecode compilation completed successfully. Targeted tests start all three stdio servers, discover the 11 registered tools, exercise mocked Prometheus/Loki/GitHub responses, validate limits and denials, and simulate MCP transport recovery. The migration test also exposed and verified a fix for duplicate provider-column creation when upgrading a schema initialized from current model metadata.

The graphic is a generated summary of terminal results, not a desktop or browser screenshot. Live Kubernetes authorization and external GitHub/provider requests are not represented as verified.

![Phase 9 MCP execution summary: test evidence, tools, bounds, and pending live checks](docs/backend/evidence/phase9/mcp-execution-summary.svg)

# 10. Runbook intelligence and deployment correlation

-   [x] Create runbook format and metadata schema.
-   [x] Add initial CrashLoopBackOff runbook.
-   [x] Add high-CPU runbook.
-   [x] Add memory pressure runbook.
-   [x] Add database timeout runbook.
-   [x] Add high-latency runbook.
-   [x] Implement runbook ingestion.
-   [x] Implement retrieval by service and symptom.
-   [x] Add semantic search only when needed.
-   [x] Add pgvector if selected.
-   [x] Record runbook version and source.
-   [x] Implement GitHub deployment correlation.
-   [x] Correlate deployment timestamp with incident onset.
-   [x] Show correlation as a hypothesis, not proof.
-   [x] Add retrieval and correlation tests.

**Acceptance criteria:** Investigation includes relevant runbook
guidance and recent deployment metadata when available.

# 11. Remediation and approvals

## 11.1 Planner
- [x] Define typed remediation action model.
- [x] Define action allowlist.
- [x] Define target namespace allowlist.
- [x] Define parameter bounds.
- [x] Define preconditions.
- [x] Define rollback or recovery considerations.
- [x] Reject arbitrary shell commands.
- [x] Reject arbitrary manifest input.
- [x] Store proposal payload hash.

## 11.2 Approval controller
- [x] Require authenticated approver.
- [x] Check approver role.
- [x] Bind approval to exact action payload.
- [x] Add approval expiry.
- [x] Support rejection.
- [x] Support revocation.
- [x] Prevent self-approval by AI.
- [x] Invalidate approval when proposal changes.
- [x] Add concurrent approval tests.

## 11.3 Executor and verification
- [x] Keep remediation disabled by default.
- [x] Create separate executor identity.
- [x] Grant only narrow Kubernetes permissions.
- [x] Revalidate approval immediately before execution.
- [x] Revalidate incident state.
- [x] Revalidate target and preconditions.
- [x] Implement idempotency key.
- [x] Implement execution timeout.
- [x] Record before/after state where safe.
- [x] Implement one low-risk action in test environment.
- [x] Verify application health after action.
- [x] Record execution and verification results.
- [x] Test expired approval.
- [x] Test duplicate execution request.
- [x] Test executor failure.

**Acceptance criteria:** No write action can execute without an unexpired approval bound to the exact validated proposal.
# 11. Remediation and approvals

## 11.1 Planner

-   [ ] Define typed remediation action model.
-   [ ] Define action allowlist.
-   [ ] Define target namespace allowlist.
-   [ ] Define parameter bounds.
-   [ ] Define preconditions.
-   [ ] Define rollback or recovery considerations.
-   [ ] Reject arbitrary shell commands.
-   [ ] Reject arbitrary manifest input.
-   [ ] Store proposal payload hash.

## 11.2 Approval controller

-   [ ] Require authenticated approver.
-   [ ] Check approver role.
-   [ ] Bind approval to exact action payload.
-   [ ] Add approval expiry.
-   [ ] Support rejection.
-   [ ] Support revocation.
-   [ ] Prevent self-approval by AI.
-   [ ] Invalidate approval when proposal changes.
-   [ ] Add concurrent approval tests.

## 11.3 Executor and verification

-   [ ] Keep remediation disabled by default.
-   [ ] Create separate executor identity.
-   [ ] Grant only narrow Kubernetes permissions.
-   [ ] Revalidate approval immediately before execution.
-   [ ] Revalidate incident state.
-   [ ] Revalidate target and preconditions.
-   [ ] Implement idempotency key.
-   [ ] Implement execution timeout.
-   [ ] Record before/after state where safe.
-   [ ] Implement one low-risk action in test environment.
-   [ ] Verify application health after action.
-   [ ] Record execution and verification results.
-   [ ] Test expired approval.
-   [ ] Test duplicate execution request.
-   [ ] Test executor failure.

**Acceptance criteria:** No write action can execute without an
unexpired approval bound to the exact validated proposal.

# 12. Frontend

-   [ ] Initialize React and TypeScript.
-   [ ] Add routing.
-   [ ] Add API client.
-   [ ] Add authentication boundary.
-   [ ] Build incident list page.
-   [ ] Add severity and status filters.
-   [ ] Build incident detail page.
-   [ ] Display incident timeline.
-   [ ] Display evidence with source and timestamps.
-   [ ] Display RCA hypotheses and confidence.
-   [ ] Display alternative explanations.
-   [ ] Build remediation review page.
-   [ ] Build approval/rejection controls.
-   [ ] Display execution status.
-   [ ] Build postmortem view.
-   [ ] Add loading, empty and error states.
-   [ ] Add accessibility checks.
-   [ ] Add component tests.
-   [ ] Add Playwright E2E tests.

**Acceptance criteria:** An engineer can follow an incident from
detection through investigation, approval and verification in the UI.

# 13. Testing and evaluation

## 13.1 Software tests

-   [ ] Unit tests for incident lifecycle.
-   [ ] Unit tests for deduplication.
-   [ ] Unit tests for tool authorization.
-   [ ] Unit tests for approval validation.
-   [ ] API tests for all critical endpoints.
-   [ ] Database migration tests.
-   [ ] MCP contract tests.
-   [ ] Kubernetes integration tests.
-   [ ] Alertmanager webhook tests.
-   [ ] Frontend component tests.
-   [ ] Full incident E2E test.

## 13.2 AI evaluation

-   [ ] Create versioned incident dataset.
-   [ ] Record expected root cause per scenario.
-   [ ] Record expected evidence per scenario.
-   [ ] Record allowed tools per scenario.
-   [ ] Record safe recommendations per scenario.
-   [ ] Measure top-1 RCA accuracy.
-   [ ] Measure evidence correctness.
-   [ ] Measure unsupported factual claims.
-   [ ] Measure tool selection accuracy.
-   [ ] Measure investigation completion rate.
-   [ ] Measure token and cost per incident.
-   [ ] Measure latency per investigation.
-   [ ] Test prompt injection.
-   [ ] Test missing telemetry.
-   [ ] Test conflicting evidence.
-   [ ] Publish evaluation report.

## 13.3 Resilience tests

-   [ ] Simulate Claude API timeout.
-   [ ] Simulate Claude API rate limit.
-   [ ] Stop an MCP server.
-   [ ] Stop Prometheus.
-   [ ] Stop Loki.
-   [ ] Restart PostgreSQL.
-   [ ] Restart worker during investigation.
-   [ ] Deliver duplicate alert.
-   [ ] Expire an approval.
-   [ ] Force remediation timeout.
-   [ ] Force failed recovery verification.
-   [ ] Confirm partial state and audit history are retained.

# 14. Security and hardening

-   [ ] Add authentication.
-   [ ] Add server-side RBAC.
-   [ ] Separate read and write identities.
-   [ ] Restrict Kubernetes RBAC.
-   [ ] Add NetworkPolicies.
-   [ ] Run containers as non-root.
-   [ ] Drop unnecessary capabilities.
-   [ ] Scan container images.
-   [ ] Scan dependencies.
-   [ ] Scan IaC and Kubernetes manifests.
-   [ ] Add secret scanning.
-   [ ] Redact sensitive log fields.
-   [ ] Add API rate limiting.
-   [ ] Add request size limits.
-   [ ] Add audit retention policy.
-   [ ] Add backup and restore procedure.
-   [ ] Write threat model.
-   [ ] Review AI prompt-injection defenses.
-   [ ] Verify no production write path is enabled by default.

# 15. CI/CD and release

-   [ ] Create backend CI workflow.
-   [ ] Create frontend CI workflow.
-   [ ] Add Ruff checks.
-   [ ] Add type checking.
-   [ ] Add Pytest.
-   [ ] Add frontend lint and tests.
-   [ ] Add dependency scanning.
-   [ ] Add secret scanning.
-   [ ] Add Docker build.
-   [ ] Add Trivy image scan.
-   [ ] Add Helm lint.
-   [ ] Add Kubernetes schema validation.
-   [ ] Add integration test job.
-   [ ] Publish versioned images.
-   [ ] Add release tagging.
-   [ ] Add release notes.
-   [ ] Test clean installation from a fresh clone.

# 16. Documentation and portfolio quality

-   [ ] Complete README.
-   [ ] Add HLD diagram.
-   [ ] Add LLD and sequence diagrams.
-   [ ] Add data model documentation.
-   [ ] Add API documentation.
-   [ ] Add local setup guide.
-   [ ] Add troubleshooting guide.
-   [ ] Add security architecture.
-   [ ] Add ADRs.
-   [ ] Add runbooks.
-   [ ] Add failure simulation guide.
-   [ ] Add AI evaluation methodology.
-   [ ] Add screenshots.
-   [ ] Record 3--5 minute demo.
-   [ ] Add roadmap and known limitations.
-   [ ] Verify all documentation matches implemented behavior.

# 17. Release acceptance

## v0.1 --- Infrastructure foundation

-   [ ] Repository initialized.
-   [ ] kind cluster reproducible.
-   [ ] Sample payment service deployed.
-   [ ] Prometheus collecting metrics.
-   [ ] Loki collecting logs.
-   [ ] Grafana dashboards available.
-   [ ] Alertmanager sends a test alert.

## v0.2 --- Incident management

-   [ ] FastAPI running.
-   [ ] PostgreSQL schema migrated.
-   [ ] Alert webhook working.
-   [ ] Incident deduplication working.
-   [ ] Incident lifecycle enforced.

## v0.3 --- AI investigation

-   [ ] Claude API integration working.
-   [ ] Read-only tool-use loop working.
-   [ ] MCP integrations working.
-   [ ] Structured evidence-backed report persisted.

## v0.4 --- Controlled remediation

-   [ ] Remediation plan generated.
-   [ ] Human approval enforced.
-   [ ] Restricted executor implemented.
-   [ ] Verification and audit working.

## v1.0 --- Complete local release

-   [ ] Frontend complete.
-   [ ] Failure scenarios repeatable.
-   [ ] Evaluation report published.
-   [ ] Security checks pass.
-   [ ] Clean setup documented.
-   [ ] End-to-end demo recorded.
-   [ ] Known limitations documented.

------------------------------------------------------------------------

# Current execution focus

**Phases 5–7 are complete; Phase 8 is in progress.** The bounded
provider-selectable investigation code, read-only metrics/log tools,
structured report validation, provider-specific estimates, database usage
fields, and mocked tests are implemented. A credential-backed Meta or
Anthropic investigation is the remaining Phase 8 gate; rotate the exposed
Meta key before configuring the local Secret.

1. [x] Create backend project metadata, virtual environment, and configuration.
2. [x] Implement health/readiness endpoints, request IDs, structured logging, and exception handling.
3. [x] Add unit/API tests and containerize the backend.
4. [x] Design and implement the incident domain, persistence, deduplication, and lifecycle.

The Phase 6 backend foundation, Phase 7 Alertmanager intake, and Phase 8
Meta/Anthropic integration foundation are implemented and recorded. Phase 8
still needs a credential-backed investigation run after key rotation; after
that, continue to the MCP integration roadmap.





#### Phase 8 provider selection update

- [x] Add `AI_PROVIDER=anthropic|meta` selection and separate credential/model configuration.
- [x] Route Meta selections to Meta's Anthropic-compatible Messages API and `muse-spark-1.3` by default.
- [x] Add provider-specific input/output rate settings and use selected rates for estimates.
- [x] Store the selected provider on investigation records (`0004_investigation_provider`).
- [x] Add a PowerShell helper that stores only the selected key in Kubernetes Secret `ai-credentials`.
- [x] Replace `.env.example` credential values with empty documented settings; clear malformed credential keys from local `.env`.
- [ ] With billing mode reviewed, submit a live Meta or Claude investigation and confirm a completed evidence-linked report.

Current Meta Model API standard Muse Spark pricing is $1.25 per million input tokens and $4.25 per million output tokens according to the linked vendor page; the `.env` values are estimates, not a billing cap. Meta API usage is pay-as-you-go and free credits are account-specific. No live request was sent for this configuration change.

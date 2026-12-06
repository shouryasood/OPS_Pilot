# OpsPilot --- Project TODO and Implementation Tracker

> Purpose: execution checklist for building OpsPilot from an empty
> repository to a tested local release.
>
> Status legend: `[ ]` Not started · `[x]` Completed · `[~]` In progress
> · `[!]` Blocked
>
> Mark a task complete only after its acceptance criteria have been
> verified. The local kind cluster, sample payment service, and Phase 4
> observability acceptance checks have been verified in the current
> cluster. Later phases remain planned until their checks pass.

## Project metadata

-   **Project:** OpsPilot --- AI-Powered SRE Incident Response Platform
-   **Objective:** Production-minded local implementation
-   **Initial environment:** Windows / WSL2 / Docker Desktop / kind
-   **AI provider:** Anthropic Claude API
-   **Primary language:** Python
-   **Frontend:** React + TypeScript
-   **Target first release:** v0.1 infrastructure foundation

## Progress snapshot

-   **Completed:** local kind cluster, payment-service deployment, and Phase 4 observability acceptance checks.
-   **Verified in this update:** controlled 5xx, p95 latency, and restart alerts fired; Alertmanager delivered notifications to the in-cluster receiver; Loki logs remained queryable after outage/recovery; Grafana data sources and the provisioned dashboard passed API health checks.
-   **Current phase:** Phase 4 acceptance passed; Phase 5 failure simulations are next.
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

-   [ ] Confirm repository name and public/private visibility.
-   [ ] Add project description and topics to GitHub.
-   [ ] Select and add an open-source license.
-   [ ] Add `CONTRIBUTING.md`.
-   [ ] Add `SECURITY.md`.
-   [ ] Add `CHANGELOG.md`.
-   [ ] Add issue templates.
-   [ ] Add pull request template.
-   [ ] Define branch protection for `main`.
-   [ ] Require CI checks before merge.
-   [ ] Create labels for `bug`, `feature`, `security`, `documentation`,
    `infrastructure`, `ai-evaluation` and `good-first-issue`.
-   [ ] Create GitHub milestones for v0.1 through v1.0.

**Acceptance criteria:** Repository governance files exist, contribution
expectations are documented and `main` is protected.

# 1. Local development environment

## 1.1 Workstation prerequisites

-   [ ] Install or update WSL2.
-   [ ] Install Docker Desktop.
-   [ ] Enable Docker Desktop WSL2 engine.
-   [ ] Verify Docker daemon is running.
-   [ ] Install Git.
-   [ ] Install GitHub CLI.
-   [ ] Install Python 3.12+.
-   [ ] Install Node.js LTS.
-   [ ] Install kubectl.
-   [ ] Install kind.
-   [ ] Install Helm.
-   [ ] Install VS Code.
-   [ ] Verify all executable versions.
-   [ ] Confirm adequate CPU, memory and disk capacity.

**Acceptance criteria:** Docker can run `hello-world`; all required CLI
tools return versions; Kubernetes tooling can communicate with a
cluster.

## 1.2 Repository initialization

-   [ ] Create `opspilot-ai-sre-platform` on GitHub.
-   [ ] Clone or initialize the local repository.
-   [ ] Create the root README.
-   [ ] Create `.gitignore`.
-   [ ] Create `.env.example`.
-   [ ] Create initial `docs/` directories.
-   [ ] Create `backend/`, `frontend/`, `mcp-servers/`,
    `infrastructure/`, `sample-app/`, `scenarios/` and `scripts/`.
-   [ ] Configure Git username and email.
-   [ ] Create initial commit.
-   [ ] Push initial commit to GitHub.
-   [ ] Confirm no secrets or local state were committed.

**Acceptance criteria:** A clean clone contains the initial structure
and no local credentials.

# 2. Kubernetes foundation

## 2.1 kind cluster

-   [x] Create `infrastructure/kind/cluster.yaml`.
-   [x] Configure one control-plane node.
-   [x] Configure one worker node.
-   [ ] Configure required local port mappings.
-   [x] Create the `opspilot` kind cluster.
-   [x] Verify both nodes become `Ready`.
-   [x] Verify current kubectl context is `kind-opspilot`.
-   [ ] Document cluster deletion and recreation.
-   [ ] Test cluster recreation from a clean state.

## 2.2 Namespaces and policies

-   [x] Create `opspilot` namespace.
-   [x] Create `monitoring` namespace.
-   [x] Create `data` namespace.
-   [x] Create `demo-app` namespace.
-   [x] Add common labels.
-   [ ] Define ServiceAccounts.
-   [ ] Define least-privilege RBAC.
-   [ ] Add default-deny NetworkPolicies where supported.
-   [ ] Verify service-to-service connectivity requirements.
-   [ ] Document namespace ownership and boundaries.

**Acceptance criteria:** Cluster creation is reproducible; all
namespaces exist; no application requires cluster-admin.

# 3. Sample payment application

## 3.1 Application implementation

-   [x] Create Python FastAPI sample application.
-   [x] Implement `GET /health`.
-   [x] Implement `GET /ready`.
-   [x] Implement `GET /metrics`.
-   [x] Implement `POST /payments`.
-   [x] Add request IDs (local `/health` response header verified).
-   [x] Add structured JSON logs (owner reports JSON records verified from the deployed pod and Loki).
-   [x] Add request latency instrumentation.
-   [x] Add request count and HTTP status metrics.
-   [ ] Add configurable database dependency.
-   [ ] Add deterministic test mode.
-   [ ] Add graceful shutdown.
-   [ ] Add unit tests.
-   [ ] Add API tests.

## 3.2 Containerization

-   [x] Create sample-app Dockerfile.
-   [ ] Use a pinned base image.
-   [x] Run as non-root.
-   [ ] Add health-check behavior.
-   [x] Build image locally.
-   [ ] Scan image with Trivy.
-   [x] Load image into kind.
-   [ ] Verify image is available to Kubernetes.

## 3.3 Kubernetes deployment

-   [x] Create Deployment manifest.
-   [x] Create Service manifest.
-   [x] Configure readiness probe.
-   [x] Configure liveness probe.
-   [x] Set resource requests.
-   [x] Set resource limits.
-   [ ] Configure environment variables.
-   [ ] Configure ServiceMonitor or scrape annotations.
-   [x] Deploy to `demo-app`.
-   [x] Verify pod readiness.
-   [x] Test service access.
-   [ ] Document deployment and rollback.

**Acceptance criteria:** Payment service runs in kind, responds to
health checks and exposes application metrics.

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
Alertmanager delivered notifications to `local-webhook`. Earlier
screenshots showed some built-in kind control-plane scrape targets down;
triage those local cluster signals separately from the payment service.

Commands used to add the chart repositories, install the pinned chart,
and inspect monitoring workloads:

```powershell
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install kube-prometheus-stack prometheus-community/kube-prometheus-stack --version 94.5.0 --namespace monitoring --create-namespace --values infrastructure/monitoring/prometheus/values.yaml --values infrastructure/monitoring/prometheus/alertmanager.local.yaml --wait --timeout 10m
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

### Configure and test the local Alertmanager webhook

Use an in-cluster FastAPI receiver for local tests. The local override is
ignored by Git. It routes only `service="payment-service"` alerts to
`http://payment-service.demo-app.svc.cluster.local:8000/demo/alertmanager-webhook`;
all other alerts go to the `null` receiver. The receiver validates the
Alertmanager JSON payload and returns HTTP 200.

```yaml
alertmanager:
  config:
    global:
      resolve_timeout: 5m
    route:
      receiver: "null"
      group_by: [alertname, service, severity]
      group_wait: 5s
      group_interval: 30s
      repeat_interval: 1h
      routes:
        - matchers:
            - service="payment-service"
          receiver: local-webhook
    receivers:
      - name: "null"
      - name: local-webhook
        webhook_configs:
          - url: http://payment-service.demo-app.svc.cluster.local:8000/demo/alertmanager-webhook
            send_resolved: true
```

After putting the actual URL in that untracked local file, upgrade the
existing release with both values files and check the request bin for a
firing notification:

```powershell
helm upgrade kube-prometheus-stack prometheus-community/kube-prometheus-stack --version 94.5.0 --namespace monitoring --values infrastructure/monitoring/prometheus/values.yaml --values infrastructure/monitoring/prometheus/alertmanager.local.yaml --wait --timeout 10m
kubectl port-forward -n monitoring svc/kube-prometheus-stack-alertmanager 9093:9093
```

Document `alertname`, `severity`, `service`, `team`, `summary`,
`description`, and `runbook_url` in `docs/operations/alerts.md` after
verifying the delivered payload.

Before writing the local receiver file, make sure it will not be
committed. This repo may not yet have a `.gitignore`:

```powershell
if (-not (Test-Path .gitignore)) { New-Item -ItemType File .gitignore | Out-Null }
if (-not (Select-String -Path .gitignore -Pattern '^infrastructure/monitoring/prometheus/alertmanager\.local\.yaml$' -Quiet)) { Add-Content .gitignore 'infrastructure/monitoring/prometheus/alertmanager.local.yaml' }
```

The local file is already configured with the in-cluster receiver. The
test verified Alertmanager listed firing payment alerts with
`receiver=local-webhook`, and Prometheus recorded webhook handler
requests in the sample service. `send_resolved: true` is configured; a
separate resolved notification was not awaited in this run.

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
docker build -t opspilot/payment-service:0.1.0 -f .\sample-app\Dockerfile .\sample-app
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

These are the local ports used in the current walkthrough. If a local
port is already occupied, reuse its existing forward or choose another
free local port and update the browser/request URL accordingly.

| Purpose | Local address/port | Kubernetes target |
|---|---|---|
| Direct local Uvicorn debug server | `127.0.0.1:8001` | Host process, not Kubernetes |
| Payment Service | `localhost:8002` | `demo-app/payment-service:8000` |
| Prometheus | `localhost:19091` (tested port) | `monitoring/...prometheus:9090` |
| Alertmanager | `localhost:9093` | `monitoring/...alertmanager:9093` |
| Grafana | `localhost:13000` (tested port) | `monitoring/...grafana:80` |
| Loki gateway | `localhost:13100` (query evidence) | `monitoring/loki-gateway:80` |

Commands:

```powershell
kubectl port-forward -n demo-app svc/payment-service 8002:8000
kubectl port-forward -n monitoring svc/kube-prometheus-stack-prometheus 19091:9090
kubectl port-forward -n monitoring svc/kube-prometheus-stack-alertmanager 9093:9093
kubectl port-forward -n monitoring svc/kube-prometheus-stack-grafana 13000:80
kubectl port-forward -n monitoring svc/loki-gateway 13100:80
```

Open the dashboards and status pages while the relevant port-forward is
running:

| Page | Local URL |
|---|---|
| Payment Service Grafana dashboard | [http://localhost:13000/d/payment-service-overview/payment-service-overview?orgId=1](http://localhost:13000/d/payment-service-overview/payment-service-overview?orgId=1) |
| Grafana Explore for Loki | [http://localhost:13000/explore](http://localhost:13000/explore) |
| Prometheus alerts | [http://localhost:19091/alerts](http://localhost:19091/alerts) |
| Prometheus targets | [http://localhost:19091/targets](http://localhost:19091/targets) |
| Prometheus query page | [http://localhost:19091/query](http://localhost:19091/query) |
| Alertmanager | [http://localhost:9093](http://localhost:9093) |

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
docker build -t opspilot/payment-service:0.1.0 -f sample-app/Dockerfile sample-app
kind load docker-image opspilot/payment-service:0.1.0 --name opspilot
kubectl rollout restart deployment/payment-service -n demo-app
kubectl rollout status deployment/payment-service -n demo-app --timeout=180s
```

**Windows/Docker Desktop note:** the Dockerfile in this repository is
named `sample-app/Dockerfile` with an uppercase `D`. Use that exact case
because the Docker build runs in a Linux builder. Run build, image load,
and rollout as separate commands; PowerShell's `;` continues to later
commands even if an earlier command fails. A previous lowercase-path
build failed, after which `kind load` and `rollout restart` still ran, so
that rollout may have restarted the old image. Repeat the build below,
and only load/restart after Docker reports a successful build.

```powershell
docker build -t opspilot/payment-service:0.1.0 -f .\sample-app\Dockerfile .\sample-app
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

-   [ ] Create CrashLoopBackOff scenario.
-   [ ] Create CPU saturation scenario.
-   [ ] Create memory growth scenario.
-   [ ] Create database timeout scenario.
-   [ ] Create high-latency scenario.
-   [ ] Create bad deployment scenario.
-   [ ] Create ImagePullBackOff scenario.
-   [ ] Create replica shortage scenario.
-   [ ] Add safe cleanup/reset scripts.
-   [ ] Document expected telemetry for each scenario.
-   [ ] Document expected alerts for each scenario.
-   [ ] Verify no scenario affects the host or unrelated namespaces.

**Acceptance criteria:** Each scenario can be triggered and reset
repeatedly; the expected metric, log or event evidence is visible.

# 6. Backend foundation

## 6.1 FastAPI service

-   [ ] Create backend `pyproject.toml`.
-   [ ] Create Python virtual environment.
-   [ ] Add FastAPI application entrypoint.
-   [ ] Add configuration validation.
-   [ ] Add structured logging.
-   [ ] Add request ID middleware.
-   [ ] Add exception handling.
-   [ ] Add liveness endpoint.
-   [ ] Add readiness endpoint.
-   [ ] Add OpenAPI metadata.
-   [ ] Add CORS policy for local frontend.
-   [ ] Add API tests.
-   [ ] Add Dockerfile.

## 6.2 Database and queue

-   [ ] Deploy PostgreSQL.
-   [ ] Configure persistent volume for local use.
-   [ ] Create application database and restricted user.
-   [ ] Add SQLAlchemy.
-   [ ] Add Alembic migrations.
-   [ ] Create Redis deployment.
-   [ ] Configure background worker.
-   [ ] Add database health checks.
-   [ ] Add connection pool limits.
-   [ ] Test database restart.
-   [ ] Test worker restart.

## 6.3 Incident domain

-   [ ] Create incident model.
-   [ ] Create alert model.
-   [ ] Create investigation model.
-   [ ] Create evidence model.
-   [ ] Create root-cause hypothesis model.
-   [ ] Create remediation plan model.
-   [ ] Create approval model.
-   [ ] Create execution model.
-   [ ] Create audit event model.
-   [ ] Add indexes and constraints.
-   [ ] Add incident lifecycle state machine.
-   [ ] Add transition validation.
-   [ ] Add alert deduplication.
-   [ ] Add idempotency constraints.
-   [ ] Add database migration tests.

**Acceptance criteria:** API can persist, retrieve, deduplicate and
transition incidents without AI integration.

# 7. Alertmanager integration

-   [ ] Define webhook request schema.
-   [ ] Validate Alertmanager payload.
-   [ ] Normalize labels and annotations.
-   [ ] Calculate stable deduplication key.
-   [ ] Persist incoming alert.
-   [ ] Create or update incident.
-   [ ] Enqueue investigation task.
-   [ ] Return a valid response quickly.
-   [ ] Handle duplicate webhook delivery.
-   [ ] Handle malformed payload.
-   [ ] Handle database/queue failure safely.
-   [ ] Add webhook integration tests.

**Acceptance criteria:** A real Alertmanager notification creates one
durable incident; duplicate delivery does not create duplicate
incidents.

# 8. Claude integration

## 8.1 API client

-   [ ] Obtain Anthropic API access.
-   [ ] Store API key in local secret configuration.
-   [ ] Add Anthropic Python SDK.
-   [ ] Make model ID configurable.
-   [ ] Add API timeout.
-   [ ] Add retry policy for transient errors.
-   [ ] Handle rate limits.
-   [ ] Track token usage.
-   [ ] Estimate cost per investigation.
-   [ ] Add per-incident cost ceiling.
-   [ ] Redact secrets before model transmission.
-   [ ] Add mocked Claude tests.

## 8.2 Investigation orchestration

-   [ ] Create versioned SRE system prompt.
-   [ ] Define investigation context schema.
-   [ ] Define allowed tool schemas.
-   [ ] Implement bounded tool-use loop.
-   [ ] Validate every tool request.
-   [ ] Enforce maximum turns.
-   [ ] Enforce maximum tool calls.
-   [ ] Enforce wall-clock timeout.
-   [ ] Persist tool-call audit events.
-   [ ] Preserve partial evidence.
-   [ ] Validate final report schema.
-   [ ] Reject malformed output.
-   [ ] Add prompt-injection test cases.
-   [ ] Record model and prompt versions.

## 8.3 Structured RCA

-   [ ] Define evidence schema.
-   [ ] Define observation schema.
-   [ ] Define hypothesis schema.
-   [ ] Define confidence enum.
-   [ ] Define alternative explanation schema.
-   [ ] Require evidence references for factual claims.
-   [ ] Add missing-information field.
-   [ ] Add report validation.
-   [ ] Add RCA evaluation dataset.

**Acceptance criteria:** Claude can investigate a known failure using
read-only tools and return a validated, evidence-linked report.

# 9. MCP integrations

## 9.1 Kubernetes MCP

-   [ ] Add MCP SDK.
-   [ ] Implement local MCP server.
-   [ ] Implement pod status tool.
-   [ ] Implement deployment status tool.
-   [ ] Implement Kubernetes events tool.
-   [ ] Implement container log tool.
-   [ ] Implement node health tool.
-   [ ] Validate namespaces against allowlist.
-   [ ] Limit result size and execution time.
-   [ ] Configure read-only RBAC.
-   [ ] Add tool contract tests.

## 9.2 Observability MCP

-   [ ] Implement Prometheus query tool.
-   [ ] Validate query parameters.
-   [ ] Restrict query time windows.
-   [ ] Limit returned series and data points.
-   [ ] Implement Loki search tool.
-   [ ] Restrict log time windows.
-   [ ] Limit returned lines and bytes.
-   [ ] Implement active alert tool.
-   [ ] Add integration tests.

## 9.3 Deployment MCP

-   [ ] Configure GitHub App or appropriately scoped token.
-   [ ] Implement workflow history tool.
-   [ ] Implement release metadata tool.
-   [ ] Implement commit metadata tool.
-   [ ] Restrict repository access.
-   [ ] Avoid write permissions in MVP.
-   [ ] Add API rate-limit handling.
-   [ ] Add mocked integration tests.

## 9.4 MCP client manager

-   [ ] Implement local MCP client lifecycle.
-   [ ] Configure STDIO process connections.
-   [ ] Add startup and shutdown handling.
-   [ ] Add connection timeouts.
-   [ ] Add server health checks.
-   [ ] Map MCP tools to internal authorization policies.
-   [ ] Validate outputs before returning to Claude.
-   [ ] Test server crash and reconnect behavior.

**Acceptance criteria:** Claude can request authorized diagnostic tools
through OpsPilot, and every call is validated and audited.

# 10. Runbook intelligence and deployment correlation

-   [ ] Create runbook format and metadata schema.
-   [ ] Add initial CrashLoopBackOff runbook.
-   [ ] Add high-CPU runbook.
-   [ ] Add memory pressure runbook.
-   [ ] Add database timeout runbook.
-   [ ] Add high-latency runbook.
-   [ ] Implement runbook ingestion.
-   [ ] Implement retrieval by service and symptom.
-   [ ] Add semantic search only when needed.
-   [ ] Add pgvector if selected.
-   [ ] Record runbook version and source.
-   [ ] Implement GitHub deployment correlation.
-   [ ] Correlate deployment timestamp with incident onset.
-   [ ] Show correlation as a hypothesis, not proof.
-   [ ] Add retrieval and correlation tests.

**Acceptance criteria:** Investigation includes relevant runbook
guidance and recent deployment metadata when available.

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

**Do not attempt all phases simultaneously.**

The local cluster, sample payment service, and Phase 4 observability
acceptance criteria are complete. Continue with **Phase 5: Failure
simulation**:

1.  [ ] Create a repeatable CrashLoopBackOff scenario and safe cleanup.
2.  [ ] Create a CPU saturation scenario and observe telemetry.
3.  [ ] Create a memory growth scenario and observe telemetry.
4.  [ ] Add database timeout and bad deployment scenarios.
5.  [ ] Record expected metrics, logs, events, and alerts for each scenario.
6.  [ ] Verify cleanup leaves unrelated namespaces and host workloads untouched.

Continue numerically through Phases 6–17 after these scenarios are
repeatable and documented. Keep later phase checkboxes open until their
implementation and verification are complete.

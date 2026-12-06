# Phase 5 failure-simulation runbook

Phase 5 provides eight bounded failure scenarios for the local OpsPilot kind-opspilot cluster. Kubernetes workloads live in the dedicated failure-scenarios namespace. Application-level 5xx, database-timeout, and high-latency behavior is generated through the payment service's loopback-only port-forward.

## Safety design

- Apply and reset scripts refuse to run against a context other than kind-opspilot.
- A ResourceQuota caps the lab at 10 pods, 500m requested CPU, 384Mi requested memory, 1 CPU limit, and 512Mi memory limit.
- Test containers are non-root, run with privilege escalation disabled, drop Linux capabilities, and have per-container resource limits.
- The replica-shortage workload is pinned to the kind worker and uses required anti-affinity, so it leaves one pod Pending without consuming a control-plane slot.
- The intentionally missing image points to a loopback registry from inside the kind node; it does not reach Docker Hub or an external registry.
- Reset removes only the named workload or the failure-scenarios namespace. It leaves demo-app, monitoring, the PrometheusRule, and the kind cluster intact.
- Traffic is rate-limited by default and targets only 127.0.0.1:8002. Keep the local port-forward bound to 127.0.0.1.

## Topology

~~~mermaid
flowchart LR
    Operator[Local PowerShell or Bash] -->|apply / reset| Lab[failure-scenarios]
    Traffic[Bounded local HTTP traffic] -->|127.0.0.1:8002| App[demo-app payment-service]
    Lab -->|Kubernetes state and cAdvisor| Prometheus
    App -->|request metrics| Prometheus
    App -->|JSON logs| Loki
    Prometheus --> Rules[Phase 5 PrometheusRule]
    Rules --> Grafana[Prometheus Alerts / Grafana]
    Loki --> Grafana
    Lab --- Quota[failure-scenario-limits ResourceQuota]
    classDef operator fill:#E3F2FD,stroke:#1976D2,color:#0D47A1
    classDef workload fill:#F3E5F5,stroke:#7B1FA2,color:#4A148C
    classDef application fill:#E8EAF6,stroke:#3949AB,color:#1A237E
    classDef telemetry fill:#FFF3E0,stroke:#F57C00,color:#E65100
    classDef safety fill:#E8F5E9,stroke:#388E3C,color:#1B5E20
    class Operator,Traffic operator
    class Lab workload
    class App application
    class Prometheus,Loki,Rules,Grafana telemetry
    class Quota safety
~~~

## Prerequisites and start

From the repository root, verify the expected kind cluster and Ready nodes:

~~~powershell
kubectl config current-context
kubectl get nodes -o wide
kubectl get pods -n demo-app
~~~

The context must be kind-opspilot, and payment-service must be Ready. If needed, start the payment forward in a separate terminal:

~~~powershell
kubectl port-forward -n demo-app svc/payment-service 8002:8000 --address 127.0.0.1
~~~

Apply every bounded workload and its PrometheusRule:

~~~powershell
.\scripts\phase5\apply.ps1 -All
kubectl get pods -n failure-scenarios -o wide
kubectl get resourcequota failure-scenario-limits -n failure-scenarios
kubectl get events -n failure-scenarios --sort-by=.lastTimestamp
~~~

The apply helper also supports one workload at a time, for example `.\scripts\phase5\apply.ps1 -Scenario crashloop`. Supported names are crashloop, cpu-saturation, memory-growth, database-timeout, bad-deployment, image-pull-backoff, and replica-shortage. High latency is an application route, so use `-Scenario high-latency` and then the traffic helper; it creates no pod.

## Trigger application behavior

PowerShell traffic defaults to 90 requests and 250ms between requests:

~~~powershell
.\scripts\phase5\traffic.ps1 -Scenario 5xx -Requests 120 -DelayMilliseconds 250
.\scripts\phase5\traffic.ps1 -Scenario database-timeout -Requests 90 -DelayMilliseconds 150
.\scripts\phase5\traffic.ps1 -Scenario high-latency -Requests 90 -DelayMilliseconds 0
~~~

These call /demo/fail, /demo/database-timeout, and /demo/slow. The routes are enabled only when OPSPILOT_DEMO_FAILURES=true is set in the local sample Deployment. The database blackhole listens inside failure-scenarios and withholds its reply; the application uses a 500ms timeout, returns HTTP 504, and logs JSON metadata only. Do not send payment bodies, credentials, or customer data to any simulation route.

## Expected signals

| Scenario | Manifest / route | Metrics, logs, and events | Expected alert |
|---|---|---|---|
| CrashLoopBackOff | kubernetes/crashloop.yaml | Restart counter increases; BackOff event; previous log says controlled scenario crash loop. | KubeWorkloadCrashLooping |
| CPU saturation | kubernetes/cpu-saturation.yaml | container_cpu_usage_seconds_total above 50m; per-container limit is 100m. | KubeWorkloadCPUHigh |
| Memory growth | kubernetes/memory-growth.yaml | Working set grows above 30MiB; per-container memory limit is 64MiB. | KubeWorkloadMemoryHigh |
| Database timeout | kubernetes/database-timeout.yaml plus /demo/database-timeout | 5xx request counter for the handler, HTTP 504 response, JSON dependency_timeout event in Loki. | PaymentServiceDatabaseTimeout; sustained 5xx may also fire PaymentServiceHigh5xxRate. |
| High latency | /demo/slow | Request duration histogram p95 exceeds 500ms while responses remain 200. | PaymentServiceHighP95Latency |
| Bad deployment | kubernetes/bad-deployment.yaml | One desired replica, zero available; readiness probe returns 404; Kubernetes warning event. | KubeDeploymentUnavailable |
| ImagePullBackOff | kubernetes/image-pull-backoff.yaml | Pod waiting reason ImagePullBackOff; failed pull event from the node-local loopback registry. | KubeContainerImagePullBackOff |
| Replica shortage | kubernetes/replica-shortage.yaml | Desired replicas 2, available replicas 1; second pod Pending with FailedScheduling anti-affinity event. | KubeDeploymentReplicasUnavailable |

The custom warning rules carry team=opspilot, environment=local, and a scenario label. The database rule also has service=payment-service. Rule expressions and annotations are version-controlled in infrastructure/monitoring/prometheus/failure-scenario-rules.yaml.

Open the local observability pages while their port-forwards are running:

- [Prometheus Alerts](http://127.0.0.1:19091/alerts)
- [Prometheus Targets](http://127.0.0.1:19091/targets)
- [Payment-service Grafana dashboard](http://127.0.0.1:13000/d/payment-service-overview/payment-service-overview?orgId=1)

## Inspect database-timeout logs in Loki

If the local Loki gateway port-forward on 13100 is running, query recent structured timeout events:

~~~powershell
$query = [uri]::EscapeDataString('{namespace="demo-app",container="payment-service"} | json | event="dependency_timeout"')
Invoke-RestMethod -Uri "http://127.0.0.1:13100/loki/api/v1/query_range?query=$query&limit=5"
~~~

Expected records contain event=dependency_timeout, dependency=database-blackhole, and timeout_ms=500. A screenshot of the actual Loki query response is in evidence/phase5-loki-database-timeout.png.

## Expected metric selectors

Use these in Prometheus Query or Grafana Explore:

~~~promql
increase(kube_pod_container_status_restarts_total{namespace="failure-scenarios",container="crashloop"}[5m])
rate(container_cpu_usage_seconds_total{namespace="failure-scenarios",pod=~"cpu-saturation-.*",container!="",image!=""}[2m])
container_memory_working_set_bytes{namespace="failure-scenarios",pod=~"memory-growth-.*"}
increase(http_requests_total{namespace="demo-app",service="payment-service",handler="/demo/database-timeout",status="5xx"}[5m])
histogram_quantile(0.95,sum by (le)(rate(http_request_duration_highr_seconds_bucket{namespace="demo-app",service="payment-service"}[5m])))
kube_pod_container_status_waiting_reason{namespace="failure-scenarios",reason="ImagePullBackOff"}
kube_deployment_spec_replicas{namespace="failure-scenarios",deployment="replica-shortage"} > kube_deployment_status_replicas_available{namespace="failure-scenarios",deployment="replica-shortage"}
~~~

## Reset and verify recovery

Reset only one workload with `.\scripts\phase5\reset.ps1 -Scenario <name>`. Remove every lab workload and the lab namespace with:

~~~powershell
.\scripts\phase5\reset.ps1 -All
kubectl get namespace failure-scenarios
kubectl get pods -n demo-app -o wide
kubectl get pods -n monitoring -o wide
kubectl rollout status deployment/payment-service -n demo-app --timeout=120s
Invoke-WebRequest http://127.0.0.1:8002/health | Select-Object -ExpandProperty StatusCode
~~~

After reset, failure-scenarios should return NotFound, payment health should return 200, and monitoring pods should remain Ready. Alert rules stay installed so they can evaluate again when a scenario is reapplied.

Bash / Git Bash equivalents:

~~~bash
bash scripts/phase5/apply.sh --all
bash scripts/phase5/traffic.sh 5xx 120 0.25
bash scripts/phase5/traffic.sh database-timeout 90 0.15
bash scripts/phase5/traffic.sh high-latency 90 0
bash scripts/phase5/reset.sh --all
~~~

The reset helper requires kind-opspilot and deletes only failure-scenarios; it is safe to repeat. A single-scenario reset removes only that manifest and retains the namespace/quota. The high-latency reset is a no-op because it creates no workload.

## Verified results

During the Phase 5 run, all seven custom alerts fired, the payment 5xx and p95 alerts fired under controlled traffic, Loki returned actual timeout-event JSON, and the local payment service health check passed. At the observed aggregate snapshot, 8 lab pods used 610m of the 1 CPU limit and 464Mi of the 512Mi memory limit; all lab pods were assigned to the worker, with the anti-affinity replica Pending. No scenario pod ran on the control-plane. The final reset and clean re-apply/reset cycle are recorded in TODO.md and the evidence screenshots.

![Firing Phase 5 Prometheus alert evidence](evidence/phase5-alerts-firing.png)

![Structured database-timeout records returned by Loki](evidence/phase5-loki-database-timeout.png)



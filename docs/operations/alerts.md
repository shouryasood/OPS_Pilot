# Payment service alert labels and annotations

The `payment-service-alerts` PrometheusRule is in the `demo-app` namespace. Every rule has these static labels:

| Label | Value | Purpose |
|---|---|---|
| `severity` | `warning` | Alert urgency |
| `service` | `payment-service` | Alertmanager routing and service ownership |
| `team` | `opspilot` | Team ownership |

Prometheus adds the `alertname` label when it evaluates each rule. The restart alert also retains its source `namespace`, `pod`, and `container` labels.

| Alert | Condition | `for` | `summary` | `description` | `runbook_url` |
|---|---|---:|---|---|---|
| `PaymentServiceHigh5xxRate` | 5xx request rate exceeds 5% of total request rate over five minutes | 1 minute | Payment service is returning HTTP 5xx responses | More than 5% of payment-service requests returned 5xx responses over the last five minutes. | `https://example.invalid/runbooks/payment-service-5xx` |
| `PaymentServiceHighP95Latency` | p95 latency exceeds 0.5 seconds over five minutes | 2 minutes | Payment service p95 latency is high | Payment-service p95 request latency exceeded 500 milliseconds for two minutes. | `https://example.invalid/runbooks/payment-service-latency` |
| `PaymentServiceContainerRestarted` | Restart counter increases within ten minutes | 0 minutes | Payment service container restarted | A payment-service container restart was observed in the last ten minutes. | `https://example.invalid/runbooks/payment-service-restarts` |

The `example.invalid` runbook URLs are deliberate local-project placeholders; they do not resolve. Replace them with published runbooks before using these rules outside the local demo.

The metrics middleware labels HTTP status classes as `2xx`, `4xx`, and `5xx`. PromQL selectors must use those labels rather than numeric status-code regular expressions.

## Local verification

For local testing, `OPSPILOT_DEMO_FAILURES=true` enables `/demo/fail` and `/demo/slow`. The application defaults the flag to false; only the local kind Deployment enables it. Request logs include metadata only and omit payment bodies and credentials.

The ignored local file `infrastructure/monitoring/prometheus/alertmanager.local.yaml` routes alerts labelled `service="payment-service"` to the in-cluster sample receiver at `/demo/alertmanager-webhook`. Alert firing and delivery were verified in the current kind cluster. This receiver is for local testing and is not a production alert destination.

## Phase 5 failure-scenario alerts

The version-controlled PrometheusRule is infrastructure/monitoring/prometheus/failure-scenario-rules.yaml. Every scenario alert is warning severity, owned by team=opspilot, tagged environment=local and scenario=<scenario>. The database-timeout rule also carries service=payment-service. Rules use a 30-second for period.

| Alert | Trigger | Evidence to inspect |
|---|---|---|
| KubeWorkloadCrashLooping | Restart counter increases for the isolated crashloop container. | Pod BackOff events and previous container logs in failure-scenarios. |
| KubeWorkloadCPUHigh | CPU usage exceeds 50m for the bounded CPU workload. | container_cpu_usage_seconds_total and cAdvisor CPU throttling. |
| KubeWorkloadMemoryHigh | Working set exceeds 30MiB; the test container is capped at 64MiB. | container_memory_working_set_bytes. |
| PaymentServiceDatabaseTimeout | A payment-service database-timeout request returns 5xx. | HTTP 504 metric and Loki JSON dependency_timeout event. |
| KubeDeploymentUnavailable | Desired deployment replicas exceed available replicas. | Readiness probe HTTP 404 event in failure-scenarios. |
| KubeContainerImagePullBackOff | The test pod enters ImagePullBackOff for its node-local missing image. | Pod waiting reason and failed pull event. |
| KubeDeploymentReplicasUnavailable | Two replicas are desired but only one is available under strict anti-affinity. | FailedScheduling event, desired/available replica metrics. |

The scenario instructions and PromQL selectors are in [scenarios/README.md](../../scenarios/README.md). Use [Prometheus Alerts](http://127.0.0.1:19091/alerts) while its local port-forward is active. A firing-alert screenshot and Loki timeout-log screenshot are embedded in TODO.md Section 5.

Controlled /demo/fail traffic can additionally trigger PaymentServiceHigh5xxRate after more than 5% 5xx responses over the five-minute rate window for one minute. Controlled /demo/slow traffic can trigger PaymentServiceHighP95Latency after p95 exceeds 500ms for two minutes. Allow at least one scrape interval plus the alert for duration.

Some built-in etcd and target scrape alerts were already active for the local kind control-plane. Those are environment signals and are separate from the Phase 5 scenario labels. The Phase 5 alerts are namespaced in their expressions so deleting failure-scenarios clears the lab-specific conditions without changing other namespaces.




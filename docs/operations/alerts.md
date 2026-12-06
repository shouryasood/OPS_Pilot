# Payment service alert labels and annotations

The `payment-service-alerts` PrometheusRule is in the `demo-app` namespace. Every rule has these static labels:

<table>
<thead><tr><th style="background-color:#F57C00;color:#FFFFFF;">Label</th><th style="background-color:#F57C00;color:#FFFFFF;">Value</th><th style="background-color:#F57C00;color:#FFFFFF;">Purpose</th></tr></thead>
<tbody>
<tr style="background-color:#FFF3E0;"><td><code>severity</code></td><td><code>warning</code></td><td>Alert urgency</td></tr>
<tr style="background-color:#FFF3E0;"><td><code>service</code></td><td><code>payment-service</code></td><td>Alertmanager routing and service ownership</td></tr>
<tr style="background-color:#FFF3E0;"><td><code>team</code></td><td><code>opspilot</code></td><td>Team ownership</td></tr>
</tbody>
</table>

Prometheus adds the `alertname` label when it evaluates each rule. The restart alert also retains its source `namespace`, `pod`, and `container` labels.

<table>
<thead><tr><th style="background-color:#F57C00;color:#FFFFFF;">Alert</th><th style="background-color:#F57C00;color:#FFFFFF;">Condition</th><th style="background-color:#F57C00;color:#FFFFFF;">For</th><th style="background-color:#F57C00;color:#FFFFFF;">Summary</th><th style="background-color:#F57C00;color:#FFFFFF;">Description</th><th style="background-color:#F57C00;color:#FFFFFF;">Runbook URL</th></tr></thead>
<tbody>
<tr style="background-color:#FFF3E0;"><td><code>PaymentServiceHigh5xxRate</code></td><td>5xx request rate exceeds 5% of total request rate over five minutes</td><td>1 minute</td><td>Payment service is returning HTTP 5xx responses</td><td>More than 5% of payment-service requests returned 5xx responses over the last five minutes.</td><td><code>https://example.invalid/runbooks/payment-service-5xx</code></td></tr>
<tr style="background-color:#FFF3E0;"><td><code>PaymentServiceHighP95Latency</code></td><td>p95 latency exceeds 0.5 seconds over five minutes</td><td>2 minutes</td><td>Payment service p95 latency is high</td><td>Payment-service p95 request latency exceeded 500 milliseconds for two minutes.</td><td><code>https://example.invalid/runbooks/payment-service-latency</code></td></tr>
<tr style="background-color:#FFF3E0;"><td><code>PaymentServiceContainerRestarted</code></td><td>Restart counter increases within ten minutes</td><td>0 minutes</td><td>Payment service container restarted</td><td>A payment-service container restart was observed in the last ten minutes.</td><td><code>https://example.invalid/runbooks/payment-service-restarts</code></td></tr>
</tbody>
</table>

The `example.invalid` runbook URLs are deliberate local-project placeholders; they do not resolve. Replace them with published runbooks before using these rules outside the local demo.

The metrics middleware labels HTTP status classes as `2xx`, `4xx`, and `5xx`. PromQL selectors must use those labels rather than numeric status-code regular expressions.

## Local verification

For local testing, `OPSPILOT_DEMO_FAILURES=true` enables `/demo/fail` and `/demo/slow`. The application defaults the flag to false; only the local kind Deployment enables it. Request logs include metadata only and omit payment bodies and credentials.

The current tracked configuration, `infrastructure/monitoring/prometheus/alertmanager-opspilot.yaml`, routes alerts labelled `service="payment-service"` to the OpsPilot API at `http://opspilot-backend.opspilot.svc.cluster.local:8080/api/v1/alerts/webhook`. The ignored `alertmanager.local.yaml` file is a legacy Phase 4 sample receiver and should not be included when applying the current release values.

Start a local Alertmanager view by running this command in a terminal and
leaving the forward active:

```powershell
kubectl port-forward -n monitoring svc/kube-prometheus-stack-alertmanager 9093:9093 --address 127.0.0.1
```

Then open [http://127.0.0.1:9093](http://127.0.0.1:9093) or verify the service
with `Invoke-RestMethod http://127.0.0.1:9093/-/ready`. The step-by-step
service and port table is in [TODO.md](../../TODO.md#local-port-forward-map).
The live webhook acceptance run and payload contract are documented in
[TODO.md](../../TODO.md#7-alertmanager-integration).

<table>
<thead><tr><th style="background-color:#1976D2;color:#FFFFFF;">Tool</th><th style="background-color:#1976D2;color:#FFFFFF;">Step 1 · Start port-forward</th><th style="background-color:#1976D2;color:#FFFFFF;">Step 2 · Open or verify</th></tr></thead>
<tbody>
<tr style="background-color:#FFF3E0;"><td>Alertmanager</td><td><code>kubectl port-forward -n monitoring svc/kube-prometheus-stack-alertmanager 9093:9093 --address 127.0.0.1</code></td><td><a href="http://127.0.0.1:9093">Open Alertmanager</a> · <code>Invoke-RestMethod http://127.0.0.1:9093/-/ready</code></td></tr>
<tr style="background-color:#FFF3E0;"><td>Prometheus</td><td><code>kubectl port-forward -n monitoring svc/kube-prometheus-stack-prometheus 19091:9090 --address 127.0.0.1</code></td><td><a href="http://127.0.0.1:19091/alerts">Open Prometheus alerts</a></td></tr>
<tr style="background-color:#E8EAF6;"><td>OpsPilot API</td><td><code>kubectl port-forward -n opspilot svc/opspilot-backend 18080:8080 --address 127.0.0.1</code></td><td><a href="http://127.0.0.1:18080/docs">Open Swagger</a> · <a href="http://127.0.0.1:18080/health/ready">Check readiness</a></td></tr>
</tbody>
</table>

The backend accepts Alertmanager v4 payloads, allows operational labels
and summary/description/runbook annotations, drops unrelated labels such as
pod names, redacts common secret patterns, and deduplicates alert fingerprints
into a stable incident. See Phase 7 for the webhook request/response examples,
database/queue retry behavior, and test results.

## Phase 5 failure-scenario alerts

The version-controlled PrometheusRule is infrastructure/monitoring/prometheus/failure-scenario-rules.yaml. Every scenario alert is warning severity, owned by team=opspilot, tagged environment=local and scenario=<scenario>. The database-timeout rule also carries service=payment-service. Rules use a 30-second for period.

<table>
<thead><tr><th style="background-color:#F57C00;color:#FFFFFF;">Alert</th><th style="background-color:#F57C00;color:#FFFFFF;">Trigger</th><th style="background-color:#F57C00;color:#FFFFFF;">Evidence to inspect</th></tr></thead>
<tbody>
<tr style="background-color:#FFF3E0;"><td><code>KubeWorkloadCrashLooping</code></td><td>Restart counter increases for the isolated crashloop container.</td><td>Pod BackOff events and previous container logs in failure-scenarios.</td></tr>
<tr style="background-color:#FFF3E0;"><td><code>KubeWorkloadCPUHigh</code></td><td>CPU usage exceeds 50m for the bounded CPU workload.</td><td><code>container_cpu_usage_seconds_total</code> and cAdvisor CPU throttling.</td></tr>
<tr style="background-color:#FFF3E0;"><td><code>KubeWorkloadMemoryHigh</code></td><td>Working set exceeds 30MiB; the test container is capped at 64MiB.</td><td><code>container_memory_working_set_bytes</code>.</td></tr>
<tr style="background-color:#FFF3E0;"><td><code>PaymentServiceDatabaseTimeout</code></td><td>A payment-service database-timeout request returns 5xx.</td><td>HTTP 504 metric and Loki JSON dependency_timeout event.</td></tr>
<tr style="background-color:#FFF3E0;"><td><code>KubeDeploymentUnavailable</code></td><td>Desired deployment replicas exceed available replicas.</td><td>Readiness probe HTTP 404 event in failure-scenarios.</td></tr>
<tr style="background-color:#FFF3E0;"><td><code>KubeContainerImagePullBackOff</code></td><td>The test pod enters ImagePullBackOff for its node-local missing image.</td><td>Pod waiting reason and failed pull event.</td></tr>
<tr style="background-color:#FFF3E0;"><td><code>KubeDeploymentReplicasUnavailable</code></td><td>Two replicas are desired but only one is available under strict anti-affinity.</td><td>FailedScheduling event, desired/available replica metrics.</td></tr>
</tbody>
</table>

The scenario instructions and PromQL selectors are in [scenarios/README.md](../../scenarios/README.md). Use [Prometheus Alerts](http://127.0.0.1:19091/alerts) while its local port-forward is active. A firing-alert screenshot and Loki timeout-log screenshot are embedded in TODO.md Section 5.

Controlled /demo/fail traffic can additionally trigger PaymentServiceHigh5xxRate after more than 5% 5xx responses over the five-minute rate window for one minute. Controlled /demo/slow traffic can trigger PaymentServiceHighP95Latency after p95 exceeds 500ms for two minutes. Allow at least one scrape interval plus the alert for duration.

Some built-in etcd and target scrape alerts were already active for the local kind control-plane. Those are environment signals and are separate from the Phase 5 scenario labels. The Phase 5 alerts are namespaced in their expressions so deleting failure-scenarios clears the lab-specific conditions without changing other namespaces.




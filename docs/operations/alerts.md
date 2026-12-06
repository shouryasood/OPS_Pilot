# Payment service alert labels and annotations

The `payment-service-alerts` PrometheusRule is in `demo-app`. Each rule uses `severity: warning`, `service: payment-service`, and `team: opspilot` labels for routing and ownership.

| Alert | Condition | `for` | Summary |
|---|---|---:|---|
| `PaymentServiceHigh5xxRate` | More than 5% of requests are labeled `status="5xx"` over 5 minutes | 1 minute | Payment service is returning HTTP 5xx responses |
| `PaymentServiceHighP95Latency` | p95 request latency exceeds 0.5 seconds over 5 minutes | 2 minutes | Payment service p95 latency is high |
| `PaymentServiceContainerRestarted` | Restart counter increases within 10 minutes | 0 minutes | Payment service container restarted |

Every rule includes a `description` explaining the observed condition and a `runbook_url` pointing to the relevant payment-service runbook. The metrics middleware labels status classes as `2xx`, `4xx`, and `5xx`; use those class labels in PromQL (not numeric HTTP status regexes).

For local testing, `OPSPILOT_DEMO_FAILURES=true` exposes `/demo/fail` and `/demo/slow`. The flag defaults to false. The Alertmanager receiver is stored in the ignored local file `infrastructure/monitoring/prometheus/alertmanager.local.yaml` and routes only `service="payment-service"` alerts to the in-cluster webhook endpoint. It is a local test receiver and should not be copied to a production configuration.

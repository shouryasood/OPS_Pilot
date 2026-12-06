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

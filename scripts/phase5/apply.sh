#!/usr/bin/env bash
set -euo pipefail
[[ $# -eq 1 ]] || { echo "Usage: $0 <scenario|--all>" >&2; exit 2; }
scenario="$1"
context="$(kubectl config current-context)"
[[ "$context" == "kind-opspilot" ]] || { echo "Expected kind-opspilot, got $context" >&2; exit 1; }
kubectl apply -f infrastructure/monitoring/prometheus/failure-scenario-rules.yaml
if [[ "$scenario" == "--all" ]]; then
  kubectl apply -f scenarios/kubernetes/namespace.yaml
  for name in crashloop cpu-saturation memory-growth database-timeout bad-deployment image-pull-backoff replica-shortage; do
    kubectl apply -f "scenarios/kubernetes/$name.yaml"
  done
  echo "Applied all bounded lab workloads. App fault traffic is separate."
elif [[ "$scenario" == "high-latency" ]]; then
  kubectl rollout status deployment/payment-service -n demo-app --timeout=120s
  echo "No lab pod needed; use traffic.sh high-latency."
else
  case "$scenario" in
    crashloop|cpu-saturation|memory-growth|database-timeout|bad-deployment|image-pull-backoff|replica-shortage) ;;
    *) echo "Unknown scenario: $scenario" >&2; exit 2 ;;
  esac
  kubectl apply -f scenarios/kubernetes/namespace.yaml
  kubectl apply -f "scenarios/kubernetes/$scenario.yaml"
fi
if [[ "$scenario" != "high-latency" ]]; then kubectl get pods -n failure-scenarios -o wide; fi


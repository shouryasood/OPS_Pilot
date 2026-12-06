#!/usr/bin/env bash
set -euo pipefail
[[ $# -eq 1 ]] || { echo "Usage: $0 <scenario|--all>" >&2; exit 2; }
scenario="$1"
context="$(kubectl config current-context)"
[[ "$context" == "kind-opspilot" ]] || { echo "Expected kind-opspilot, got $context" >&2; exit 1; }
if [[ "$scenario" == "--all" ]]; then
  kubectl delete namespace failure-scenarios --ignore-not-found=true --wait=true --timeout=120s
  echo "Removed only failure-scenarios; demo-app and monitoring were not changed."
elif [[ "$scenario" == "high-latency" ]]; then
  echo "High-latency requests create no persistent resource; stop traffic.sh."
else
  case "$scenario" in
    crashloop) manifest="scenarios/kubernetes/crashloop.yaml" ;;
    cpu-saturation) manifest="scenarios/kubernetes/cpu-saturation.yaml" ;;
    memory-growth) manifest="scenarios/kubernetes/memory-growth.yaml" ;;
    database-timeout) manifest="scenarios/kubernetes/database-timeout.yaml" ;;
    bad-deployment) manifest="scenarios/kubernetes/bad-deployment.yaml" ;;
    image-pull-backoff) manifest="scenarios/kubernetes/image-pull-backoff.yaml" ;;
    replica-shortage) manifest="scenarios/kubernetes/replica-shortage.yaml" ;;
    *) echo "Unknown scenario: $scenario" >&2; exit 2 ;;
  esac
  kubectl delete -f "$manifest" --ignore-not-found=true --wait=true --timeout=120s
  echo "Removed $scenario only from failure-scenarios."
fi


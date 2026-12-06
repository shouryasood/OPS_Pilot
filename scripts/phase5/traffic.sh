#!/usr/bin/env bash
set -euo pipefail
[[ $# -ge 1 && $# -le 4 ]] || { echo "Usage: $0 <5xx|database-timeout|high-latency> [requests] [delay-seconds] [base-url]" >&2; exit 2; }
scenario="$1"
requests="${2:-90}"
delay="${3:-0.25}"
base_url="${4:-http://127.0.0.1:8002}"
case "$scenario" in
  5xx) path="/demo/fail" ;;
  database-timeout) path="/demo/database-timeout" ;;
  high-latency) path="/demo/slow" ;;
  *) echo "Unknown traffic scenario: $scenario" >&2; exit 2 ;;
esac
successes=0
failures=0
start="$(date +%s)"
for ((i=1; i<=requests; i++)); do
  code="$(curl --silent --show-error --max-time 5 --output /dev/null --write-out '%{http_code}' "$base_url$path" 2>/dev/null || printf '000')"
  if [[ "$code" =~ ^2[0-9][0-9]$ ]]; then successes=$((successes + 1)); else failures=$((failures + 1)); fi
  sleep "$delay"
done
elapsed=$(( $(date +%s) - start ))
printf 'scenario=%s requests=%s successful=%s errors=%s elapsed_seconds=%s\n' "$scenario" "$requests" "$successes" "$failures" "$elapsed"

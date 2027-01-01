#!/usr/bin/env bash
# Convert every Sigma rule and compare it with the committed KQL. Needs requirements-kql.txt.
set -euo pipefail
cd "$(dirname "$0")/../.."
find detections/sigma -name '*.yml' | sort | while read -r rule; do
  kql="${rule/sigma/kql}"; kql="${kql%.yml}.kql"
  diff <(sigma convert -t kusto -p azure_monitor "$rule" 2>/dev/null) <(grep -v '^//' "$kql")
  echo "OK $rule"
done

#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
echo "[1/2] Running devices unit tests"
(cd "$ROOT/app" && python3 -m unittest discover -s tests -v)
echo "[2/2] Checking required GitOps files"
for path in \
  "$ROOT/infra/deployment.yaml" \
  "$ROOT/infra/service.yaml" \
  "$ROOT/argocd/application.yaml" \
  "$ROOT/demo-infra/deployment.yaml" \
  "$ROOT/demo-infra/service.yaml" \
  "$ROOT/demo-application.yaml" \
  "$ROOT/.github/workflows/ci.yml"; do
  test -s "$path" || { echo "Missing or empty: $path" >&2; exit 1; }
done
echo "CHECKS: OK"

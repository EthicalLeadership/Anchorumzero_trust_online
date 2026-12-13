#!/usr/bin/env bash
set -euxo pipefail

# BlackStar run: enable BlackStar orchestration (best-effort no-op if blackstarctl missing).
python3 audit_run.py \
  --env blackstar \
  --duration 8 \
  --sample-interval 1.0 \
  --workloads ai_train,disk_writer \
  --outdir runs \
  --run-id e2e_run_001 \
  --workloads-yaml workloads.yaml

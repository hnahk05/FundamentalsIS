#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export MPLBACKEND=Agg MPLCONFIGDIR=/tmp/trenchermpl XDG_CACHE_HOME=/tmp/cache
jobs_count=${JOBS:-4}
python experiments/x_metadata.py
python experiments/x_verify.py
python experiments/x_signs.py
for m in A0 A1 A4 B5; do
  for c in kaskasi southfork; do
    for s in 10 11 12; do echo "$c $s $m"; done
  done
done | xargs -P "$jobs_count" -n3 python experiments/x_paper.py
for c in kaskasi southfork; do
  for s in 10 11 12; do echo "$c $s"; done
done | xargs -P "$jobs_count" -n2 python experiments/x_stress.py
for m in A4 A1; do
  for h in 60 120; do
    for s in 10 11 12; do echo "$s $h $m"; done
  done
done | xargs -P "$jobs_count" -n3 python experiments/x_transfer.py
python experiments/x_tables.py
python experiments/x_visuals.py

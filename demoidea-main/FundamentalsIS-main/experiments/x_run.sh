#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR=/tmp/trenchermpl XDG_CACHE_HOME=/tmp/cache
mkdir -p results/ext/x_control
jobs_count=${JOBS:-4}
python experiments/x_checks.py
for h in 60 120; do for m in 0 1 4 5; do echo "$h $m"; done; done |
  xargs -n2 -P "$jobs_count" python experiments/x_replay.py
for i in {0..9}; do
  for c in kaskasi southfork; do
    echo "$c $i standard"
    echo "$c $i --raw"
  done
done | xargs -n3 -P "$jobs_count" python experiments/x_control.py
for i in {0..2}; do echo "kaskasi $i"; echo "southfork $i"; done |
  xargs -n2 -P "$jobs_count" python experiments/x_soil.py
for h in 60 120 180; do for s in 0 1 2; do echo "$s $h"; done; done |
  xargs -n2 -P "$jobs_count" python experiments/x_full.py
printf 'kaskasi\nsouthfork\n' | xargs -n1 -P "$jobs_count" python experiments/x_alarm.py
python experiments/x_summary.py

#!/bin/bash
# one resumable hook worker: restarts itself when the renderer dies; ends when its share of the 1280 frames exists.
i=$1; N=$2; cd "$(dirname "$(readlink -f "$0")")"
n=0
until nice python3 run_hook_v5.py --all --tier final --size 720x1280 --threads 1 --worker $i/$N; do
  n=$((n+1)); [ $n -ge 30 ] && { echo "worker $i/$N gave up after $n failures $(date)"; exit 1; }
  echo "worker $i/$N died, restart $n $(date)"; sleep 20
done
echo "worker $i/$N finished $(date)"

#!/bin/bash
# rollout_hook.sh [N=2]: start N detached, resumable hook workers (look ON, final 720x1280 -> v10/film/out_look2/).
# Safe to run again after a restart: existing frames are skipped.  To change N: rollout_hook.sh stop, then rollout_hook.sh 4.
L="$(dirname "$(readlink -f "$0")")"; mkdir -p "$L/rollout_logs"
if [ "$1" = stop ]; then pkill -f rollout_hook_worker.sh; pkill -f run_hook_v5.py; echo stopped; exit 0; fi
N=${1:-2}
if pgrep -f "rollout_hook_worker.sh|run_hook_v5.py" > /dev/null; then echo "hook workers are already running: '$0 stop' first"; exit 1; fi
for i in $(seq 0 $((N-1))); do
  setsid nohup bash "$L/rollout_hook_worker.sh" $i $N >> "$L/rollout_logs/hook_w${i}of${N}.log" 2>&1 < /dev/null &
done
echo "started $N workers; logs in $L/rollout_logs/"

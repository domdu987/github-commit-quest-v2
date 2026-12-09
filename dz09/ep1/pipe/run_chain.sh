#!/bin/bash
# EP.1 finals, one scene after another (4 render processes at a time; each scene resumes its missing frames).
# A scene whose frames are all there gets out_look3/DONE_<scene>; a watcher waits on that file to conform and send it.
cd "$(dirname "$0")"
for s in ${CHAIN_SCENES:-sc02 sc03 sc04 sc05 sc06}; do
  if [ ! -f out_look3/DONE_$s ]; then
    echo "chain: $s start $(date -u +%H:%M)"
    python3 run_final.py ep --scene $s --tier final --size 720x1280 --spawn 4
    echo "chain: $s rc $? $(date -u +%H:%M)"
  fi
  python3 run_final.py check ep --scene $s --tier final --size 720x1280 2>/dev/null | grep -qE "^\s*$s: ([0-9]+) / \1 frames" \
    && touch out_look3/DONE_$s && echo "chain: $s complete"
done

#!/bin/bash
# wait for the two sc06 draft workers, fill any gaps once, then conform + sheet + phone copy
P=/tmp/claude-0/-home-user-github-commit-quest-v2/94b8b382-ecfe-5ec4-8832-97f03dd08322/scratchpad/dz09
cd $P/ep1/pipe
while kill -0 10940 2>/dev/null || kill -0 19179 2>/dev/null; do sleep 60; done
echo "workers done $(date +%H:%M)"
DZ09_EP1_OUT=$P/ep1/pipe/out_sc06 python3 run_ep.py --scene sc06 --tier draft --size 360x640 --status 2>&1 | tail -5
# one gap-filling pass (resumable renderer skips finished frames)
DZ09_LOOK2=1 DZ09_EP1_OUT=$P/ep1/pipe/out_sc06 nice -n 10 python3 run_ep.py --scene sc06 --tier draft --size 360x640 --worker 0/2 > $S/sc06_fill0.log 2>&1 &
DZ09_LOOK2=1 DZ09_EP1_OUT=$P/ep1/pipe/out_sc06 nice -n 10 python3 run_ep.py --scene sc06 --tier draft --size 360x640 --worker 1/2 > $S/sc06_fill1.log 2>&1 &
wait
echo "fill pass done $(date +%H:%M)"
DZ09_EP1_OUT=$P/ep1/pipe/out_sc06 python3 run_ep.py --scene sc06 --tier draft --size 360x640 --status 2>&1 | tail -5
DZ09_EP1_OUT=$P/ep1/pipe/out_sc06 nice -n 5 python3 finish_ep.py scene --scene sc06 --tier draft --size 720x1280 --base-size 360x640 --ass ../audio/captions_ep1.ass --out $P/ep1/pipe/out/sc06_draft.mp4 --sheet $P/ep1/pipe/out/sc06_draft_sheet.png 2>&1 | tail -15
cd $P/ep1/pipe/out && nice -n 5 ffmpeg -hide_banner -loglevel error -y -i sc06_draft.mp4 -c:v libx264 -preset medium -crf 25 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart sc06_draft_send.mp4
ffprobe -v error -show_entries format=duration,size:stream=codec_type,nb_frames -of compact sc06_draft_send.mp4
ffmpeg -hide_banner -nostats -i sc06_draft.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:' | tail -2
echo "chain done $(date +%H:%M)"

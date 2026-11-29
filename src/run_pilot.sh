#!/bin/bash
# GPU queue for the pilot: wait until the crop job and every paper-6 GPU job are finished, then score and analyse.
cd /home/smart/paper7
L=logs/progress.txt; ts() { date '+%Y-%m-%d %H:%M:%S'; }
busy() { systemctl --user is-active -q p7_crop || systemctl --user is-active -q p6_render_luna25 || systemctl --user is-active -q p6_render_cv || systemctl --user is-active -q p6_render_nlst; }
echo "$(ts) p7_pilot queued: waiting for p7_crop and p6_render_* units" >> $L
while true; do
  while busy; do sleep 600; done
  sleep 120; busy || break   # re-check after a short pause (a new paper-6 unit may start right after another ends)
done
echo "$(ts) p7_pilot GPU free, scoring" >> $L
/home/smart/paper_fm/venv/bin/python src/score_pairs.py data/pilot_pairs.csv data/pilot > logs/score_pilot.log 2>&1 || { echo "$(ts) p7_pilot FAILED scoring" >> $L; exit 1; }
/home/smart/paper_fm/venv/bin/python src/analyze_pilot.py data/pilot_pairs.csv data/pilot_checks.csv data/pilot > logs/analyze_pilot.log 2>&1 || { echo "$(ts) p7_pilot FAILED analysis" >> $L; exit 1; }
echo "$(ts) p7_pilot DONE decision: $(python3 -c "import json;print(json.load(open('results/pilot_gonogo.json'))['decision'])")" >> $L

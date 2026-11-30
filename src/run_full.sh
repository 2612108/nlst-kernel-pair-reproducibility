#!/bin/bash
# GPU queue for the full primary run: wait for the full crop and every paper-6 GPU job, then score and analyse (one GPU job at a time).
cd /home/smart/paper7
L=logs/progress.txt; ts() { date '+%Y-%m-%d %H:%M:%S'; }; PY=/home/smart/paper_fm/venv/bin/python
busy() { systemctl --user is-active -q p7_crop_full || systemctl --user is-active -q p6_render_luna25 || systemctl --user is-active -q p6_render_cv || systemctl --user is-active -q p6_render_nlst; }
echo "$(ts) p7_full queued: waiting for p7_crop_full and p6_render_* units" >> $L
while true; do
  while busy; do sleep 600; done
  sleep 120; busy || break
done
grep -q "crop_full exit 0" $L || { echo "$(ts) p7_full STOPPED: full crop did not finish cleanly" >> $L; exit 1; }
echo "$(ts) p7_full GPU free, scoring" >> $L
$PY src/score_pairs.py data/pairs_primary.csv data/full --checks data/full_checks.csv > logs/score_full.log 2>&1 || { echo "$(ts) p7_full FAILED scoring" >> $L; exit 1; }
$PY src/analyze_full.py data/pairs_primary.csv data/full_checks.csv data/full results/full_primary.json data/pilot_pairs.csv > logs/analyze_full.log 2>&1 || { echo "$(ts) p7_full FAILED analysis" >> $L; exit 1; }
$PY -c "
import json; c=json.load(open('results/cohort_counts.json')); f=json.load(open('results/full_primary.json'))
c['primary_full_run_flow']=f['flow']; json.dump(c,open('results/cohort_counts.json','w'),indent=1)"
echo "$(ts) p7_full DONE: $(tail -1 logs/analyze_full.log)" >> $L

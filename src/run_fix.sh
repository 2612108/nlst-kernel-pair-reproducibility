#!/bin/bash
# Fix arm (Protocol Amendment 2), one GPU job. Waits until no other p6_* / p7_* user unit is active and the GPU is idle,
# then fine-tunes A2 (and A3 if the LUNA25 paired images are ready), scores A0-A3 and analyses.
cd /home/smart/paper7
L=logs/progress.txt; ts() { date '+%Y-%m-%d %H:%M:%S'; }; PY=/home/smart/paper_fm/venv/bin/python
others() { systemctl --user list-units --state=active --no-legend --plain 'p6_*' 'p7_*' | awk '{print $1}' | grep -v '^p7_fix\.service$'; }
gpu_busy() { [ "$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)" -gt 1500 ]; }
busy() { [ -n "$(others)" ] || gpu_busy; }
echo "$(ts) p7_fix queued: waiting for: $(others | tr '\n' ' ')" >> $L
while true; do
  while busy; do sleep 600; done
  sleep 120; busy || break
done
echo "$(ts) p7_fix GPU free, starting" >> $L
ARMS="A2"
if grep -q "p7_luna25 DONE" $L && [ -s /media/smart/LUNG_HDD1/paper7/luna25_alt_cnn.npy ]; then ARMS="A2 A3"; else echo "$(ts) p7_fix: LUNA25 paired images not ready, A3 not run (Amendment 2)" >> $L; fi
for arm in $ARMS; do for tag in cvck cv_s1 cv_s2; do for k in 0 1 2 3 4; do
  $PY src/fix_arm.py train --arm $arm --tag $tag --fold $k >> logs/fix_train.log 2>&1 || { echo "$(ts) p7_fix FAILED train $arm $tag $k" >> $L; exit 1; }
done; done; done
$PY src/fix_arm.py score > logs/fix_score.log 2>&1 || { echo "$(ts) p7_fix FAILED scoring" >> $L; exit 1; }
$PY src/fix_arm.py analyze > logs/fix_analyze.log 2>&1 || { echo "$(ts) p7_fix FAILED analysis" >> $L; exit 1; }
$PY src/make_secondary_report.py >> logs/fix_analyze.log 2>&1
echo "$(ts) p7_fix DONE: $(tail -2 logs/fix_analyze.log | head -1)" >> $L

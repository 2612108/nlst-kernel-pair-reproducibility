#!/bin/bash
# Secondary cohort (protocol 3.2), CPU + network only: stream/crop LUNA25 alternate-kernel series, score out-of-fold on CPU, analyse.
cd /home/smart/paper7
L=logs/progress.txt; ts() { date '+%Y-%m-%d %H:%M:%S'; }
/home/smart/nlst/venv/bin/python src/crop_luna25.py data/pairs_luna25.csv data/luna25_checks.csv > logs/crop_luna25.log 2>&1
rc=$?; echo "$(ts) luna25_crop exit $rc" >> $L; [ $rc -eq 0 ] || exit $rc
CUDA_VISIBLE_DEVICES= /home/smart/paper_fm/venv/bin/python src/score_luna25.py data/pairs_luna25.csv data/luna25_checks.csv data/luna25 > logs/score_luna25.log 2>&1 || { echo "$(ts) p7_luna25 FAILED scoring" >> $L; exit 1; }
/home/smart/paper_fm/venv/bin/python src/analyze_secondary.py luna25 > logs/analyze_luna25.log 2>&1 || { echo "$(ts) p7_luna25 FAILED analysis" >> $L; exit 1; }
/home/smart/paper_fm/venv/bin/python src/make_secondary_report.py >> logs/analyze_luna25.log 2>&1
echo "$(ts) p7_luna25 DONE: $(tail -1 logs/analyze_luna25.log)" >> $L

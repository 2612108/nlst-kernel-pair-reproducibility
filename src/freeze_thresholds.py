"""Freeze the operating points and model files BEFORE any alternate-kernel series is scored.
Rule (paper 4, ~/paper4/data/thresholds.json): rule-out threshold = 5th percentile of the malignant scores of the independent NLST
nodules on their original (annotated) series = fixed 95% sensitivity. CNN and FMCIB are copied from paper 4 and re-derived as a
check; CT-FM uses the same rule on the paper-1 scores (feats/nlst_scores.npz). Writes results/frozen.json.
Run with ~/paper_fm/venv/bin/python."""
import json, hashlib, glob, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HOME, P7, META


def md5(f):
    h = hashlib.md5()
    with open(f, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


S = np.load(f"{HOME}/paper_fm/feats/nlst_scores.npz"); M = pd.read_csv(META, dtype={"PatientID": str})
sel = (M.label.values >= 0) & ~M.in_luna25.values; y = M.label.values[sel]
p4 = json.load(open(f"{HOME}/paper4/data/thresholds.json"))
thr = {}
for k, name in (("cnn", "CNN"), ("fmcib", "FMCIB frozen + LR"), ("ctfm", "CT-FM frozen + LR")):
    t = float(np.quantile(S[name][sel][y == 1], 0.05)); thr[k] = t
    if k in p4: assert abs(t - p4[k]) < 1e-12, (k, t, p4[k])
files = sorted(glob.glob(f"{HOME}/paper_pathology/exp/ckpt_luna25/cv*_fold*.pt")) + [f"{HOME}/paper_fm/weights/fmcib.torch",
         f"{HOME}/paper_fm/feats/fmcib_luna25.npy", f"{HOME}/paper_fm/feats/ctfm_luna25_l4.npy", f"{HOME}/paper_fm/check_results.json",
         f"{HOME}/paper_fm/ctfm_results.json", f"{HOME}/paper_pathology/exp/luna25_meta.npz", f"{HOME}/paper_seg/weights/w16_s0.pt",
         f"{HOME}/paper4/data/thresholds.json", f"{HOME}/paper_fm/feats/nlst_scores.npz"]
out = dict(rule="5th percentile of malignant scores, independent NLST nodules, original series (fixed 95% sensitivity); paper 4 rule",
           n_malignant=int((y == 1).sum()), n_benign=int((y == 0).sum()), thresholds=thr,
           lung_rads_size_cut_mm=dict(cat3=6.0, cat4A=8.0, cat4B=15.0, rule="mean diameter, solid baseline, v2022; binary positive = >=6 mm"),
           md5={f.replace(HOME, "~"): md5(f) for f in files if os.path.exists(f)})
json.dump(out, open(f"{P7}/results/frozen.json", "w"), indent=1); print(json.dumps(thr, indent=1))

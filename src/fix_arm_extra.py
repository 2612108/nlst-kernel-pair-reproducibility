"""Fix arm, descriptive CPU-only extras (no new model run): logit scale of each arm, kernel difference relative to that scale,
flips by label, and checkpoint epochs from the training log. Reads data/fix_scores.npz + results/fix_arm.json.
Writes aggregate numbers only -> results/fix_arm_extra.json.
usage: ~/paper_fm/venv/bin/python src/fix_arm_extra.py"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P7, DATA
from analyze_secondary import load_primary
from common import family

SEEDS = ("cvck", "cv_s1", "cv_s2")
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))

Z = np.load(f"{DATA}/fix_scores.npz", allow_pickle=True); FX = json.load(open(f"{P7}/results/fix_arm.json"))
W = load_primary().set_index("aid").loc[Z["aid_T1"]].reset_index(); y = W.label.values.astype(int)
sharp_orig = W.k0.map(family).values == "sharp"
import pandas as pd
from common import META
Mt = pd.read_csv(META, dtype={"PatientID": str}); Mt = Mt[(Mt.label >= 0) & (~Mt.in_luna25) & Mt.inside]
out = dict(note="descriptive, computed after the fix-arm result; not prespecified", threshold_set=dict(n=int(len(Mt)), n_malignant=int((Mt.label == 1).sum())), arms={})
for a in FX["arms"]:
    o = np.mean([Z[f"{a}_{t}_T1o"] for t in SEEDS], 0); al = np.mean([Z[f"{a}_{t}_T1a"] for t in SEEDS], 0)
    thr = FX["threshold_used"][a]; flip = (o >= thr) != (al >= thr)
    L = lg(np.r_[o, al]); d = np.where(sharp_orig, lg(o) - lg(al), lg(al) - lg(o))  # sharp minus soft
    r = dict(logit_sd=float(L.std(ddof=1)), sd_diff_over_sd_logit=float(d.std(ddof=1) / L.std(ddof=1)),
             median_prob=float(np.median(np.r_[o, al])),
             flips_malignant=[int(flip[y == 1].sum()), int((y == 1).sum())], flips_benign=[int(flip[y == 0].sum()), int((y == 0).sum())])
    if a != "A0":
        ep = [t["best_epoch"] for t in FX["training_log"] if t["arm"] == a and not t.get("smoke")]
        if ep: r.update(n_models=len(ep), best_epoch_first=int(sum(e == 0 for e in ep)), best_epoch_median=float(np.median(ep)))
        r["mcnemar_unadjusted_p"] = FX["E1_dF_T1_vs_A0"][a]["mcnemar_exact_p"]
        f0 = (np.mean([Z[f"A0_{t}_T1o"] for t in SEEDS], 0) >= FX["threshold_used"]["A0"]) != (np.mean([Z[f"A0_{t}_T1a"] for t in SEEDS], 0) >= FX["threshold_used"]["A0"])
        r["flip_both"] = int((flip & f0).sum()); r["flip_A0_only"] = int((f0 & ~flip).sum()); r["flip_arm_only"] = int((flip & ~f0).sum())
    out["arms"][a] = r
json.dump(out, open(f"{P7}/results/fix_arm_extra.json", "w"), indent=1)
print(json.dumps(out, indent=1))

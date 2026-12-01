"""Mock review round 2 (01/12/2026), CPU only, existing scores; exploratory, not prespecified. Writes results/review_extra2.json (aggregate only).
  1 cross-fitted thresholds: participants of the independent NLST set split into 5 folds (seed 0); for each primary pair, the CNN threshold
    is the 5th percentile of malignant scores of the other folds (fix-run A0 ensemble scores); flips and D vs size
  2 participant-level bootstrap p-value for the primary D (cluster-aware alternative to McNemar)
  3 discrimination of the diameter vs the CNN on the annotated members of the primary pairs, overall and within size categories
usage: ~/paper_fm/venv/bin/python src/review_extra2.py"""
import os, sys, json
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P7, DATA, META
from analyze_secondary import Boot, load_primary

SEEDS = ("cvck", "cv_s1", "cv_s2")
FR = json.load(open(f"{P7}/results/frozen.json"))["thresholds"]
Z = np.load(f"{DATA}/fix_scores.npz", allow_pickle=True)
ens = lambda s: np.mean([Z[f"A0_{t}_{s}"] for t in SEEDS], 0)
Mt = pd.read_csv(META, dtype={"PatientID": str}).iloc[Z["idx_T3n"]].reset_index(drop=True); s3 = ens("T3n")
W = load_primary().set_index("aid").loc[Z["aid_T1"]].reset_index(); y = W.label.values.astype(int); bt = Boot(W.PatientID.values)
so, sa = ens("T1o"), ens("T1a"); lr6 = (W.seg_D_orig.values >= 6) != (W.seg_D_alt.values >= 6)
out = dict(note="exploratory, mock review round 2; not prespecified")

# 1 cross-fitted thresholds
pats = np.array(sorted(Mt.PatientID.unique())); rng = np.random.RandomState(0); rng.shuffle(pats); fo = {p: i % 5 for i, p in enumerate(pats)}
f3 = Mt.PatientID.map(fo).values; f1 = W.PatientID.map(fo).values
thr = {k: float(np.quantile(s3[(f3 != k) & (Mt.label.values == 1)], 0.05)) for k in range(5)}
t1 = np.array([thr[k] for k in f1]); flip = (so >= t1) != (sa >= t1)
out["crossfit"] = dict(thresholds=thr, flips=bt.rate(flip), D=bt.diff(flip, lr6), sens_annotated=float((so[y == 1] >= t1[y == 1]).mean()))

# 2 bootstrap p-value of the primary D
fc = (so >= FR["cnn"]) != (sa >= FR["cnn"])
bd = np.array([fc[b].mean() - lr6[b].mean() for b in bt.B]); d0 = fc.mean() - lr6.mean()
out["primary_bootstrap_p"] = dict(D=float(d0), p_two_sided=float(min(1.0, 2 * min((bd - d0 <= -d0).mean(), (bd - d0 >= -d0).mean()))),
                                  ci_halfwidth_pp=float(100 * (np.percentile(bd, 97.5) - np.percentile(bd, 2.5)) / 2))

# 3 discrimination of diameter vs CNN (annotated member)
D = W.seg_D_orig.values; cat = W.seg_cat_orig.values.astype(int)
auc = lambda yy, ss: float(roc_auc_score(yy, ss)) if len(np.unique(yy)) == 2 else None
out["discrimination"] = dict(overall=dict(cnn=auc(y, so), diameter=auc(y, D), n=int(len(y)), malignant=int(y.sum())),
                             by_category={c: dict(n=int((cat == i).sum()), malignant=int(y[cat == i].sum()), cnn=auc(y[cat == i], so[cat == i]),
                                                  diameter=auc(y[cat == i], D[cat == i]))
                                          for i, c in enumerate(["<6", "6-<8", "8-<15", ">=15"])})
import platform, torch, sklearn, SimpleITK
out["software"] = dict(python=platform.python_version(), torch=torch.__version__, sklearn=sklearn.__version__, simpleitk=SimpleITK.Version_VersionString(),
                       numpy=np.__version__, pandas=pd.__version__)
json.dump(out, open(f"{P7}/results/review_extra2.json", "w"), indent=1)
print(json.dumps(out, indent=1))

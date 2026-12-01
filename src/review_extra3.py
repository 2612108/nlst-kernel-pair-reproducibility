"""Mock review rounds 4-5 (01/12/2026), CPU only, existing scores; exploratory/sensitivity analyses, not prespecified.
Writes results/review_extra3.json (aggregate only).
  1 one nodule per participant (same random draw as analyze_full.py, RandomState(1)): bootstrap 95% CI of D (2000, seed 0)
  2 within-size-category AUC of the CNN and of the mean diameter (annotated members) with participant-bootstrap 95% CIs
  3 prevalence reweighting: flip rate at a screening-like malignancy prevalence pi (1%, 2%, 4%) = pi*F_malignant + (1-pi)*F_benign,
    for every model and the size rule, with D vs size; participant bootstrap (the same resamples for every quantity)
  4 second, rule-based size measure (no learning): diameter of the largest sphere inside the > -400 HU region at the block centre
    (Euclidean distance transform on the 1-mm raw block; existing column size_auto). Flips at 6 mm and at the cut-off matched to the
    positive rate of the segmenter's 6-mm rule; agreement with the segmenter's mean diameter
usage: CUDA_VISIBLE_DEVICES= ~/paper_fm/venv/bin/python src/review_extra3.py"""
import os, sys, json
import numpy as np, pandas as pd
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P7, DATA
from analyze_secondary import Boot, load_primary, icc21, NB, SEED

FR = json.load(open(f"{P7}/results/frozen.json"))["thresholds"]; FP = json.load(open(f"{P7}/results/frozen_pubbase.json"))["thresholds"]
THR = dict(FR, **FP); ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
W = load_primary(); y = W.label.values.astype(int); pid = W.PatientID.values; bt = Boot(pid)
S = pd.read_csv(f"{DATA}/pubbase_scores.csv")
o = S[S.cohort == "nlst_indep"].set_index("aid"); a = S[(S.cohort == "primary") & (S.member == "alt")].set_index("aid")
W["pub3d_orig"] = W.aid.map(o.pub3d).values; W["pub3d_alt"] = W.aid.map(a.pub3d).values
fl = {k: (W[f"{k}_orig"].values >= THR[k]) != (W[f"{k}_alt"].values >= THR[k]) for k in ("cnn", "fmcib", "ctfm", "pub3d")}
fl["size"] = (W.seg_D_orig.values >= 6) != (W.seg_D_alt.values >= 6)
out = dict(note="exploratory/sensitivity analyses after mock reviews 4-5; not prespecified")

# 1 one nodule per participant: same draw as analyze_full.py
up = np.unique(pid); ix = {u: np.where(pid == u)[0] for u in up}; rs = np.random.RandomState(1)
one = np.array([rs.choice(ix[u]) for u in up])
fa, fb = fl["cnn"][one], fl["size"][one]; rng = np.random.RandomState(SEED)
bs = [fa[b].mean() - fb[b].mean() for b in (rng.randint(0, len(one), len(one)) for _ in range(NB))]
n10, n01 = int((fa & ~fb).sum()), int((~fa & fb).sum())
out["one_nodule_per_participant"] = dict(N=int(len(one)), D=float(fa.mean() - fb.mean()), ci95=ci(bs), discordant_cnn_only=n10, discordant_size_only=n01,
                                         mcnemar_exact_p=float(binomtest(n10, n10 + n01, 0.5).pvalue))

# 2 within-category AUC with CIs (annotated member; frozen CNN score as in the primary analysis)
D = W.seg_D_orig.values; cat = W.seg_cat_orig.values.astype(int); so = W.cnn_orig.values; res = {}
for i, c in enumerate(["<6", "6-<8", "8-<15", ">=15"]):
    sel = cat == i; bc, bd, bdiff = [], [], []
    for b in bt.B:
        bb = b[sel[b]]
        if len(bb) and len(np.unique(y[bb])) == 2:
            ac, ad = roc_auc_score(y[bb], so[bb]), roc_auc_score(y[bb], D[bb]); bc.append(ac); bd.append(ad); bdiff.append(ac - ad)
    ac, ad = roc_auc_score(y[sel], so[sel]), roc_auc_score(y[sel], D[sel])
    res[c] = dict(n=int(sel.sum()), malignant=int(y[sel].sum()), cnn=float(ac), cnn_ci95=ci(bc), diameter=float(ad), diameter_ci95=ci(bd),
                  diff=float(ac - ad), diff_ci95=ci(bdiff))
out["auc_within_category"] = res

# 3 prevalence reweighting
mal, ben = y == 1, y == 0
def rew(f, pi, idx=None):
    idx = np.arange(len(y)) if idx is None else idx
    return pi * f[idx][mal[idx]].mean() + (1 - pi) * f[idx][ben[idx]].mean()
pr = {}
for pi in (0.01, 0.02, 0.04):
    r = {}
    for k in ("cnn", "fmcib", "ctfm", "pub3d", "size"):
        r[k] = dict(rate=float(rew(fl[k], pi)), ci95=ci([rew(fl[k], pi, b) for b in bt.B]))
        if k != "size":
            r[k]["D_vs_size"] = float(rew(fl[k], pi) - rew(fl["size"], pi)); r[k]["D_ci95"] = ci([rew(fl[k], pi, b) - rew(fl["size"], pi, b) for b in bt.B])
    pr[f"{pi:.2f}"] = r
out["prevalence_reweighted"] = pr
out["flip_by_label"] = {k: dict(malignant=float(fl[k][mal].mean()), benign=float(fl[k][ben].mean())) for k in fl}

# 4 second, rule-based size measure
Sa_o, Sa_a = W.size_auto_orig.values, W.size_auto_alt.values
f6 = (Sa_o >= 6) != (Sa_a >= 6)
pos = float((D >= 6).mean()); t = float(np.quantile(Sa_o, 1 - pos)); fm = (Sa_o >= t) != (Sa_a >= t)
d = Sa_a - Sa_o
out["second_size_measure"] = dict(method="2 x max Euclidean distance inside > -400 HU within 5 mm of block centre, 1-mm grid (rule-based)",
    flip_6mm=bt.rate(f6), positive_rate_6mm=float((Sa_o >= 6).mean()), cut_matched_mm=t, flip_matched=bt.rate(fm),
    D_cnn_vs_matched=bt.diff(fl["cnn"], fm), D_cnn_vs_6mm=bt.diff(fl["cnn"], f6),
    spearman_vs_segmenter=float(pd.Series(Sa_o).corr(pd.Series(D), method="spearman")),
    icc_members=icc21(Sa_o, Sa_a), median_abs_member_diff_mm=float(np.median(np.abs(d))),
    auc_annotated=float(roc_auc_score(y, Sa_o)), auc_segmenter_diameter=float(roc_auc_score(y, D)))
# 5 benign nodules >= 6 mm on the annotated member (where a rule-out could change management)
bg = ben & (D >= 6)
out["benign_ge6"] = dict(N=int(bg.sum()), cnn=bt.rate(fl["cnn"], bg), size=bt.rate(fl["size"], bg), pub3d=bt.rate(fl["pub3d"], bg),
                         D_cnn=bt.diff(fl["cnn"], fl["size"], bg))
json.dump(out, open(f"{P7}/results/review_extra3.json", "w"), indent=1)
print(json.dumps(out, indent=1)[:4000])

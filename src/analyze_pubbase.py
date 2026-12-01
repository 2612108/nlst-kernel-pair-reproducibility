"""Amendment 3 (POST HOC) analysis: official LUNA25 baseline (3D index public model, 2D supplementary) on the primary pairs and,
descriptively (in-sample), on the LUNA25 pairs; plus the operating-point sweep (flip rate vs positive rate, all models + size).
Same bootstrap/McNemar code as the secondary analyses (analyze_secondary.Boot: participant bootstrap 2000, seed 0; exact McNemar).
Aggregate numbers only -> results/pubbase.json.  usage: CUDA_VISIBLE_DEVICES= ~/paper_fm/venv/bin/python src/analyze_pubbase.py"""
import os, sys, json
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P7, DATA, family
from analyze_secondary import Boot, agree, load_primary, lg

FR = json.load(open(f"{P7}/results/frozen.json"))["thresholds"]; FP = json.load(open(f"{P7}/results/frozen_pubbase.json"))
THR = dict(FR, **FP["thresholds"])
S = pd.read_csv(f"{DATA}/pubbase_scores.csv")
out = dict(note="POST HOC (Amendment 3). Official LUNA25 baseline, released weights; thresholds from results/frozen_pubbase.json",
           thresholds=FP["thresholds"], auc_original_members_independent_nlst=FP["auc_original_members"],
           n_threshold_set=dict(malignant=FP["n_malignant"], benign=FP["n_benign"]))

# ---------- primary cohort (1,318 analysed pairs, rebuilt exactly as analyze_full.py)
W = load_primary()
o = S[S.cohort == "nlst_indep"].set_index("aid"); a = S[(S.cohort == "primary") & (S.member == "alt")].set_index("aid")
for m in ("pub3d", "pub2d"):
    W[f"{m}_orig"] = W.aid.map(o[m]).values; W[f"{m}_alt"] = W.aid.map(a[m]).values
assert W[["pub3d_orig", "pub3d_alt"]].notna().all().all(), "missing public-model scores"
y = W.label.values.astype(int); bt = Boot(W.PatientID.values)
sharp_orig = (W.k0.map(family) == "sharp").values
def mem(c):  # soft, sharp
    o_, a_ = W[f"{c}_orig"].values, W[f"{c}_alt"].values
    return np.where(sharp_orig, a_, o_), np.where(sharp_orig, o_, a_)
fl = {k: (W[f"{k}_orig"].values >= THR[k]) != (W[f"{k}_alt"].values >= THR[k]) for k in ("cnn", "fmcib", "ctfm", "pub3d", "pub2d")}
fl["lr6"] = (W.seg_D_orig.values >= 6) != (W.seg_D_alt.values >= 6)
P = dict(N=int(len(W)), malignant=int(y.sum()), participants=int(W.PatientID.nunique()))
for k in ("pub3d", "pub2d"):
    so, sh = mem(k); t = THR[k]
    dist = np.abs(lg(W[f"{k}_orig"].values) - lg(t))
    P[k] = dict(F=bt.rate(fl[k]), vs_size=bt.diff(fl[k], fl["lr6"]), vs_cnn=bt.diff(fl[k], fl["cnn"]),
                agreement_sharp_minus_soft=agree(so, sh), auc=bt.dauc(y, so, sh),
                sens_soft=float((so[y == 1] >= t).mean()), sens_sharp=float((sh[y == 1] >= t).mean()),
                spec_soft=float((so[y == 0] < t).mean()), spec_sharp=float((sh[y == 0] < t).mean()),
                positive_rate_orig=float((W[f"{k}_orig"].values >= t).mean()),
                flip_malignant=bt.rate(fl[k], y == 1), flip_benign=bt.rate(fl[k], y == 0),
                flip_near_logit_le1=bt.rate(fl[k], dist <= 1), flip_far_logit_gt1=bt.rate(fl[k], dist > 1),
                n_flip=int(fl[k].sum()), ruled_out_soft_only=int(((so < t) & (sh >= t)).sum()), ruled_out_sharp_only=int(((sh < t) & (so >= t)).sum()))
P["F_size"] = bt.rate(fl["lr6"]); P["F_cnn"] = bt.rate(fl["cnn"])
P["spearman_pub3d_cnn_orig"] = float(pd.Series(W.pub3d_orig).corr(pd.Series(W.cnn_orig), method="spearman"))
out["primary"] = P

# ---------- operating-point sweep: thresholds = quantiles of each model's original-member scores; flip rate with participant bootstrap
rates = np.round(np.arange(0.05, 0.951, 0.025), 3); sw = {}
cols = dict(cnn="cnn", fmcib="fmcib", ctfm="ctfm", pub3d="pub3d", size="seg_D")
for name, c in cols.items():
    so_, al_ = W[f"{c}_orig"].values, W[f"{c}_alt"].values; rows = []
    for r in rates:
        t = float(np.quantile(so_, 1 - r)); f = (so_ >= t) != (al_ >= t); q = bt.rate(f)
        rows.append(dict(target_positive_rate=float(r), realised_positive_rate=float((so_ >= t).mean()), threshold=t,
                         sens=float((so_[y == 1] >= t).mean()), flip=q["rate"], ci95=q["ci95"]))
    sw[name] = rows
# where each frozen operating point sits on the sweep
sw["frozen_points"] = {k: dict(positive_rate=float((W[f"{k}_orig"].values >= THR[k]).mean()), flip=float(fl[k].mean())) for k in ("cnn", "fmcib", "ctfm", "pub3d")}
sw["frozen_points"]["size"] = dict(positive_rate=float((W.seg_D_orig.values >= 6).mean()), flip=float(fl["lr6"].mean()))
# summary: flip rate at matched positive rates 20/40/60%
sw["matched_summary"] = {f"{int(r*100)}%": {n: next(x for x in sw[n] if abs(x["target_positive_rate"] - r) < 1e-9)["flip"] for n in cols}
                         for r in (0.2, 0.4, 0.6)}
# size rule matched to each model's own frozen positive rate (post hoc): D = model flip at its 95%-sensitivity threshold minus
# flip of a size cut-off giving the same positive rate on the annotated members
mt = {}
for k in ("cnn", "fmcib", "ctfm", "pub3d"):
    pos = float((W[f"{k}_orig"].values >= THR[k]).mean()); ts = float(np.quantile(W.seg_D_orig.values, 1 - pos))
    fsz = (W.seg_D_orig.values >= ts) != (W.seg_D_alt.values >= ts)
    mt[k] = dict(positive_rate=pos, size_cut_mm=ts, size_positive_rate=float((W.seg_D_orig.values >= ts).mean()), size=bt.rate(fsz), model=bt.rate(fl[k]), D=bt.diff(fl[k], fsz))
sw["size_matched_to_model_positive_rate"] = mt
out["sweep"] = sw

# ---------- LUNA25 pairs: descriptive, in-sample for the public model (QC as Amendment 1)
L = S[S.cohort == "luna25"].pivot(index="aid", columns="member", values=["pub3d", "pub2d"]); L.columns = [f"{x}_{m}" for x, m in L.columns]
PL = pd.read_csv(f"{DATA}/pairs_luna25.csv", dtype={"PatientID": str}).drop_duplicates("aid").set_index("aid")
LS = pd.read_csv(f"{DATA}/luna25_scores.csv").set_index("aid")
L = L.join(PL[["PatientID", "label", "k0", "k1"]]).join(LS[["cnn_orig", "cnn_alt", "seg_D_orig", "seg_D_alt"]], how="inner").reset_index()
yl = L.label.values.astype(int); bl = Boot(L.PatientID.values)
f3 = (L.pub3d_orig.values >= THR["pub3d"]) != (L.pub3d_alt.values >= THR["pub3d"]); fs = (L.seg_D_orig.values >= 6) != (L.seg_D_alt.values >= 6)
out["luna25_descriptive_in_sample"] = dict(N=int(len(L)), malignant=int(yl.sum()), participants=int(L.PatientID.nunique()),
    pub3d=bl.rate(f3), size=bl.rate(fs), pub3d_minus_size=float(f3.mean() - fs.mean()),
    pub3d_flip_malignant=int(f3[yl == 1].sum()), pub3d_sens_orig=float((L.pub3d_orig.values[yl == 1] >= THR["pub3d"]).mean()),
    pub2d=bl.rate((L.pub2d_orig.values >= THR["pub2d"]) != (L.pub2d_alt.values >= THR["pub2d"])),
    auc_orig_in_sample=float(roc_auc_score(yl, L.pub3d_orig.values)),
    note="original member may be in the released model's training data: in-sample, no comparison claim")
json.dump(out, open(f"{P7}/results/pubbase.json", "w"), indent=1)
p = P["pub3d"]
print(f"primary N={P['N']} pub3d F={p['F']['rate']:.4f} {p['F']['ci95']} D_size={p['vs_size']['D']:+.4f} {p['vs_size']['ci95']} p={p['vs_size']['mcnemar_exact_p']:.3g} "
      f"AUC soft/sharp {p['auc']['auc_1']:.3f}/{p['auc']['auc_2']:.3f}; LUNA25 {out['luna25_descriptive_in_sample']['pub3d']['rate']:.4f}")
print(json.dumps(sw["matched_summary"], indent=1))

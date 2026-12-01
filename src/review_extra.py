"""Additional CPU-only analyses requested by the pre-submission mock review (round 1, 01/12/2026). All exploratory, not prespecified.
No new training; the CNN is only re-run on CPU for single-model scores. Writes aggregate numbers only -> results/review_extra.json.
  1 size strata: CNN vs size flips in nodules >= 6 mm on the annotated member (where rule-out could change management)
  2 operating-point-matched comparison: CNN threshold set to the positive rate of size rules (4-10 mm) on annotated members
  3 thresholds set outside the NLST test population: 5th percentile of malignant out-of-fold LUNA25 scores (A0-A3)
  4 LUNA25 pairs: same LUNA25-derived 95%-sensitivity threshold; pairs with one soft and one sharp member only
  5 the malignant CNN flips (direction, size, vendor), aggregate only
  6 per-seed (5-fold ensemble) and single-model flips, each at its own 95%-sensitivity threshold (2613 independent NLST nodules)
  7 size comparator vs reference diameters (annotation collection and NLST radiologist record)
  8 logit distance from the threshold by label (checks the <=1 / >1 strata)
usage: CUDA_VISIBLE_DEVICES= ~/paper_fm/venv/bin/python src/review_extra.py"""
import os, sys, json
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P7, DATA, HOME, META, family
from analyze_secondary import Boot, agree, load_primary, lg

SEEDS = ("cvck", "cv_s1", "cv_s2"); EXP = f"{HOME}/paper_pathology/exp"
FR = json.load(open(f"{P7}/results/frozen.json"))["thresholds"]; FX = json.load(open(f"{P7}/results/fix_arm.json"))
Z = np.load(f"{DATA}/fix_scores.npz", allow_pickle=True)
out = dict(note="exploratory analyses added after the mock review; not prespecified; CPU only")

# ---------- primary cohort
W = load_primary(); y = W.label.values.astype(int); bt = Boot(W.PatientID.values)
cnn_flip = (W.cnn_orig.values >= FR["cnn"]) != (W.cnn_alt.values >= FR["cnn"])
lr6 = (W.seg_D_orig.values >= 6) != (W.seg_D_alt.values >= 6)
ge6 = W.seg_D_orig.values >= 6
out["size_ge6_annotated"] = dict(cnn=bt.rate(cnn_flip, ge6), size=bt.rate(lr6, ge6), D=bt.diff(cnn_flip, lr6, ge6),
                                 malignant=int((y[ge6] == 1).sum()))
out["size_lt6_annotated"] = dict(cnn=bt.rate(cnn_flip, ~ge6), size=bt.rate(lr6, ~ge6), D=bt.diff(cnn_flip, lr6, ~ge6))

# 2 operating-point matched: CNN threshold = quantile giving the same positive rate as the size rule on annotated members
op = []
for t in (4, 5, 6, 7, 8, 10):
    pos = float((W.seg_D_orig.values >= t).mean()); thr = float(np.quantile(W.cnn_orig.values, 1 - pos))
    fc = (W.cnn_orig.values >= thr) != (W.cnn_alt.values >= thr); fs = (W.seg_D_orig.values >= t) != (W.seg_D_alt.values >= t)
    op.append(dict(size_mm=t, positive_rate=pos, cnn_threshold=thr, sens_size=float((W.seg_D_orig.values[y == 1] >= t).mean()),
                   sens_cnn=float((W.cnn_orig.values[y == 1] >= thr).mean()), cnn=bt.rate(fc), size=bt.rate(fs), D=bt.diff(fc, fs)))
out["operating_point_matched"] = op

# 3 thresholds from out-of-fold LUNA25 (outside the NLST test population)
meta = np.load(f"{EXP}/luna25_meta.npz", allow_pickle=True); yl = meta["label"].astype(int)
ens = lambda a, s: np.mean([Z[f"{a}_{t}_{s}"] for t in SEEDS], 0)
lthr = {a: float(np.quantile(ens(a, "T3l")[yl == 1], 0.05)) for a in FX["arms"]}
fl = {a: (ens(a, "T1o") >= lthr[a]) != (ens(a, "T1a") >= lthr[a]) for a in FX["arms"]}
Wf = W.set_index("aid").loc[Z["aid_T1"]].reset_index(); btf = Boot(Wf.PatientID.values); yf = Wf.label.values.astype(int)
lr6f = (Wf.seg_D_orig.values >= 6) != (Wf.seg_D_alt.values >= 6)
out["luna25_threshold"] = {a: dict(threshold=lthr[a], flips=btf.rate(fl[a]), sens_nlst=float((ens(a, "T1o")[yf == 1] >= lthr[a]).mean()),
                                   D_vs_size=btf.diff(fl[a], lr6f), **({} if a == "A0" else {"dF_vs_A0": btf.diff(fl[a], fl["A0"])}))
                           for a in FX["arms"]}

# 4 LUNA25 pairs at the LUNA25-derived threshold; soft/sharp-only subset
P = pd.read_csv(f"{DATA}/pairs_luna25.csv", dtype={"PatientID": str}); S = pd.read_csv(f"{DATA}/luna25_scores.csv")
Ck = pd.read_csv(f"{DATA}/luna25_checks.csv").drop_duplicates("aid", keep="last"); okc = Ck.ok.astype(str) == "True"
qc = okc & (Ck.ncc0 >= 0.80) & (Ck.best_shift == "0/0/0")
L = S.merge(P.drop(columns=["fold"]), on="aid"); L = L[L.aid.isin(Ck.aid[qc])].reset_index(drop=True)
bl = Boot(L.PatientID.values); yL = L.label.values.astype(int); t0 = lthr["A0"]
fcL = (L.cnn_orig.values >= t0) != (L.cnn_alt.values >= t0); fsL = (L.seg_D_orig.values >= 6) != (L.seg_D_alt.values >= 6)
fcL_frozen = (L.cnn_orig.values >= FR["cnn"]) != (L.cnn_alt.values >= FR["cnn"])
opp = (L.k0.map(family).values != L.k1.map(family).values) & (L.k0.map(family).values != "other") & (L.k1.map(family).values != "other")
out["luna25_pairs"] = dict(n=int(len(L)), sens_frozen_threshold=float((L.cnn_orig.values[yL == 1] >= FR["cnn"]).mean()),
                           sens_luna25_threshold=float((L.cnn_orig.values[yL == 1] >= t0).mean()),
                           luna25_threshold=dict(cnn=bl.rate(fcL), size=bl.rate(fsL), D=bl.diff(fcL, fsL)),
                           soft_sharp_only=dict(n=int(opp.sum()), cnn=bl.rate(fcL_frozen, opp), size=bl.rate(fsL, opp), D=bl.diff(fcL_frozen, fsL, opp)),
                           annotated_family_counts={k: int(v) for k, v in L.k0.map(family).value_counts().items()})

# 5 malignant CNN flips (aggregate)
so_sharp = W.k0.map(family).values == "sharp"
soft = np.where(so_sharp, W.cnn_alt, W.cnn_orig); sharp = np.where(so_sharp, W.cnn_orig, W.cnn_alt)
mf = cnn_flip & (y == 1)
cat = np.array(["<6", "6-<8", "8-<15", ">=15"])[W.seg_cat_orig.values.astype(int)]
out["malignant_flips"] = dict(n=int(mf.sum()), ruled_out_on_soft_only=int((mf & (soft < FR["cnn"])).sum()),
                              ruled_out_on_sharp_only=int((mf & (sharp < FR["cnn"])).sum()),
                              size_category={k: int(v) for k, v in pd.Series(cat[mf]).value_counts().items()},
                              vendor={k: int(v) for k, v in W.man[mf].value_counts().items()},
                              size_decision_also_flipped=int((mf & lr6).sum()),
                              mean_diameter_mm=[float(x) for x in np.sort(W.seg_D_orig.values[mf])])

# 6 per-seed and single-model flips (CPU re-scoring of the 15 frozen fold models)
import fix_arm as FA
FA.DEV = FA.torch.device("cpu"); FA.R.dev = FA.DEV
aid1, X1o, X1a = FA.t1_inputs()
Mt = pd.read_csv(META, dtype={"PatientID": str}); ind = np.where((Mt.label >= 0) & (~Mt.in_luna25) & Mt.inside)[0]; y3 = Mt.label.values[ind].astype(int)
X3 = np.load(f"{HOME}/paper_fm/feats/nlst_cnn.npy", mmap_mode="r")
Wa = W.set_index("aid").loc[aid1].reset_index(); bta = Boot(Wa.PatientID.values); lr6a = (Wa.seg_D_orig.values >= 6) != (Wa.seg_D_alt.values >= 6)
single, seeds = [], {}
for tag in SEEDS:
    so_, sa_, s3_ = [], [], []
    for k in range(5):
        m, fwd = FA.build(FA.model_paths("A0", tag, k))
        a, b, c = FA.predict(m, fwd, X1o), FA.predict(m, fwd, X1a), FA.predict(m, fwd, X3[ind])
        thr = float(np.quantile(c[y3 == 1], 0.05)); f = (a >= thr) != (b >= thr)
        single.append(dict(seed=tag, fold=k, threshold=thr, flips=int(f.sum()), rate=float(f.mean())))
        so_.append(a); sa_.append(b); s3_.append(c)
    a, b, c = np.mean(so_, 0), np.mean(sa_, 0), np.mean(s3_, 0); thr = float(np.quantile(c[y3 == 1], 0.05)); f = (a >= thr) != (b >= thr)
    seeds[tag] = dict(threshold=thr, flips=bta.rate(f), D_vs_size=bta.diff(f, lr6a))
r = np.array([s["rate"] for s in single])
out["per_seed"] = seeds
out["single_model"] = dict(models=single, N=int(len(aid1)), rate_min=float(r.min()), rate_median=float(np.median(r)), rate_max=float(r.max()),
                           n_models_rate_above_size=int((r > lr6a.mean()).sum()), size_rate=float(lr6a.mean()))

# 7 size comparator vs reference diameters (annotated member, automatic long axis / mean diameter)
B = pd.read_csv(f"{HOME}/paper_fm/feats/nlst_brock.csv").set_index("aid")
hb = W.aid.isin(B.index[B.matched.astype(str) == "True"]).values
rad = B.reindex(W.aid).size_mm.values
out["size_vs_reference"] = dict(
    annotation_diameter=agree(W.diam_mm.values, W.seg_D_orig.values, logit=False),
    radiologist_long_axis=agree(rad[hb], W.seg_dl_orig.values[hb], logit=False) | dict(n=int(hb.sum())),
    radiologist_ge6_agreement=float(((rad[hb] >= 6) == (W.seg_D_orig.values[hb] >= 6)).mean()))

# 8 logit distance by label
dist = np.abs(lg(W.cnn_orig.values) - lg(FR["cnn"]))
out["logit_distance"] = dict(gt1_total=int((dist > 1).sum()), gt1_malignant=int(((dist > 1) & (y == 1)).sum()), gt1_benign=int(((dist > 1) & (y == 0)).sum()),
                             median_malignant=float(np.median(dist[y == 1])), median_benign=float(np.median(dist[y == 0])))
json.dump(out, open(f"{P7}/results/review_extra.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ("single_model",)}, indent=1)[:6000])
print("single:", out["single_model"]["rate_min"], out["single_model"]["rate_median"], out["single_model"]["rate_max"])

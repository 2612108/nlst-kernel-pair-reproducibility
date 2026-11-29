"""Pilot go/no-go (protocol section 9). Reads the pair table, crop checks, scores and frozen thresholds; labels are used only for
the per-label breakdown. The paired test D = F_AI - F_LR and its CI are NOT computed here (prespecified).
Writes results/pilot_gonogo.json (aggregate numbers only).
usage: ~/paper_fm/venv/bin/python analyze_pilot.py <pairs_csv> <checks_csv> <scores_prefix>"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P7, HOME

P = pd.read_csv(sys.argv[1], dtype={"PatientID": str}); Ck = pd.read_csv(sys.argv[2]); pre = sys.argv[3]
S = pd.read_csv(f"{pre}_scores.csv"); sc = json.load(open(f"{pre}_checks.json")); fr = json.load(open(f"{P7}/results/frozen.json"))
thr = fr["thresholds"]
W = S.pivot(index="aid", columns="member"); W.columns = [f"{a}_{b}" for a, b in W.columns]; W = W.join(P.set_index("aid"), how="inner")
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
# Brock-type: radiologist covariates, automatic long axis of each member replaces the size term (descriptive in the pilot)
sys.path.insert(0, f"{HOME}/paper_fm")
B = pd.read_csv(f"{HOME}/paper_fm/feats/nlst_brock.csv").set_index("aid")
brock = lambda d, b: 1 / (1 + np.exp(-(-6.7892 + 0.0287 * (b.age - 62) + 0.6011 * b.female + 0.2953 * b.emphysema
                                         - 5.3854 * ((np.maximum(d, 1.0) / 10) ** -0.5 - 1.58113883) + 0.3770 * b.partsolid - 0.1276 * b.nonsolid
                                         + 0.6581 * b.upper - 0.0824 * (b.n - 4) + 0.7729 * b.spic)))
Wb = W.join(B.drop(columns=["x"]), how="left"); hasb = Wb.matched.fillna(False).astype(bool).values
for m in ("orig", "alt"): W[f"brock_{m}"] = np.where(hasb, brock(Wb[f"seg_dl_{m}"].values, Wb), np.nan)

res = dict(n_pairs=int(len(W)), n_malignant=int((W.label == 1).sum()), n_benign=int((W.label == 0).sum()), n_patients=int(W.PatientID.nunique()),
           kernel_combos={k: int(v) for k, v in (W.k0 + "->" + W.k1).value_counts().items()},
           vendor={k: int(v) for k, v in W.man.value_counts().items()}, thresholds=thr)
ok = Ck[Ck.ok.astype(str) == "True"].copy()
# P1 per amendment 1: re-cut original equals the paper-1 block, or equals it after a single 1-voxel shift (float32 NIfTI geometry)
import numpy as _np
from common import BLK
def _p1(a):
    z = _np.load(f"{BLK}/{a}.npz")["orig"]; e = _np.load(f"{HOME}/nlst/blocks/image/{a}.npy")
    if _np.array_equal(z, e): return "equal"
    for s in [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)]:
        A = e[2 + s[0]:62 + s[0], 2 + s[1]:126 + s[1], 2 + s[2]:126 + s[2]]
        if _np.array_equal(A, z[2:62, 2:126, 2:126]): return "shift1"
    return "different"
ok["p1"] = ok.aid.map(_p1)
qc = (ok.ncc0 >= 0.80) & (ok.best_shift == "0/0/0")
res["checks"] = dict(P1_recut_equal_frac=float((ok.p1 == "equal").mean()), P1_equal_or_1voxel_shift_frac=float((ok.p1 != "different").mean()),
                     P1_n=int(len(ok)), crop_fail_alt_does_not_contain_nodule=int((Ck.ok.astype(str) != "True").sum()),
                     QC_excluded_misaligned=int((~qc).sum()), QC_excluded_series=int(ok.series[~qc].nunique()),
                     P2_ncc0_median=float(ok.ncc0.median()), P2_ncc0_min=float(ok.ncc0.min()),
                     P2_frac_ncc_ge_0p80_and_shift0=float(((ok.ncc0 >= 0.80) & (ok.best_shift == "0/0/0")).mean()),
                     alt_frame_of_reference_present=float((ok.alt_for.astype(str).str.len() > 5).mean()), **sc)
models = {}
for k in ("cnn", "fmcib", "ctfm"):
    po, pa = W[f"{k}_orig"].values, W[f"{k}_alt"].values; dl = lg(pa) - lg(po)
    flip = (po >= thr[k]) != (pa >= thr[k])
    models[k] = dict(flip_n=int(flip.sum()), flip_frac=float(flip.mean()), flip_frac_malignant=float(flip[W.label == 1].mean()),
                     flip_frac_benign=float(flip[W.label == 0].mean()), median_abs_dlogit=float(np.median(np.abs(dl))),
                     mean_dlogit_alt_minus_orig=float(dl.mean()), sens_orig=float((po[W.label == 1] >= thr[k]).mean()),
                     sens_alt=float((pa[W.label == 1] >= thr[k]).mean()))
do, da = W.seg_D_orig.values, W.seg_D_alt.values
fl = (do >= 6) != (da >= 6); f4 = W.seg_cat_orig.values != W.seg_cat_alt.values
models["lungrads_binary_6mm"] = dict(flip_n=int(fl.sum()), flip_frac=float(fl.mean()), flip_frac_malignant=float(fl[W.label == 1].mean()), flip_frac_benign=float(fl[W.label == 0].mean()))
models["lungrads_4cat"] = dict(flip_n=int(f4.sum()), flip_frac=float(f4.mean()))
models["seg_mean_diameter"] = dict(median_abs_diff_mm=float(np.median(np.abs(da - do))), mean_diff_alt_minus_orig_mm=float((da - do).mean()),
                                   loa_mm=[float((da - do).mean() - 1.96 * (da - do).std(ddof=1)), float((da - do).mean() + 1.96 * (da - do).std(ddof=1))])
bo, ba = W.brock_orig.values[hasb], W.brock_alt.values[hasb]
models["brock_type"] = dict(n=int(hasb.sum()), median_abs_dlogit=float(np.median(np.abs(lg(ba) - lg(bo)))), note="threshold set later on full-cohort originals; no flips in pilot")
# flips by direction of the annotated member (soft/sharp) for the CNN
sharp0 = (W.fam0 == "sharp").values; fc = (W.cnn_orig.values >= thr["cnn"]) != (W.cnn_alt.values >= thr["cnn"])
res["cnn_flip_by_annotated_family"] = {"sharp_annotated": [int(fc[sharp0].sum()), int(sharp0.sum())], "soft_annotated": [int(fc[~sharp0].sum()), int((~sharp0).sum())]}
res["cnn_flip_by_vendor"] = {v: [int(fc[(W.man == v).values].sum()), int((W.man == v).sum())] for v in W.man.unique()}
res["models"] = models
c = res["checks"]
# P2 as specified is reported; after amendment 1 misaligned pairs are excluded, so the pipeline gate uses P1 (with shift) and P3
pipe = c["P1_equal_or_1voxel_shift_frac"] >= 0.95 and c.get("P3_cnn_frac_lt_1e-3", 0) >= 0.95 and c.get("P3_fmcib_frac_lt_1e-3", 0) >= 0.95
sig = max(models["cnn"]["flip_frac"], models["fmcib"]["flip_frac"]) >= 0.03 or max(models["cnn"]["median_abs_dlogit"], models["fmcib"]["median_abs_dlogit"]) > 0.30
cond = models["lungrads_binary_6mm"]["flip_frac"] >= 0.03
res["pipeline_checks_pass"] = bool(pipe)
res["decision"] = ("FIX PIPELINE" if not pipe else "GO" if sig else "CONDITIONAL GO (ask user)" if cond else "NO-GO for kernel pairs -> thickness pilot")
json.dump(res, open(f"{P7}/results/pilot_gonogo.json", "w"), indent=1); print(json.dumps(res, indent=1))

"""Full primary analysis (protocol sections 7-8, Amendment 1). One script produces every number in results/full_primary.json.
Primary: D = F_CNN - F_LR (rule-out flip at the frozen 95%-sensitivity threshold minus binary Lung-RADS size flip at 6 mm),
patient-level bootstrap 95% CI (2000 resamples, seed 0), exact McNemar on discordant nodules, non-inferiority margin +2 pp.
usage: ~/paper_fm/venv/bin/python analyze_full.py <pairs_csv> <checks_csv> <scores_prefix> <out_json> [pilot_pairs_csv]"""
import os, sys, json
import numpy as np, pandas as pd
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P7, HOME, family

PAIRS, CHK, PRE, OUT = sys.argv[1:5]; PILOT = sys.argv[5] if len(sys.argv) > 5 else None
NB, SEED, MARGIN = 2000, 0, 0.02
P = pd.read_csv(PAIRS, dtype={"PatientID": str}); Ck = pd.read_csv(CHK); S = pd.read_csv(f"{PRE}_scores.csv")
sc = json.load(open(f"{PRE}_checks.json")); thr = dict(json.load(open(f"{P7}/results/frozen.json"))["thresholds"])
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))

# ---- cohort flow
Ck = Ck.drop_duplicates("aid", keep="last"); okc = Ck.ok.astype(str) == "True"
qc = okc & (Ck.ncc0 >= 0.80) & (Ck.best_shift == "0/0/0")
flow = dict(eligible_pairs=int(len(P)), cropped=int(Ck.aid.isin(P.aid).sum()), not_cropped=int((~P.aid.isin(Ck.aid)).sum()),
            excluded_alt_does_not_contain_nodule=int((~okc).sum()), excluded_misaligned_qc=int((okc & ~qc).sum()),
            excluded_misaligned_series=int(Ck.series[okc & ~qc].nunique()),
            alt_nonuniform_spacing_flagged_analysed=int(Ck.get("alt_dz_nonuniform", pd.Series(False, index=Ck.index)).astype(str).eq("True")[qc].sum()))
W = S.pivot(index="aid", columns="member"); W.columns = [f"{a}_{b}" for a, b in W.columns]
W = W.join(P.set_index("aid"), how="inner").reset_index()
W = W[W.aid.isin(Ck.aid[qc])].reset_index(drop=True)
flow.update(analysed=int(len(W)), analysed_malignant=int((W.label == 1).sum()), analysed_benign=int((W.label == 0).sum()),
            analysed_patients=int(W.PatientID.nunique()), analysed_patients_with_malignant=int(W.PatientID[W.label == 1].nunique()),
            kernel_combos={k: int(v) for k, v in (W.k0 + "->" + W.k1).value_counts().items()},
            vendor={k: int(v) for k, v in W.man.value_counts().items()})

# ---- soft/sharp members (every primary pair is soft vs sharp)
W["fam0"] = W.k0.map(family); W["fam1"] = W.k1.map(family)
sharp_is_orig = (W.fam0 == "sharp").values
def by_family(col):
    o, a = W[f"{col}_orig"].values, W[f"{col}_alt"].values
    return np.where(sharp_is_orig, a, o), np.where(sharp_is_orig, o, a)  # soft, sharp

# ---- Brock-type (radiologist covariates; automatic long axis per member); threshold by the same rule on the original members
B = pd.read_csv(f"{HOME}/paper_fm/feats/nlst_brock.csv").drop(columns=["x"]).set_index("aid")
Wb = W.join(B, on="aid"); hasb = Wb.matched.fillna(False).astype(bool).values
def brock(d, b):
    return 1 / (1 + np.exp(-(-6.7892 + 0.0287 * (b.age - 62) + 0.6011 * b.female + 0.2953 * b.emphysema
                              - 5.3854 * ((np.maximum(d, 1.0) / 10) ** -0.5 - 1.58113883) + 0.3770 * b.partsolid - 0.1276 * b.nonsolid
                              + 0.6581 * b.upper - 0.0824 * (b.n - 4) + 0.7729 * b.spic)))
for m in ("orig", "alt"): W[f"brock_{m}"] = np.where(hasb, brock(Wb[f"seg_dl_{m}"].values, Wb), np.nan)
yb = W.label.values[hasb]; thr["brock"] = float(np.quantile(W.brock_orig.values[hasb][yb == 1], 0.05))

# ---- decisions and flips
y = W.label.values; pid = W.PatientID.values
flip = {k: ((W[f"{k}_orig"].values >= thr[k]) != (W[f"{k}_alt"].values >= thr[k])) for k in ("cnn", "fmcib", "ctfm")}
flip["brock"] = np.where(hasb, (W.brock_orig.values >= thr["brock"]) != (W.brock_alt.values >= thr["brock"]), False)
flip["lr6"] = (W.seg_D_orig.values >= 6) != (W.seg_D_alt.values >= 6)
flip["lr4cat"] = W.seg_cat_orig.values != W.seg_cat_alt.values
up = np.unique(pid); ix = {u: np.where(pid == u)[0] for u in up}; rng = np.random.RandomState(SEED)
BIDX = [np.concatenate([ix[u] for u in rng.choice(up, len(up))]) for _ in range(NB)]
ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]

def rate(f, sel=None):
    sel = np.ones(len(f), bool) if sel is None else sel
    bs = [f[b][sel[b]].mean() for b in BIDX if sel[b].any()]
    return dict(n=int(f[sel].sum()), N=int(sel.sum()), rate=float(f[sel].mean()), ci95=ci(bs))

def diff(fa, fb, sel=None):
    sel = np.ones(len(fa), bool) if sel is None else sel
    a, b = fa[sel], fb[sel]; d = a.mean() - b.mean()
    bs = np.array([fa[i][sel[i]].mean() - fb[i][sel[i]].mean() for i in BIDX])
    n10, n01 = int((a & ~b).sum()), int((~a & b).sum())
    p = binomtest(n10, n10 + n01, 0.5).pvalue if n10 + n01 else 1.0
    lo, hi = ci(bs)
    concl = ("AI less reproducible (lower bound > 0)" if lo > 0 else "AI more reproducible (upper bound < 0)" if hi < 0 else
             "no significant difference")
    return dict(D=float(d), ci95=[lo, hi], mcnemar_discordant_ai_only=n10, mcnemar_discordant_size_only=n01, mcnemar_exact_p=float(p),
                noninferior_margin_2pp=bool(hi < MARGIN), equivalence_within_2pp=bool(lo > -MARGIN and hi < MARGIN), direction=concl)

res = dict(protocol="Protocol_v1 + Amendment 1", n_bootstrap=NB, seed=SEED, margin_pp=2.0, thresholds=thr, flow=flow, pipeline_checks=sc)
res["primary"] = dict(F_CNN=rate(flip["cnn"]), F_LR6=rate(flip["lr6"]), **diff(flip["cnn"], flip["lr6"]))
sec = {}
for k in ("fmcib", "ctfm", "brock"):
    sel = hasb if k == "brock" else None
    sec[k] = dict(F=rate(flip[k], sel), F_LR6_same_nodules=rate(flip["lr6"], sel), **diff(flip[k], flip["lr6"], sel))
ps = sorted(sec, key=lambda k: sec[k]["mcnemar_exact_p"]); m = len(ps); run = 0
for i, k in enumerate(ps): run = max(run, min(1, (m - i) * sec[k]["mcnemar_exact_p"])); sec[k]["holm_p"] = float(run)
res["secondary_models_vs_LR6"] = sec
res["lungrads_4cat_flip"] = rate(flip["lr4cat"])
res["cnn_vs_lr4cat"] = diff(flip["cnn"], flip["lr4cat"])

# ---- continuous agreement
def icc21(a, b):
    X = np.c_[a, b]; n, k = X.shape; gm = X.mean()
    msr = k * ((X.mean(1) - gm) ** 2).sum() / (n - 1); msc = n * ((X.mean(0) - gm) ** 2).sum() / (k - 1)
    mse = ((X - X.mean(1, keepdims=True) - X.mean(0, keepdims=True) + gm) ** 2).sum() / ((n - 1) * (k - 1))
    return float((msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n))
agree = {}
for k in ("cnn", "fmcib", "ctfm", "brock"):
    so, sh = by_family(k); sel = ~np.isnan(so); a, b = lg(so[sel]), lg(sh[sel]); d = b - a
    agree[k] = dict(n=int(sel.sum()), median_abs_dlogit=float(np.median(np.abs(d))), mean_dlogit_sharp_minus_soft=float(d.mean()),
                    loa=[float(d.mean() - 1.96 * d.std(ddof=1)), float(d.mean() + 1.96 * d.std(ddof=1))], icc21_logit=icc21(a, b))
so, sh = by_family("seg_D"); d = sh - so
agree["seg_mean_diameter_mm"] = dict(median_abs_diff=float(np.median(np.abs(d))), mean_diff_sharp_minus_soft=float(d.mean()),
                                    loa=[float(d.mean() - 1.96 * d.std(ddof=1)), float(d.mean() + 1.96 * d.std(ddof=1))], icc21=icc21(so, sh))
res["agreement"] = agree

# ---- discrimination, operating point and calibration by kernel family (label/source confound caveat)
disc = {}
for k in ("cnn", "fmcib", "ctfm", "brock"):
    so, sh = by_family(k); sel = ~np.isnan(so); ys = y[sel]
    a1, a2 = roc_auc_score(ys, so[sel]), roc_auc_score(ys, sh[sel])
    bs = []
    for b in BIDX:
        bb = b[sel[b]]
        if len(np.unique(y[bb])) == 2: bs.append(roc_auc_score(y[bb], sh[bb]) - roc_auc_score(y[bb], so[bb]))
    cal = {}
    for nm, v in (("soft", so[sel]), ("sharp", sh[sel])):
        lr = LogisticRegression(C=1e6, max_iter=1000).fit(lg(v)[:, None], ys)
        cal[nm] = dict(slope=float(lr.coef_[0, 0]), intercept=float(lr.intercept_[0]))
    t = thr[k]
    disc[k] = dict(auc_soft=float(a1), auc_sharp=float(a2), dauc_sharp_minus_soft=float(a2 - a1), dauc_ci95=ci(bs),
                   sens_soft=float((so[sel][ys == 1] >= t).mean()), sens_sharp=float((sh[sel][ys == 1] >= t).mean()),
                   miss_rate_soft=float((so[sel][ys == 1] < t).mean()), miss_rate_sharp=float((sh[sel][ys == 1] < t).mean()),
                   spec_soft=float((so[sel][ys == 0] < t).mean()), spec_sharp=float((sh[sel][ys == 0] < t).mean()), calibration=cal)
so, sh = by_family("seg_D")
disc["lr6"] = dict(sens_soft=float((so[y == 1] >= 6).mean()), sens_sharp=float((sh[y == 1] >= 6).mean()),
                   spec_soft=float((so[y == 0] < 6).mean()), spec_sharp=float((sh[y == 0] < 6).mean()))
res["discrimination_by_family"] = disc

# ---- strata
def strata(col_values):
    out = {}
    for v in pd.unique(col_values):
        sel = np.asarray(col_values == v)
        out[str(v)] = dict(N=int(sel.sum()), **{k: int(flip[k][sel].sum()) for k in ("cnn", "fmcib", "ctfm", "lr6", "lr4cat")})
    return out
dist = np.abs(lg(W.cnn_orig.values) - lg(thr["cnn"]))
cat_names = np.array(["2 (<6 mm)", "3 (6-<8)", "4A (8-<15)", "4B (>=15)"])
res["flips_by"] = dict(vendor=strata(W.man.values), kernel_combo=strata((W.k0 + "->" + W.k1).values),
                       annotated_member_family=strata(W.fam0.values), label=strata(np.where(y == 1, "malignant", "benign")),
                       size_category_original=strata(cat_names[W.seg_cat_orig.values.astype(int)]),
                       cnn_logit_distance_from_threshold=strata(np.where(dist > 1, ">1", "<=1")),
                       source=strata(W.source.values))
res["cnn_flip_far_from_threshold"] = rate(flip["cnn"], dist > 1)
res["cnn_flip_direction"] = dict(ruled_out_on_sharp_only=int(((by_family("cnn")[1] < thr["cnn"]) & (by_family("cnn")[0] >= thr["cnn"])).sum()),
                                 ruled_out_on_soft_only=int(((by_family("cnn")[0] < thr["cnn"]) & (by_family("cnn")[1] >= thr["cnn"])).sum()))
res["cnn_flip_label"] = dict(malignant=rate(flip["cnn"], y == 1), benign=rate(flip["cnn"], y == 0))
res["lr6_flip_label"] = dict(malignant=rate(flip["lr6"], y == 1), benign=rate(flip["lr6"], y == 0))

# ---- sensitivity analyses of the primary contrast
sens = {}
if PILOT:
    pil = set(pd.read_csv(PILOT).aid); sel = ~W.aid.isin(pil).values
    sens["excluding_pilot_nodules"] = dict(N=int(sel.sum()), **diff(flip["cnn"], flip["lr6"], sel))
if "alt_dz_nonuniform" in Ck:
    bad = set(Ck.aid[Ck.alt_dz_nonuniform.astype(str) == "True"]); sel = ~W.aid.isin(bad).values
    sens["excluding_alt_nonuniform_spacing"] = dict(N=int(sel.sum()), **diff(flip["cnn"], flip["lr6"], sel))
sens["one_nodule_per_patient_random"] = None
rs = np.random.RandomState(1); one = np.zeros(len(W), bool)
for u in up: one[rs.choice(ix[u])] = True
f1a, f1b = flip["cnn"][one], flip["lr6"][one]; n10, n01 = int((f1a & ~f1b).sum()), int((~f1a & f1b).sum())
sens["one_nodule_per_patient_random"] = dict(N=int(one.sum()), D=float(f1a.mean() - f1b.mean()), mcnemar_discordant_ai_only=n10,
                                             mcnemar_discordant_size_only=n01, mcnemar_exact_p=float(binomtest(n10, n10 + n01, 0.5).pvalue) if n10 + n01 else 1.0)
res["sensitivity_analyses"] = sens
json.dump(res, open(OUT, "w"), indent=1)
pr = res["primary"]
print(f"N={len(W)} F_CNN={pr['F_CNN']['rate']:.4f} F_LR6={pr['F_LR6']['rate']:.4f} D={pr['D']:.4f} CI={pr['ci95']} p={pr['mcnemar_exact_p']:.3g} NI={pr['noninferior_margin_2pp']}")

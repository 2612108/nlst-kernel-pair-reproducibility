"""Secondary analyses (protocol section 7, items 4-6, cohorts 3.2-3.3). Thresholds, QC rule and margins unchanged (results/frozen.json,
Amendment 1). Patient-level bootstrap (2000, seed 0) for every CI, exact McNemar on discordant nodules. Every number goes to JSON.
  extra     primary cohort (1,318 pairs, existing scores): flip rates with CIs by vendor and unordered kernel pair (H4), D by vendor,
            kernel-conditional (Mondrian) conformal rule-out miss rate at alpha = 5% by kernel family (item 6)
  thickness same-kernel, different-thickness pairs (3.3): same endpoints as the primary, members = thinner vs thicker (descriptive)
  luna25    LUNA25 kernel pairs scored out-of-fold (3.2): CNN (OOF, 3 seeds) vs Lung-RADS size, agreement, AUC by kernel family
usage: ~/paper_fm/venv/bin/python analyze_secondary.py extra|thickness|luna25"""
import os, sys, json
import numpy as np, pandas as pd
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P7, DATA, HOME, family

NB, SEED, MARGIN, ALPHA = 2000, 0, 0.02, 0.05
THR = dict(json.load(open(f"{P7}/results/frozen.json"))["thresholds"])
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) else [None, None]


class Boot:
    def __init__(self, pid):
        up = np.unique(pid); ix = {u: np.where(pid == u)[0] for u in up}; rng = np.random.RandomState(SEED)
        self.B = [np.concatenate([ix[u] for u in rng.choice(up, len(up))]) for _ in range(NB)]; self.n = len(pid)

    def rate(self, f, sel=None):
        sel = np.ones(self.n, bool) if sel is None else sel
        if not sel.any(): return dict(n=0, N=0, rate=None, ci95=[None, None])
        return dict(n=int(f[sel].sum()), N=int(sel.sum()), rate=float(f[sel].mean()), ci95=ci([f[b][sel[b]].mean() for b in self.B if sel[b].any()]))

    def diff(self, fa, fb, sel=None):
        sel = np.ones(self.n, bool) if sel is None else sel
        a, b = fa[sel], fb[sel]; n10, n01 = int((a & ~b).sum()), int((~a & b).sum())
        lo, hi = ci([fa[i][sel[i]].mean() - fb[i][sel[i]].mean() for i in self.B if sel[i].any()])
        return dict(N=int(sel.sum()), D=float(a.mean() - b.mean()), ci95=[lo, hi], mcnemar_discordant_ai_only=n10, mcnemar_discordant_size_only=n01,
                    mcnemar_exact_p=float(binomtest(n10, n10 + n01, 0.5).pvalue) if n10 + n01 else 1.0,
                    noninferior_margin_2pp=bool(hi < MARGIN), equivalence_within_2pp=bool(lo > -MARGIN and hi < MARGIN),
                    direction="AI less reproducible (lower bound > 0)" if lo > 0 else "AI more reproducible (upper bound < 0)" if hi < 0 else "no significant difference")

    def dauc(self, y, s1, s2):
        bs = [roc_auc_score(y[b], s2[b]) - roc_auc_score(y[b], s1[b]) for b in self.B if len(np.unique(y[b])) == 2]
        return dict(auc_1=float(roc_auc_score(y, s1)), auc_2=float(roc_auc_score(y, s2)), dauc_2_minus_1=float(roc_auc_score(y, s2) - roc_auc_score(y, s1)), ci95=ci(bs))


def icc21(a, b):
    X = np.c_[a, b]; n, k = X.shape; gm = X.mean()
    msr = k * ((X.mean(1) - gm) ** 2).sum() / (n - 1); msc = n * ((X.mean(0) - gm) ** 2).sum() / (k - 1)
    mse = ((X - X.mean(1, keepdims=True) - X.mean(0, keepdims=True) + gm) ** 2).sum() / ((n - 1) * (k - 1))
    return float((msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n))


def agree(a, b, logit=True):
    a, b = (lg(a), lg(b)) if logit else (a, b); d = b - a
    return dict(n=int(len(d)), median_abs_diff=float(np.median(np.abs(d))), mean_diff_2_minus_1=float(d.mean()),
                loa=[float(d.mean() - 1.96 * d.std(ddof=1)), float(d.mean() + 1.96 * d.std(ddof=1))], icc21=icc21(a, b))


def load_primary():
    """Primary analysed set, rebuilt exactly as analyze_full.py (scores, pairs, Amendment-1 QC)."""
    P = pd.read_csv(f"{DATA}/pairs_primary.csv", dtype={"PatientID": str}); S = pd.read_csv(f"{DATA}/full_scores.csv")
    Ck = pd.read_csv(f"{DATA}/full_checks.csv").drop_duplicates("aid", keep="last")
    qc = (Ck.ok.astype(str) == "True") & (Ck.ncc0 >= 0.80) & (Ck.best_shift == "0/0/0")
    W = S.pivot(index="aid", columns="member"); W.columns = [f"{a}_{b}" for a, b in W.columns]
    W = W.join(P.set_index("aid"), how="inner").reset_index()
    return W[W.aid.isin(Ck.aid[qc])].reset_index(drop=True)


def flips(W, models):
    f = {k: (W[f"{k}_orig"].values >= THR[k]) != (W[f"{k}_alt"].values >= THR[k]) for k in models}
    f["lr6"] = (W.seg_D_orig.values >= 6) != (W.seg_D_alt.values >= 6); f["lr4cat"] = W.seg_cat_orig.values != W.seg_cat_alt.values
    return f


def conformal_q(s, alpha=ALPHA):
    """Lower-tail split-conformal threshold: rule out if score < q; P(miss) <= alpha for an exchangeable malignant nodule."""
    s = np.sort(s); k = int(np.floor(alpha * (len(s) + 1)))
    return s[k - 1] if k >= 1 else -np.inf


def extra():
    W = load_primary(); y = W.label.values; pid = W.PatientID.values; bt = Boot(pid); f = flips(W, ("cnn", "fmcib", "ctfm"))
    out = dict(N=int(len(W)), thresholds=THR)
    # H4: flip rates with CIs by vendor and by unordered kernel pair; D (CNN - LR6) within each vendor
    pair = np.array(["/".join(sorted([a, b])) for a, b in zip(W.k0, W.k1)])
    byv, byk = {}, {}
    for v in sorted(W.man.unique()):
        s = W.man.values == v
        byv[v] = dict(cnn=bt.rate(f["cnn"], s), lr6=bt.rate(f["lr6"], s), fmcib=bt.rate(f["fmcib"], s), ctfm=bt.rate(f["ctfm"], s),
                      D_cnn_minus_lr6=bt.diff(f["cnn"], f["lr6"], s) if s.sum() >= 100 else None)
    for k in pd.Series(pair).value_counts().index:
        s = pair == k
        if s.sum() >= 30: byk[k] = dict(cnn=bt.rate(f["cnn"], s), lr6=bt.rate(f["lr6"], s))
    out["flip_by_vendor"] = byv; out["flip_by_kernel_pair_n>=30"] = byk
    # vendor heterogeneity of CNN flips (descriptive): chi-square over vendors with N >= 100
    from scipy.stats import chi2_contingency
    tab = [[int(f["cnn"][W.man.values == v].sum()), int((~f["cnn"][W.man.values == v]).sum())] for v in byv if byv[v]["cnn"]["N"] >= 100]
    out["cnn_flip_vendor_chi2_p"] = float(chi2_contingency(tab)[1])
    # item 6: Mondrian conformal by kernel family, patient-level 5-fold cross-fit inside the paired cohort
    fam0 = W.k0.map(family).values; sharp_orig = fam0 == "sharp"
    sc = {}
    for k in ("cnn", "fmcib", "ctfm"):
        o, a = W[f"{k}_orig"].values, W[f"{k}_alt"].values
        sc[k] = dict(soft=np.where(sharp_orig, a, o), sharp=np.where(sharp_orig, o, a))
    up = np.unique(pid); rng = np.random.RandomState(SEED); rng.shuffle(up); fold = dict(zip(up, np.arange(len(up)) % 5))
    fo = np.array([fold[p] for p in pid]); conf = {}
    for k in ("cnn", "fmcib", "ctfm"):
        thr_m = {fam: np.zeros(len(W)) for fam in ("soft", "sharp")}; thr_p = np.zeros(len(W)); qs = []
        for j in range(5):
            tr, te = (fo != j) & (y == 1), fo == j
            q = {fam: conformal_q(sc[k][fam][tr]) for fam in ("soft", "sharp")}
            qp = conformal_q(np.r_[sc[k]["soft"][tr], sc[k]["sharp"][tr]]); qs.append(dict(fold=j, **{f: float(v) for f, v in q.items()}, pooled=float(qp)))
            for fam in ("soft", "sharp"): thr_m[fam][te] = q[fam]
            thr_p[te] = qp
        res = dict(per_fold_thresholds=qs)
        for scheme, T in (("frozen_global", {fam: np.full(len(W), THR[k]) for fam in ("soft", "sharp")}),
                          ("pooled_conformal", {fam: thr_p for fam in ("soft", "sharp")}), ("mondrian_by_family", thr_m)):
            r = {}
            for fam in ("soft", "sharp"):
                miss = sc[k][fam] < T[fam]
                r[fam] = dict(miss_rate=bt.rate(miss, y == 1), spec=bt.rate(miss, y == 0))
            dec_soft, dec_sharp = sc[k]["soft"] >= T["soft"], sc[k]["sharp"] >= T["sharp"]
            r["flip"] = bt.rate(dec_soft != dec_sharp); res[scheme] = r
        conf[k] = res
    out["mondrian_conformal_alpha_0.05"] = conf
    return out


def thickness():
    P = pd.read_csv(f"{DATA}/pairs_thickness.csv", dtype={"PatientID": str}); S = pd.read_csv(f"{DATA}/thk_scores.csv")
    Ck = pd.read_csv(f"{DATA}/thk_checks.csv").drop_duplicates("aid", keep="last"); okc = Ck.ok.astype(str) == "True"
    qc = okc & (Ck.ncc0 >= 0.80) & (Ck.best_shift == "0/0/0")
    W = S.pivot(index="aid", columns="member"); W.columns = [f"{a}_{b}" for a, b in W.columns]
    W = W.join(P.set_index("aid"), how="inner").reset_index(); W = W[W.aid.isin(Ck.aid[qc])].reset_index(drop=True)
    sc = json.load(open(f"{DATA}/thk_checks.json"))
    flow = dict(eligible_pairs=int(len(P)), cropped=int(Ck.aid.isin(P.aid).sum()), excluded_alt_does_not_contain_nodule=int((~okc).sum()),
                excluded_misaligned_qc=int((okc & ~qc).sum()), analysed=int(len(W)), malignant=int((W.label == 1).sum()),
                patients=int(W.PatientID.nunique()), thickness_combos_mm={k: int(v) for k, v in (W.t0.astype(str) + "->" + W.t1.astype(str)).value_counts().items()},
                kernels={k: int(v) for k, v in W.k0.value_counts().items()}, vendor={k: int(v) for k, v in W.man.value_counts().items()})
    y = W.label.values; bt = Boot(W.PatientID.values); f = flips(W, ("cnn", "fmcib", "ctfm"))
    thin_orig = W.t0.astype(float).values < W.t1.astype(float).values
    mem = lambda c: (np.where(thin_orig, W[f"{c}_orig"], W[f"{c}_alt"]), np.where(thin_orig, W[f"{c}_alt"], W[f"{c}_orig"]))  # thin, thick
    out = dict(protocol="3.3 thickness substudy (descriptive)", flow=flow, pipeline_checks=sc, thresholds=THR,
               primary_contrast=dict(F_CNN=bt.rate(f["cnn"]), F_LR6=bt.rate(f["lr6"]), **bt.diff(f["cnn"], f["lr6"])),
               models_vs_LR6={k: dict(F=bt.rate(f[k]), **bt.diff(f[k], f["lr6"])) for k in ("fmcib", "ctfm")},
               lungrads_4cat_flip=bt.rate(f["lr4cat"]), cnn_flip_label=dict(malignant=bt.rate(f["cnn"], y == 1), benign=bt.rate(f["cnn"], y == 0)),
               agreement_thick_minus_thin={k: agree(*mem(k)) for k in ("cnn", "fmcib", "ctfm")},
               seg_mean_diameter_thick_minus_thin=agree(*mem("seg_D"), logit=False),
               auc_thin_vs_thick={k: dict(**bt.dauc(y, *mem(k)), sens_thin=float((mem(k)[0][y == 1] >= THR[k]).mean()), sens_thick=float((mem(k)[1][y == 1] >= THR[k]).mean()))
                                  for k in ("cnn", "fmcib", "ctfm")},
               flip_by_vendor={v: dict(cnn=bt.rate(f["cnn"], W.man.values == v), lr6=bt.rate(f["lr6"], W.man.values == v)) for v in W.man.unique()})
    return out


def luna25():
    P = pd.read_csv(f"{DATA}/pairs_luna25.csv", dtype={"PatientID": str}); S = pd.read_csv(f"{DATA}/luna25_scores.csv")
    Ck = pd.read_csv(f"{DATA}/luna25_checks.csv").drop_duplicates("aid", keep="last"); okc = Ck.ok.astype(str) == "True"
    qc = okc & (Ck.ncc0 >= 0.80) & (Ck.best_shift == "0/0/0")
    W = S.merge(P.drop(columns=["fold"]), on="aid"); W = W[W.aid.isin(Ck.aid[qc])].reset_index(drop=True)
    flow = dict(eligible_pairs=int(len(P)), cropped=int(Ck.aid.isin(P.aid).sum()), not_cropped=int((~P.aid.isin(Ck.aid)).sum()),
                excluded_alt_does_not_contain_nodule=int((~okc).sum()), excluded_misaligned_qc=int((okc & ~qc).sum()),
                analysed=int(len(W)), malignant=int((W.label == 1).sum()), patients=int(W.PatientID.nunique()),
                kernel_combos={k: int(v) for k, v in (W.k0 + "->" + W.k1).value_counts().items()}, vendor={k: int(v) for k, v in W.man.value_counts().items()})
    y = W.label.values; bt = Boot(W.PatientID.values); f = flips(W, ("cnn",))
    sharp_orig = W.k0.map(family).values == "sharp"
    mem = lambda c: (np.where(sharp_orig, W[f"{c}_alt"], W[f"{c}_orig"]), np.where(sharp_orig, W[f"{c}_orig"], W[f"{c}_alt"]))  # soft, sharp
    dist = np.abs(lg(W.cnn_orig.values) - lg(THR["cnn"]))
    out = dict(protocol="3.2 LUNA25 kernel pairs, out-of-fold CNN (fold model that did not train on the nodule, mean of 3 seeds)", flow=flow,
               pipeline_checks=json.load(open(f"{DATA}/luna25_checks.json")), threshold_cnn=THR["cnn"],
               primary_contrast=dict(F_CNN=bt.rate(f["cnn"]), F_LR6=bt.rate(f["lr6"]), **bt.diff(f["cnn"], f["lr6"])),
               lungrads_4cat_flip=bt.rate(f["lr4cat"]), cnn_vs_lr4cat=bt.diff(f["cnn"], f["lr4cat"]),
               cnn_flip_label=dict(malignant=bt.rate(f["cnn"], y == 1), benign=bt.rate(f["cnn"], y == 0)),
               cnn_flip_far_from_threshold=bt.rate(f["cnn"], dist > 1),
               agreement_sharp_minus_soft=dict(cnn=agree(*mem("cnn")), seg_mean_diameter_mm=agree(*mem("seg_D"), logit=False)),
               auc_soft_vs_sharp=dict(**bt.dauc(y, *mem("cnn")), sens_soft=float((mem("cnn")[0][y == 1] >= THR["cnn"]).mean()),
                                      sens_sharp=float((mem("cnn")[1][y == 1] >= THR["cnn"]).mean())),
               flip_by_vendor={v: dict(cnn=bt.rate(f["cnn"], W.man.values == v), lr6=bt.rate(f["lr6"], W.man.values == v)) for v in sorted(W.man.unique())},
               flip_per_seed={t: bt.rate((W[f"cnn_{t}_orig"].values >= THR["cnn"]) != (W[f"cnn_{t}_alt"].values >= THR["cnn"])) for t in ("cvck", "cv_s1", "cv_s2")})
    return out


if __name__ == "__main__":
    what = sys.argv[1]
    res = dict(extra=extra, thickness=thickness, luna25=luna25)[what]()
    res["protocol_ref"] = "Protocol_v1 + Amendment 1; thresholds results/frozen.json unchanged"
    json.dump(res, open(f"{P7}/results/secondary_{'primary_extra' if what == 'extra' else what}.json", "w"), indent=1)
    pc = res.get("primary_contrast")
    print(what, "done" + (f": N={pc['N']} F_CNN={pc['F_CNN']['rate']:.4f} F_LR6={pc['F_LR6']['rate']:.4f} D={pc['D']:+.4f} CI={pc['ci95']}" if pc else ""))

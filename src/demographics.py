"""Cohort characteristics for the manuscript (Table 1): participants, age, sex, smoking, nodules, malignant nodules, automatic mean
diameter of the original member, slice thickness, vendors and kernel families, for the three analysed paired cohorts
(primary kernel pairs, LUNA25 kernel pairs, thickness pairs). Same analysed sets as analyze_full.py / analyze_secondary.py.
Aggregates only -> results/demographics.json (no per-participant rows).
usage: ~/paper_fm/venv/bin/python src/demographics.py"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P7, DATA, HOME, family
from analyze_secondary import load_primary

PR = pd.read_csv(f"{HOME}/nlst/clinical/nlst_prsn.csv", low_memory=False); PR["pid"] = PR.pid.astype(str)


def qc_set(pairs, scores, checks, pivot):
    P = pd.read_csv(f"{DATA}/{pairs}", dtype={"PatientID": str}); S = pd.read_csv(f"{DATA}/{scores}")
    Ck = pd.read_csv(f"{DATA}/{checks}").drop_duplicates("aid", keep="last")
    qc = (Ck.ok.astype(str) == "True") & (Ck.ncc0 >= 0.80) & (Ck.best_shift == "0/0/0")
    if pivot:
        W = S.pivot(index="aid", columns="member"); W.columns = [f"{a}_{b}" for a, b in W.columns]
        W = W.join(P.set_index("aid"), how="inner").reset_index()
    else:
        W = S.merge(P.drop(columns=["fold"]), on="aid")
    return W[W.aid.isin(Ck.aid[qc])].reset_index(drop=True)


def describe(W):
    pids = W.PatientID.astype(str).unique(); q = PR[PR.pid.isin(set(pids))]
    iqr = lambda a: dict(median=float(np.median(a)), q1=float(np.percentile(a, 25)), q3=float(np.percentile(a, 75)))
    npp = W.PatientID.value_counts().values
    smk = q.cigsmok.value_counts().to_dict()
    y = W.label.values.astype(int)
    thk = pd.concat([W.t0.astype(float), W.t1.astype(float)])
    return dict(participants=int(len(pids)), participants_found_in_nlst_table=int(len(q)),
                age_mean=float(q.age.mean()), age_sd=float(q.age.std()), men=int((q.gender == 1).sum()), women=int((q.gender == 2).sum()),
                current_smokers=int(smk.get(1, 0)), former_smokers=int(smk.get(0, 0)),
                participants_with_malignant_nodule=int(W[W.label == 1].PatientID.nunique()),
                nodules=int(len(W)), malignant=int(y.sum()), benign=int((y == 0).sum()),
                nodules_per_participant=iqr(npp),
                diameter_orig_mm_benign=iqr(W.seg_D_orig.values[y == 0]), diameter_orig_mm_malignant=iqr(W.seg_D_orig.values[y == 1]),
                slice_thickness_mm=iqr(thk.values), vendor={k: int(v) for k, v in W.man.value_counts().items()},
                annotated_member_family={k: int(v) for k, v in W.k0.map(family).value_counts().items()})


if __name__ == "__main__":
    out = dict(note="analysed sets after Amendment-1 QC; age/sex/smoking from the NLST participant table (cigsmok 1 = current)",
               primary=describe(load_primary()),
               luna25=describe(qc_set("pairs_luna25.csv", "luna25_scores.csv", "luna25_checks.csv", pivot=False)),
               thickness=describe(qc_set("pairs_thickness.csv", "thk_scores.csv", "thk_checks.csv", pivot=True)))
    json.dump(out, open(f"{P7}/results/demographics.json", "w"), indent=1)
    for k in ("primary", "luna25", "thickness"):
        d = out[k]; print(k, d["participants"], d["participants_found_in_nlst_table"], f"{d['age_mean']:.1f}±{d['age_sd']:.1f}", d["men"], d["women"], d["nodules"], d["malignant"])

"""Final pre-submission CPU analyses (01/12/2026), existing scores only; descriptive. Writes results/review_extra4.json (aggregate only).
  1 Lung-RADS size-category transitions between the soft and the sharp member (segmenter mean diameter; 2 <6, 3 6-<8, 4A 8-<15, 4B >=15 mm):
    transition matrix, changes by pair of categories, by label, and the subset that changes management (2 vs 3/4A/4B, 3 vs 4A/4B, 4A vs 4B)
  2 characteristics of the pairs excluded by the alignment check (Amendment 1) against the analysed pairs (image-only QC; no scores exist
    for excluded pairs)
usage: ~/paper_fm/venv/bin/python src/review_extra4.py"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P7, DATA, family
from analyze_secondary import Boot, load_primary

FR = json.load(open(f"{P7}/results/frozen.json"))["thresholds"]
W = load_primary(); y = W.label.values.astype(int); bt = Boot(W.PatientID.values)
sharp_orig = (W.k0.map(family) == "sharp").values
cs = np.where(sharp_orig, W.seg_cat_alt.values, W.seg_cat_orig.values).astype(int)   # soft member
ch = np.where(sharp_orig, W.seg_cat_orig.values, W.seg_cat_alt.values).astype(int)   # sharp member
names = ["2", "3", "4A", "4B"]
M = np.zeros((4, 4), int)
for a, b in zip(cs, ch): M[a, b] += 1
chg = cs != ch
fc = (W.cnn_orig.values >= FR["cnn"]) != (W.cnn_alt.values >= FR["cnn"])
out = dict(note="descriptive, final pre-submission pass; not prespecified",
           matrix_soft_rows_sharp_cols=dict(categories=names, counts=M.tolist()),
           any_change=bt.rate(chg), any_change_malignant=bt.rate(chg, y == 1), any_change_benign=bt.rate(chg, y == 0),
           by_pair={f"{names[min(a, b)]}<->{names[max(a, b)]}": int(((np.minimum(cs, ch) == min(a, b)) & (np.maximum(cs, ch) == max(a, b))).sum())
                    for a in range(4) for b in range(a + 1, 4)},
           jump_two_or_more=int((np.abs(cs - ch) >= 2).sum()),
           upstaged_on_sharp=int((ch > cs).sum()), downstaged_on_sharp=int((ch < cs).sum()),
           cnn_flip_and_category_change=int((fc & chg).sum()), cnn_flip_total=int(fc.sum()))
# management-relevant boundary 2 vs >=3 equals the 6-mm rule; 3 vs >=4A (8 mm) and 4A vs 4B (15 mm)
for nm, cut in (("2_vs_3plus", 1), ("3_vs_4Aplus", 2), ("4A_vs_4B", 3)):
    f = (cs >= cut) != (ch >= cut); out[f"boundary_{nm}"] = bt.rate(f)

# ---- excluded (misaligned) vs analysed pairs
P = pd.read_csv(f"{DATA}/pairs_primary.csv", dtype={"PatientID": str}); Ck = pd.read_csv(f"{DATA}/full_checks.csv").drop_duplicates("aid", keep="last")
okc = Ck.ok.astype(str) == "True"; qc = okc & (Ck.ncc0 >= 0.80) & (Ck.best_shift == "0/0/0")
grp = {"analysed": set(Ck.aid[qc]), "excluded_misaligned": set(Ck.aid[okc & ~qc]), "excluded_no_coverage": set(Ck.aid[~okc])}
C = Ck.set_index("aid")
def desc(ids):
    g = P[P.aid.isin(ids)]; c = C.loc[list(ids)]
    nonuni = c.alt_dz_nonuniform.astype(str).eq("True") if "alt_dz_nonuniform" in c else pd.Series(False, index=c.index)
    return dict(nodules=int(len(g)), participants=int(g.PatientID.nunique()), series=int(g.series.nunique()), malignant=int((g.label == 1).sum()),
                malignant_pct=float((g.label == 1).mean()), vendor={k: int(v) for k, v in g.man.value_counts().items()},
                slice_thickness_median=float(g.t0.median()), slice_thickness_iqr=[float(g.t0.quantile(.25)), float(g.t0.quantile(.75))],
                annotation_diameter_median=float(g.diam_mm.median()), annotation_diameter_iqr=[float(g.diam_mm.quantile(.25)), float(g.diam_mm.quantile(.75))],
                annotated_sharp=int((g.fam0 == "sharp").sum()),
                ncc0_median=float(pd.to_numeric(c.ncc0, errors="coerce").median()) if "ncc0" in c else None,
                alt_nonuniform_spacing=int(nonuni.sum()))
out["exclusion_characteristics"] = {k: desc(v) for k, v in grp.items()}
json.dump(out, open(f"{P7}/results/review_extra4.json", "w"), indent=1)
print(json.dumps(out, indent=1))

"""Secondary cohort (protocol 3.2): LUNA25 nodule-scans with a same-acquisition, different-kernel reconstruction in IDC.
Same pair rule as build_pairs.py (same study, axial 'OPA', same vendor, same slice thickness, same kVp and mA, different kernel;
one alternate per series: same FOV first, then opposite kernel family, then lowest UID). Adds the paper-1 CV fold of each
participant (fm_pilot.folds, patient-level, seed 42) so that every nodule is later scored only by the fold models that did not
train on it. Writes data/pairs_luna25.csv (git-ignored) and adds aggregate counts to results/cohort_counts.json.
Run with ~/nlst/venv/bin/python."""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import DATA, P7, HOME, parse_desc, family

L = pd.read_csv(f"{HOME}/paper_pathology/data/luna25/LUNA25_Public_Training_Development_Data.csv", dtype={"PatientID": str})
pats = np.array(sorted(set(L.PatientID))); rng = np.random.RandomState(42); rng.shuffle(pats)
fold_of = {p: i % 5 for i, p in enumerate(pats)}  # = fm_pilot.folds / cv_luna25.py (same sorted str ids, same seed)
L["fold"] = L.PatientID.map(fold_of)
from idc_index import IDCClient
c = IDCClient()
ser = tuple(L.SeriesInstanceUID.unique())
own = c.sql_query(f"select SeriesInstanceUID, StudyInstanceUID, SeriesDescription from index where collection_id='nlst' and SeriesInstanceUID in {ser}")
st = tuple(own.StudyInstanceUID.unique())
ct = c.sql_query(f"select PatientID, StudyInstanceUID, SeriesInstanceUID, SeriesDescription, instanceCount, series_size_MB from index "
                 f"where collection_id='nlst' and Modality='CT' and StudyInstanceUID in {st}")
ct = pd.concat([ct.reset_index(drop=True), pd.DataFrame([parse_desc(s) for s in ct.SeriesDescription])], axis=1)
o = ct.set_index("SeriesInstanceUID")
L = L.join(o[["StudyInstanceUID", "typ", "man", "model", "kernel", "fov", "thk", "kvp", "ma"]], on="SeriesInstanceUID")
miss = int(L.StudyInstanceUID.isna().sum()); L = L[L.StudyInstanceUID.notna()]
rows = []
for sid, g in L.groupby("SeriesInstanceUID"):
    r = g.iloc[0]
    alt = ct[(ct.StudyInstanceUID == r.StudyInstanceUID) & (ct.SeriesInstanceUID != sid) & (ct.typ == "OPA") & (ct.man == r.man)
             & (ct.kvp == r.kvp) & (ct.ma == r.ma) & (ct.thk == r.thk) & (ct.kernel != r.kernel)]
    for a in alt.itertuples():
        for n in g.itertuples():
            rows.append(dict(aid=n.AnnotationID, PatientID=n.PatientID, label=int(n.label), fold=int(n.fold), series=sid, alt=a.SeriesInstanceUID,
                             x=n.CoordX, y=n.CoordY, z=n.CoordZ, man=r.man, model=r.model, k0=r.kernel, k1=a.kernel, t0=r.thk, t1=a.thk,
                             fov0=r.fov, fov1=a.fov, kvp=r.kvp, ma=r.ma, alt_mb=a.series_size_MB, alt_n=a.instanceCount))
P = pd.DataFrame(rows)
P["fam0"] = P.k0.map(family); P["fam1"] = P.k1.map(family); P["same_fov"] = P.fov0 == P.fov1; P["opp_fam"] = P.fam0 != P.fam1
K = P.sort_values(["aid", "same_fov", "opp_fam", "alt"], ascending=[True, False, False, True]).drop_duplicates("aid")
K = K.sort_values(["series", "aid"]).reset_index(drop=True)
assert K.groupby("series").alt.nunique().max() == 1
# participants of the primary NLST cohort must not appear here (protocol 3.1: participant not in LUNA25)
prim = set(pd.read_csv(f"{DATA}/pairs_primary.csv", dtype={"PatientID": str}).PatientID)
overlap = int(K.PatientID.isin(prim).sum())
K.to_csv(f"{DATA}/pairs_luna25.csv", index=False)
cnt = dict(luna25_nodule_scans=int(len(L) + miss), series_not_in_idc=miss, nodules=int(len(K)), malignant=int((K.label == 1).sum()),
           benign=int((K.label == 0).sum()), patients=int(K.PatientID.nunique()), original_series=int(K.series.nunique()),
           alternate_series=int(K.alt.nunique()), alternate_GB=round(float(K.drop_duplicates("alt").alt_mb.sum()) / 1024, 1),
           combos={k: int(v) for k, v in (K.k0 + "->" + K.k1).value_counts().items()}, vendor={k: int(v) for k, v in K.man.value_counts().items()},
           opposite_family=int(K.opp_fam.sum()), same_fov=int(K.same_fov.sum()), patients_overlapping_primary_cohort=overlap,
           folds={int(k): int(v) for k, v in K.fold.value_counts().sort_index().items()})
cc = json.load(open(f"{P7}/results/cohort_counts.json")); cc["luna25_kernel_pairs"] = cnt
json.dump(cc, open(f"{P7}/results/cohort_counts.json", "w"), indent=1)
print(json.dumps({k: v for k, v in cnt.items() if k != "combos"}, indent=1))

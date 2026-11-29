"""Step 1: list the paired reconstructions (offline, idc-index) for the independent NLST nodules (paper-1 external set:
labelled, participant not in LUNA25). Rules are prespecified in protocol/Protocol_v1.md section 3.
  primary (kernel) pair : same study, both axial ('OPA'), same vendor, same slice thickness, same kVp and mA (same acquisition),
                          different kernel. One alternate per nodule: same FOV first, then opposite kernel family, then lowest UID.
  thickness pair        : same study, axial, same vendor, same kernel, same kVp and mA, different slice thickness.
Writes data/pairs_primary.csv, data/pairs_thickness.csv (git-ignored) and results/cohort_counts.json (aggregate counts only).
Run with ~/nlst/venv/bin/python."""
import json, sys
import pandas as pd
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import DATA, P7, META, parse_desc, family

from idc_index import IDCClient
c = IDCClient()
M = pd.read_csv(META, dtype={"PatientID": str})
ind = M[(M.label >= 0) & (~M.in_luna25) & M.inside].copy()
st = tuple(ind.StudyInstanceUID.unique())
ct = c.sql_query(f"select PatientID, StudyInstanceUID, SeriesInstanceUID, SeriesDescription, instanceCount, series_size_MB from index "
                 f"where collection_id='nlst' and Modality='CT' and StudyInstanceUID in {st}")
ct = pd.concat([ct, pd.DataFrame([parse_desc(s) for s in ct.SeriesDescription])], axis=1)
o = ct.set_index("SeriesInstanceUID")
ind = ind.join(o[["typ", "man", "model", "kernel", "fov", "thk", "kvp", "ma", "SeriesDescription"]], on="series")
rows = []
for r in ind.itertuples():
    alt = ct[(ct.StudyInstanceUID == r.StudyInstanceUID) & (ct.SeriesInstanceUID != r.series) & (ct.typ == "OPA") & (ct.man == r.man)
             & (ct.kvp == r.kvp) & (ct.ma == r.ma)]
    for a in alt.itertuples():
        rows.append(dict(aid=r.aid, PatientID=r.PatientID, label=r.label, source=r.source, series=r.series, alt=a.SeriesInstanceUID,
                         x=r.x, y=r.y, z=r.z, diam_mm=r.diam_mm, man=r.man, model=r.model, k0=r.kernel, k1=a.kernel, t0=r.thk, t1=a.thk,
                         fov0=r.fov, fov1=a.fov, kvp=r.kvp, ma=r.ma, alt_mb=a.series_size_MB, alt_n=a.instanceCount))
P = pd.DataFrame(rows)
P["fam0"] = P.k0.map(family); P["fam1"] = P.k1.map(family)
P["same_fov"] = P.fov0 == P.fov1; P["opp_fam"] = P.fam0 != P.fam1


def pick(D):
    return D.sort_values(["aid", "same_fov", "opp_fam", "alt"], ascending=[True, False, False, True]).drop_duplicates("aid")


K = pick(P[(P.t0 == P.t1) & (P.k0 != P.k1)])
T = pick(P[(P.t0 != P.t1) & (P.k0 == P.k1)])
K.to_csv(f"{DATA}/pairs_primary.csv", index=False); T.to_csv(f"{DATA}/pairs_thickness.csv", index=False)


def counts(D):
    return dict(nodules=int(len(D)), malignant=int((D.label == 1).sum()), benign=int((D.label == 0).sum()), patients=int(D.PatientID.nunique()),
                original_series=int(D.series.nunique()), alternate_series=int(D.alt.nunique()),
                alternate_GB=round(float(D.drop_duplicates("alt").alt_mb.sum()) / 1024, 1),
                combos={k: int(v) for k, v in (D.k0 + "->" + D.k1).value_counts().items()},
                vendor={k: int(v) for k, v in D.man.value_counts().items()},
                same_fov=int(D.same_fov.sum()), opposite_family=int(D.opp_fam.sum()))


res = dict(independent_nodules_eligible=int(len(ind)), primary_kernel_pairs=counts(K), thickness_pairs=counts(T),
           thickness_combos_mm={k: int(v) for k, v in (T.t0 + "->" + T.t1).value_counts().items()})
json.dump(res, open(f"{P7}/results/cohort_counts.json", "w"), indent=1)
print(json.dumps({k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk != "combos"}) for k, v in res.items()}, indent=1))

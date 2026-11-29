"""Pilot sample (protocol section 9): original series shuffled with seed 20261129 in two strata (>= 1 malignant nodule; benign only),
taken whole until >= 50 malignant nodules and >= 120 nodules in total (cap 150). Writes data/pilot_pairs.csv."""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import DATA, P7

K = pd.read_csv(f"{DATA}/pairs_primary.csv", dtype={"PatientID": str})
g = K.groupby("series").agg(n=("aid", "size"), nm=("label", "sum")).reset_index()
rng = np.random.RandomState(20261129)
mal = g[g.nm > 0].sample(frac=1, random_state=rng); ben = g[g.nm == 0].sample(frac=1, random_state=rng)
take = []; nm = n = 0
for r in mal.itertuples():
    if nm >= 50: break
    if n + r.n > 150: continue
    take.append(r.series); nm += r.nm; n += r.n
for r in ben.itertuples():
    if n >= 120: break
    if n + r.n > 150: continue
    take.append(r.series); n += r.n
P = K[K.series.isin(take)]
P.to_csv(f"{DATA}/pilot_pairs.csv", index=False)
s = dict(nodules=len(P), malignant=int(P.label.sum()), patients=int(P.PatientID.nunique()), series=len(take),
         alt_GB=round(P.drop_duplicates("alt").alt_mb.sum() / 1024, 2), combos=(P.k0 + "->" + P.k1).value_counts().to_dict(),
         vendor=P.man.value_counts().to_dict(), source=P.source.value_counts().to_dict())
print(json.dumps(s, indent=1, default=int))

"""Amendment 3 (POST HOC): score the official LUNA25 challenge baseline (DIAGNijmegen/luna25-baseline-public, commit eff2776,
Apache-2.0; released 3D I3D and 2D ResNet18 weights, unchanged) on the paper-7 blocks with the challenge's own block-level extraction
(dataloader.extract_patch at the block centre, identity transform, 64 px / 50 mm, clip -1000..400 HU, no augmentation).
Stage 1: original members of the 2617 independent NLST nodules -> threshold (5th percentile of malignant scores = 95% sensitivity),
         written with md5s to results/frozen_pubbase.json BEFORE any alternate member is scored. (Labels are read only for this rule.)
Stage 2: alternate members of the primary pairs (blocks/*.npz) and both members of the LUNA25 pairs (LUNA25 block + blocks_luna25/*.npz).
Writes data/pubbase_scores.csv (aid, cohort, member, pub3d, pub2d).
usage: ~/paper_fm/venv/bin/python -I src/score_pubbase.py"""
import os, sys, json, hashlib
import numpy as np, pandas as pd, torch
HOME = os.path.expanduser("~"); P7 = f"{HOME}/paper7"
sys.path.insert(0, f"{P7}/src")
from common import HDD, META, DATA, log
R = f"{HOME}/paper4/ext/luna25-baseline-public"; sys.path.insert(0, R)
_cwd = os.getcwd(); os.chdir(R)  # experiment_config is imported by the repo's dataloader
import dataloader as DL
from models.model_3d import I3D
from models.model_2d import ResNet18
os.chdir(_cwd)
DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")
LB = f"{HOME}/paper_pathology/data/luna25/luna25_nodule_blocks"
W3 = f"{R}/results/LUNA25-baseline-3D-20250225/best_metric_model.pth"; W2 = f"{R}/results/LUNA25-baseline-2D-20250225/best_metric_model.pth"


def md5(f):
    h = hashlib.md5()
    with open(f, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


m3 = I3D(num_classes=1, pre_trained=False, input_channels=3); m3.load_state_dict(torch.load(W3, map_location="cpu")); m3.to(DEV).eval()
m2 = ResNet18(weights=None); m2.load_state_dict(torch.load(W2, map_location="cpu")); m2.to(DEV).eval()


def patches(block, spacing, mode):
    """= CTCaseDataset.__getitem__ without augmentation (validation path of the official code)."""
    shp = (1, 64, 64) if mode == "2D" else (64, 64, 64)
    p = DL.extract_patch(CTData=block, coord=tuple(np.array([64, 128, 128]) // 2), srcVoxelOrigin=np.zeros(3), srcWorldMatrix=np.eye(3),
                         srcVoxelSpacing=np.asarray(spacing, float), output_shape=shp, voxel_spacing=(50 / 64,) * 3,
                         rotations=None, translations=None, coord_space_world=False, mode=mode)
    return DL.clip_and_scale(p.astype(np.float32))


@torch.no_grad()
def score(items):
    """items: list of (block int16 z,y,x, spacing z,y,x). Returns (p3d, p2d)."""
    out3, out2 = [], []
    for i in range(0, len(items), 32):
        ch = items[i:i + 32]
        for mode, model, out in (("3D", m3, out3), ("2D", m2, out2)):
            x = torch.from_numpy(np.stack([patches(b.astype(np.float32), s, mode) for b, s in ch])).to(DEV)
            out.append(torch.sigmoid(model(x)).float().cpu().numpy().reshape(-1))
    return np.concatenate(out3), np.concatenate(out2)


rows = []
# ---- stage 1: independent NLST original members (paper-1 blocks) -> thresholds
M = pd.read_csv(META, dtype={"PatientID": str}); M = M[(M.label >= 0) & ~M.in_luna25].reset_index(drop=True)
items = []
for a in M.aid:
    md = np.load(f"{HOME}/nlst/blocks/metadata/{a}.npy", allow_pickle=True).item()
    assert np.allclose(md["direction"], np.eye(3).ravel()), a
    items.append((np.load(f"{HOME}/nlst/blocks/image/{a}.npy"), md["spacing"]))
p3, p2 = score(items); del items
log(f"pubbase: stage 1 scored {len(M)} independent NLST originals on {DEV}")
y = M.label.values
thr = {"pub3d": float(np.quantile(p3[y == 1], 0.05)), "pub2d": float(np.quantile(p2[y == 1], 0.05))}
from sklearn.metrics import roc_auc_score
json.dump(dict(rule="5th percentile of malignant scores, 2617 independent NLST nodules, original members (fixed 95% sensitivity); Amendment 3",
               n_malignant=int((y == 1).sum()), n_benign=int((y == 0).sum()), thresholds=thr,
               auc_original_members={"pub3d": float(roc_auc_score(y, p3)), "pub2d": float(roc_auc_score(y, p2))},
               source="DIAGNijmegen/luna25-baseline-public commit eff2776 (Apache-2.0), released weights unchanged",
               md5={k.replace(HOME, "~"): md5(k) for k in (W3, W2, f"{R}/dataloader.py", f"{R}/models/model_3d.py", f"{R}/models/model_2d.py", __file__)}),
          open(f"{P7}/results/frozen_pubbase.json", "w"), indent=1)
log(f"pubbase: thresholds frozen {thr}")
rows += [dict(aid=a, cohort="nlst_indep", member="orig", pub3d=float(s3), pub2d=float(s2)) for a, s3, s2 in zip(M.aid, p3, p2)]

# ---- stage 2a: alternate members of the primary pairs (all cropped pairs; QC applied in the analysis)
Ck = pd.read_csv(f"{DATA}/full_checks.csv").drop_duplicates("aid", keep="last"); Ck = Ck[Ck.ok.astype(str) == "True"]
aids = [a for a in Ck.aid if os.path.exists(f"{HDD}/blocks/{a}.npz")]; items = []
for a in aids:
    z = np.load(f"{HDD}/blocks/{a}.npz"); items.append((z["alt"], z["sp_alt"]))
p3, p2 = score(items); del items
rows += [dict(aid=a, cohort="primary", member="alt", pub3d=float(s3), pub2d=float(s2)) for a, s3, s2 in zip(aids, p3, p2)]
log(f"pubbase: stage 2a scored {len(aids)} primary alternates")

# ---- stage 2b: LUNA25 pairs, both members (in-sample for the public model; descriptive only)
Cl = pd.read_csv(f"{DATA}/luna25_checks.csv").drop_duplicates("aid", keep="last"); Cl = Cl[Cl.ok.astype(str) == "True"]
Cl = Cl[(Cl.ncc0 >= 0.80) & (Cl.best_shift == "0/0/0")]
for start in range(0, len(Cl), 1000):
    items, keep = [], []
    for a in Cl.aid.iloc[start:start + 1000]:
        f = f"{HDD}/blocks_luna25/{a}.npz"
        if not os.path.exists(f): continue
        z = np.load(f); mo = np.load(f"{LB}/metadata/{a}.npy", allow_pickle=True).item()
        assert np.allclose(mo["transform"], np.eye(3)), a
        items += [(np.load(f"{LB}/image/{a}.npy"), mo["spacing"]), (z["alt"], z["sp_alt"])]; keep.append(a)
    p3, p2 = score(items)
    for i, a in enumerate(keep):
        for j, mem in enumerate(("orig", "alt")):
            rows.append(dict(aid=a, cohort="luna25", member=mem, pub3d=float(p3[2 * i + j]), pub2d=float(p2[2 * i + j])))
    log(f"pubbase: stage 2b {start + len(keep)}/{len(Cl)} LUNA25 pairs")
pd.DataFrame(rows).to_csv(f"{DATA}/pubbase_scores.csv", index=False)
log(f"pubbase: done, {len(rows)} rows")

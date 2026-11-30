"""Step 3: score both members of every pair with the frozen models (protocol section 6). No label is read here.
  CNN    paper-1 ensemble (3 seeds x 5 folds), ~/paper_fm/nlst_eval.py cnn_scores (R.dev set to the run device)
  FMCIB  frozen features + 5 fold probes;  CT-FM frozen l4 features + 5 fold probes (same code as nlst_eval fm_features/probe)
  Seg    paper-2 CompactNet w16_s0 on the 0.7 mm block -> Lung-RADS mean diameter, long axis, size category
  SizeA  paper-1 automatic size (EDT) on the 1 mm raw block
Checks: P1b CNN/FMCIB/raw inputs of the original member equal the paper-1 arrays; P3 original CNN/FMCIB/CT-FM scores equal
feats/nlst_scores.npz. Writes <out_prefix>_scores.csv and <out_prefix>_checks.json.
usage: ~/paper_fm/venv/bin/python score_pairs.py <pairs_csv> <out_prefix> [--limit n]"""
import os, sys, json, argparse
import numpy as np, pandas as pd, torch
HOME = os.path.expanduser("~")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{HOME}/paper_fm")
from common import BLK, META, log
from luna_prep import one

ap = argparse.ArgumentParser(); ap.add_argument("pairs"); ap.add_argument("out"); ap.add_argument("--limit", type=int, default=0); ap.add_argument("--checks", default=""); a = ap.parse_args()
DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")
import nlst_eval as NE  # paper-1 code (unchanged)
NE.R.dev = DEV
from ft_stage import load as fm_load


@torch.no_grad()
def fm_features(name, inp):  # = nlst_eval.fm_features with a device argument
    m, trunk, last, _ = fm_load(name); m.to(DEV).eval(); F = []
    for i in range(0, len(inp), 8):
        if name == "fmcib": b = torch.from_numpy(inp[i:i + 8].transpose(0, 3, 2, 1).copy())[:, None]
        else: b = torch.from_numpy(np.clip((inp[i:i + 8].astype(np.float32) + 1024) / 3072, 0, 1))[:, None]
        with torch.autocast(DEV.type, dtype=torch.float16 if DEV.type == "cuda" else torch.bfloat16, enabled=DEV.type == "cuda"):
            b = b.to(DEV) if DEV.type == "cuda" else b.float()  # CPU smoke tests only: no fp16 conv on CPU
            h = trunk(b); F.append(last(h).float().mean((2, 3, 4)).cpu().numpy())
    del m; torch.cuda.empty_cache() if DEV.type == "cuda" else None
    return np.concatenate(F)


def seg_measure(X07):
    sys.path.insert(0, f"{HOME}/paper_seg")
    from train import make_net, norm_ct
    from measure import measure, largest_component
    net = make_net("w16_s0").to(DEV).eval(); net.load_state_dict(torch.load(f"{HOME}/paper_seg/weights/w16_s0.pt", map_location=DEV)); out = []
    with torch.no_grad():
        for ct in X07:
            lo = net(torch.from_numpy(norm_ct(ct)[None, None]).to(DEV))[0, 0].float().cpu().numpy()
            out.append(measure(largest_component(lo > 0)))
    return pd.DataFrame(out)


P = pd.read_csv(a.pairs, dtype={"PatientID": str})
P = P[P.aid.map(lambda x: os.path.exists(f"{BLK}/{x}.npz"))].reset_index(drop=True)
# Amendment 1 QC (image-only, label- and score-blind): alternate must contain the nodule and be aligned (NCC0 >= 0.80, best shift 0)
Q = pd.read_csv(a.checks or a.pairs.replace("_pairs.csv", "_checks.csv")); Q = Q[Q.ok.astype(str) == "True"]
keep = set(Q.aid[(Q.ncc0 >= 0.80) & (Q.best_shift == "0/0/0")]); P = P[P.aid.isin(keep)].reset_index(drop=True)
if a.limit: P = P.iloc[:a.limit]
log(f"score start: {len(P)} pairs on {DEV}")
C, Fm, R, S07, rows = [], [], [], [], []
for r in P.itertuples():
    z = np.load(f"{BLK}/{r.aid}.npz")
    # original member: spacing from the paper-1 block metadata (read from DICOM); the NIfTI copy stores it in float32
    sp_o = np.load(f"{HOME}/nlst/blocks/metadata/{r.aid}.npy", allow_pickle=True).item()["spacing"]
    assert np.allclose(sp_o, z["sp_orig"], atol=1e-5)
    # Amendment 1: original member = the paper-1 block itself (the NIfTI re-cut can differ by a 1-voxel rounding shift)
    bo = np.load(f"{HOME}/nlst/blocks/image/{r.aid}.npy")
    for mem in ("orig", "alt"):
        cnn, fm, raw = one(bo if mem == "orig" else z["alt"], sp_o if mem == "orig" else z["sp_alt"]); C.append(cnn); Fm.append(fm); R.append(raw); S07.append(z[f"seg_{mem}"])
        rows.append(dict(aid=r.aid, member=mem, kernel=r.k0 if mem == "orig" else r.k1))
C, Fm, R = np.stack(C), np.stack(Fm), np.stack(R); O = pd.DataFrame(rows)
# P1b: original-member inputs vs the paper-1 arrays
M = pd.read_csv(META, dtype={"PatientID": str}); ix = {k: i for i, k in enumerate(M.aid)}
io = np.where(O.member == "orig")[0]; jm = np.array([ix[x] for x in O.aid[io]])
chk = {}
for n, X in (("cnn", C), ("fmcib", Fm), ("raw64", R)):
    ref = np.load(f"{HOME}/paper_fm/feats/nlst_{n}.npy", mmap_mode="r")
    eq = [np.array_equal(np.asarray(ref[j]), X[i]) for i, j in zip(io, jm)]; chk[f"P1b_{n}_equal_frac"] = float(np.mean(eq))
seeds = [t for t in ("cvck", "cv_s1", "cv_s2") if os.path.exists(f"{NE.EXP}/ckpt_luna25/{t}_fold4.pt")]
O["cnn"] = np.mean([NE.cnn_scores(C, t) for t in seeds], 0); log("score: CNN done")
O["fmcib"] = NE.probe(np.load(f"{HOME}/paper_fm/feats/fmcib_luna25.npy"), fm_features("fmcib", Fm), json.load(open(f"{HOME}/paper_fm/check_results.json"))["chosen_C"])
log("score: FMCIB done")
O["ctfm"] = NE.probe(np.load(f"{HOME}/paper_fm/feats/ctfm_luna25_l4.npy"), fm_features("ctfm", R), json.load(open(f"{HOME}/paper_fm/ctfm_results.json"))["ctfm_l4"]["C"])
log("score: CT-FM done")
O["size_auto"] = NE.size_auto(R)
G = seg_measure(S07); O[["seg_vol", "seg_dl", "seg_ds", "seg_D", "seg_cat"]] = G[["vol", "dl", "ds", "D", "cat"]].values
log("score: segmenter done")
# P3: original-member scores vs paper-1 scores
Sc = np.load(f"{HOME}/paper_fm/feats/nlst_scores.npz")
for k, name in (("cnn", "CNN"), ("fmcib", "FMCIB frozen + LR"), ("ctfm", "CT-FM frozen + LR"), ("size_auto", "Size (automatic)")):
    d = np.abs(O[k].values[io] - Sc[name][jm]); chk[f"P3_{k}_maxabs"] = float(d.max()); chk[f"P3_{k}_frac_lt_1e-3"] = float((d < 1e-3).mean())
chk["n_pairs"] = int(len(P)); chk["device"] = DEV.type
O.to_csv(f"{a.out}_scores.csv", index=False); json.dump(chk, open(f"{a.out}_checks.json", "w"), indent=1)
log(f"score done: {json.dumps(chk)}")

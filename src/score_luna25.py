"""Secondary cohort scoring (protocol 3.2), CPU by default. No label is read here.
CNN: each nodule is scored only by the fold-k models of its own CV fold (the models that never saw it in training), mean of the
3 paper-1 seeds (cvck, cv_s1, cv_s2) = out-of-fold version of the primary CNN. Segmenter (paper-2 w16_s0) on the 0.7 mm blocks.
Alignment QC (Amendment 1) is applied before scoring. Checks: original CNN inputs equal ~/paper_pathology/exp/luna25_X.npy rows;
original out-of-fold scores equal the saved paper-1 OOF predictions (per seed, |dp| < 1e-3).
Also writes the alternate-member CNN inputs (float16 64^3) to <HDD>/luna25_alt_cnn.npy for the fix arm (Amendment 2).
usage: CUDA_VISIBLE_DEVICES= ~/paper_fm/venv/bin/python score_luna25.py <pairs_csv> <checks_csv> <out_prefix>"""
import os, sys, json
import numpy as np, pandas as pd, torch
HOME = os.path.expanduser("~")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{HOME}/paper_fm")
from common import HDD, log
from luna_prep import one

PAIRS, CHK, OUTP = sys.argv[1:4]
DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")
import nlst_eval as NE
NE.R.dev = DEV; R = NE.R
EXP = f"{HOME}/paper_pathology/exp"; LB = f"{HOME}/paper_pathology/data/luna25/luna25_nodule_blocks"; BL = f"{HDD}/blocks_luna25"
SEEDS = ("cvck", "cv_s1", "cv_s2")


@torch.no_grad()
def fold_scores(X, tag, k):
    m, fwd0 = R.build("resclf"); m.bin_head = torch.nn.Linear(3, 2)
    m.load_state_dict(torch.load(f"{EXP}/ckpt_luna25/{tag}_fold{k}.pt", map_location="cpu")); m.to(DEV).eval(); p = []
    for i in range(0, len(X), 64):
        xb = R.crop(torch.tensor(X[i:i + 64], device=DEV).float().unsqueeze(1), 32, False)
        p.append(torch.softmax(m.bin_head(fwd0(m, xb)).float(), 1)[:, 1].cpu().numpy())
    return np.concatenate(p) if p else np.zeros(0)


if __name__ == "__main__":
    torch.set_num_threads(max(1, os.cpu_count() // 2))
    P = pd.read_csv(PAIRS, dtype={"PatientID": str}); Q = pd.read_csv(CHK).drop_duplicates("aid", keep="last")
    Q = Q[Q.ok.astype(str) == "True"]; keep = set(Q.aid[(Q.ncc0 >= 0.80) & (Q.best_shift == "0/0/0")])
    P = P[P.aid.isin(keep) & P.aid.map(lambda a: os.path.exists(f"{BL}/{a}.npz"))].reset_index(drop=True)
    log(f"luna25 score start: {len(P)} pairs on {DEV}")
    meta = np.load(f"{EXP}/luna25_meta.npz", allow_pickle=True); ix = {a: i for i, a in enumerate(meta["aid"])}
    Xl = np.load(f"{EXP}/luna25_X.npy", mmap_mode="r")
    sys.path.insert(0, f"{HOME}/paper_seg")
    from train import make_net, norm_ct
    from measure import measure, largest_component
    net = make_net("w16_s0").to(DEV).eval(); net.load_state_dict(torch.load(f"{HOME}/paper_seg/weights/w16_s0.pt", map_location=DEV))

    @torch.no_grad()
    def seg(ct): return measure(largest_component(net(torch.from_numpy(norm_ct(ct)[None, None]).to(DEV))[0, 0].float().cpu().numpy() > 0))
    Co, Ca, Go, Ga, eq = [], [], [], [], []
    for r in P.itertuples():
        z = np.load(f"{BL}/{r.aid}.npz")
        bo = np.load(f"{LB}/image/{r.aid}.npy"); mo = np.load(f"{LB}/metadata/{r.aid}.npy", allow_pickle=True).item()
        co = one(bo, mo["spacing"])[0]; ca = one(z["alt"], z["sp_alt"])[0]
        eq.append(bool(np.array_equal(co, np.asarray(Xl[ix[r.aid]])))); Co.append(co); Ca.append(ca); Go.append(seg(z["seg_orig"])); Ga.append(seg(z["seg_alt"]))
    Co, Ca = np.stack(Co), np.stack(Ca)
    np.save(f"{HDD}/luna25_alt_cnn.npy", Ca); P[["aid"]].to_csv(f"{HDD}/luna25_alt_cnn_aids.csv", index=False)
    O = P[["aid", "fold"]].copy(); chk = dict(P1_cnn_input_equal_frac=float(np.mean(eq)), n_pairs=int(len(P)), device=DEV.type)
    for tag in SEEDS:
        so, sa = np.full(len(P), np.nan), np.full(len(P), np.nan)
        for k in range(5):
            sel = np.where(P.fold.values == k)[0]
            if not len(sel): continue
            so[sel] = fold_scores(Co[sel], tag, k); sa[sel] = fold_scores(Ca[sel], tag, k)
        O[f"cnn_{tag}_orig"], O[f"cnn_{tag}_alt"] = so, sa
        ref = np.full(len(meta["aid"]), np.nan)
        for k in range(5):
            zz = np.load(f"{EXP}/preds/luna25_{tag}_fold{k}.npz"); ref[zz["idx"]] = zz["p"]
        d = np.abs(so - ref[[ix[a] for a in P.aid]]); chk[f"P3_{tag}_maxabs"] = float(d.max()); chk[f"P3_{tag}_frac_lt_1e-3"] = float((d < 1e-3).mean())
        log(f"luna25 score: {tag} done")
    O["cnn_orig"] = O[[f"cnn_{t}_orig" for t in SEEDS]].mean(1); O["cnn_alt"] = O[[f"cnn_{t}_alt" for t in SEEDS]].mean(1)
    for mem, G in (("orig", pd.DataFrame(Go)), ("alt", pd.DataFrame(Ga))):
        for c in ("vol", "dl", "ds", "D", "cat"): O[f"seg_{c}_{mem}"] = G[c].values
    log("luna25 score: segmenter done")
    O.to_csv(f"{OUTP}_scores.csv", index=False); json.dump(chk, open(f"{OUTP}_checks.json", "w"), indent=1)
    log(f"luna25 score done: {json.dumps(chk)}")

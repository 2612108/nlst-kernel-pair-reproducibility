"""Fix arm (protocol Amendment 2). Arms: A0 frozen CNN, A1 test-time augmentation, A2 kernel-augmentation fine-tuning,
A3 kernel-pair consistency fine-tuning. Training uses LUNA25 only (paper-1 folds, inner validation = paper-1 rule); test = NLST primary
pairs (T1), LUNA25 out-of-fold pairs (T2), AUC sets (T3). No label of T1/T3 is read in train or score.
  train   --arm A2|A3 --tag cvck|cv_s1|cv_s2 --fold k [--epochs 20] [--smoke]
  score   [--smoke]     -> data/fix_scores_{T1,T2,T3n,T3l}.npz (per arm, per member)
  analyze               -> results/fix_arm.json
usage: ~/paper_fm/venv/bin/python fix_arm.py <cmd> ..."""
import os, sys, json, time, argparse
import numpy as np, pandas as pd, torch, torch.nn.functional as F
HOME = os.path.expanduser("~")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{HOME}/paper_rating3_mbec/exp")
import run_exps as R
from common import P7, DATA, HDD, BLK, META, log, family

EXP = f"{HOME}/paper_pathology/exp"; WD = f"{HDD}/fix_weights"; SEEDS = ("cvck", "cv_s1", "cv_s2")
DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu"); R.dev = DEV


# ---------------- kernel-like image operations on (B,1,D,H,W) tensors in [0,1]
def gauss(x, sigma):
    """Separable Gaussian blur; sigma is a (B,) tensor or float (voxels)."""
    B = x.shape[0]; s = torch.as_tensor(sigma, dtype=torch.float32, device=x.device).reshape(-1).expand(B)
    r = 4; t = torch.arange(-r, r + 1, device=x.device, dtype=torch.float32)
    k = torch.exp(-t[None] ** 2 / (2 * s[:, None].clamp(min=1e-3) ** 2)); k = k / k.sum(1, keepdim=True)  # (B, 2r+1)
    y = x.float().reshape(1, B, *x.shape[2:])
    for d in range(3):
        shape = [B, 1, 1, 1, 1]; shape[2 + d] = 2 * r + 1
        pad = [0] * 6; pad[2 * (2 - d)] = r; pad[2 * (2 - d) + 1] = r
        y = F.conv3d(F.pad(y, pad, mode="replicate"), k.reshape(shape), groups=B)
    return y.reshape(x.shape)


def unsharp(x, sigma, amount):
    a = torch.as_tensor(amount, dtype=torch.float32, device=x.device).reshape(-1, 1, 1, 1, 1)
    return x + a * (x - gauss(x, sigma))


def kernel_aug(x):
    B = x.shape[0]; dv = x.device; u = lambda lo, hi: torch.rand(B, device=dv) * (hi - lo) + lo
    apply = (torch.rand(B, device=dv) < 0.8).float().reshape(-1, 1, 1, 1, 1); blur = (torch.rand(B, device=dv) < 0.5).float().reshape(-1, 1, 1, 1, 1)
    y = blur * gauss(x, u(0.3, 1.2)) + (1 - blur) * unsharp(x, u(0.5, 1.5), u(0.3, 1.5))
    y = y + torch.randn_like(y) * u(0.0, 0.04).reshape(-1, 1, 1, 1, 1)
    return (apply * y + (1 - apply) * x).clamp(0, 1)


def tta_views(x):  # A1
    return [x, gauss(x, 0.75).clamp(0, 1), gauss(x, 1.5).clamp(0, 1), unsharp(x, 1.0, 0.75).clamp(0, 1)]


def spatial_aug(xs):
    """Paper-1 crop jitter + flips + rot90 + intensity (R.crop/R.augment), with the SAME random spatial transform for every tensor in xs."""
    o = np.random.randint(-4, 5, 3) + 16; fl = [ax for ax in (2, 3, 4) if np.random.rand() < 0.5]; k = np.random.randint(4); out = []
    for x in xs:
        x = x[:, :, o[0]:o[0] + 32, o[1]:o[1] + 32, o[2]:o[2] + 32]
        if fl: x = x.flip(fl)
        if k: x = torch.rot90(x, k, (3, 4))
        out.append(x)
    return out


def intensity_aug(x):  # = the intensity part of R.augment
    B = x.shape[0]; r = lambda: (torch.rand(B, 1, 1, 1, 1, device=x.device) < 0.5).float()
    x = x + r() * torch.randn_like(x) * 0.02
    x = x + r() * (torch.rand(B, 1, 1, 1, 1, device=x.device) * 0.2 - 0.1)
    x = x * (1 + r() * (torch.rand(B, 1, 1, 1, 1, device=x.device) * 0.2 - 0.1))
    return x.clamp(0, 1)


def build(ck=None):
    m, fwd0 = R.build("resclf"); m.bin_head = torch.nn.Linear(3, 2)
    if ck: m.load_state_dict(torch.load(ck, map_location="cpu"))
    return m.to(DEV), (lambda mm, x: mm.bin_head(fwd0(mm, x)))


def auc(y, s):
    from sklearn.metrics import roc_auc_score
    return float(roc_auc_score(y, s))


@torch.no_grad()
def predict(m, fwd, X, tta=False, bs=128):
    m.eval(); out = []
    for i in range(0, len(X), bs):
        xb = torch.tensor(np.asarray(X[i:i + bs]), device=DEV).float().unsqueeze(1)
        views = tta_views(xb) if tta else [xb]
        out.append(np.mean([torch.softmax(fwd(m, R.crop(v, 32, False)).float(), 1)[:, 1].cpu().numpy() for v in views], 0))
    return np.concatenate(out) if out else np.zeros(0)


def luna_split(k):
    meta = np.load(f"{EXP}/luna25_meta.npz", allow_pickle=True); y = meta["label"].astype(int); pid = meta["pid"]
    pats = np.array(sorted(set(pid))); rng = np.random.RandomState(42); rng.shuffle(pats); fold_of = {p: i % 5 for i, p in enumerate(pats)}
    f_id = np.array([fold_of[p] for p in pid])
    trp = np.array([p for p in pats if fold_of[p] != k]); r2 = np.random.RandomState(k); r2.shuffle(trp)
    vap = set(trp[:int(round(0.15 * len(trp)))])
    va = np.where((f_id != k) & np.isin(pid, list(vap)))[0]; tr = np.where((f_id != k) & ~np.isin(pid, list(vap)))[0]
    return meta, y, f_id, tr, va, np.where(f_id == k)[0]


def alt_index(meta):
    """Map LUNA25 row -> row of the alternate-member CNN array (QC-passed pairs only), or -1."""
    p = f"{HDD}/luna25_alt_cnn_aids.csv"
    if not os.path.exists(p): return None, np.full(len(meta["aid"]), -1)
    a = pd.read_csv(p).aid.values; pos = {x: i for i, x in enumerate(a)}
    return np.load(f"{HDD}/luna25_alt_cnn.npy", mmap_mode="r"), np.array([pos.get(x, -1) for x in meta["aid"]])


def train(arm, tag, k, epochs=20, bs=32, smoke=False):
    out = f"{WD}/{arm}_{tag}_fold{k}.pt"
    if os.path.exists(out) and not smoke: return
    X = np.load(f"{EXP}/luna25_X.npy", mmap_mode="r" if smoke else None); meta, y, f_id, tr, va, te = luna_split(k)
    XA, ai = alt_index(meta)
    if arm == "A3":
        assert XA is not None, "A3 needs the LUNA25 paired images"
    # pairs are looked up only for training rows (tr); inner-validation and test-fold pairs are never used in training
    if smoke: tr = np.r_[tr[ai[tr] >= 0], tr[ai[tr] < 0]][:2 * bs]; va = va[:64]; epochs = 1
    torch.manual_seed(1000 + 10 * SEEDS.index(tag) + k); np.random.seed(1000 + 10 * SEEDS.index(tag) + k)
    m, fwd = build(f"{EXP}/ckpt_luna25/{tag}_fold{k}.pt")
    cnt = np.bincount(y[tr], minlength=2); w = torch.tensor(cnt.sum() / (2 * cnt), dtype=torch.float32, device=DEV)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-4, weight_decay=1e-3)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda e: 0.5 * (1 + np.cos(np.pi * e / epochs)))
    best, state, t0, hist = -1, None, time.time(), []
    npair = int((ai[tr] >= 0).sum())
    for ep in range(epochs):
        m.train(); perm = np.random.permutation(tr); L = []
        for i in range(0, len(perm) - bs + 1, bs):
            b = np.sort(perm[i:i + bs]); xo = torch.tensor(X[b], device=DEV).float().unsqueeze(1); yb = torch.tensor(y[b], device=DEV)
            if arm == "A3":
                hp = ai[b] >= 0
                xa = xo.clone()
                if hp.any(): xa[torch.tensor(hp, device=DEV)] = torch.tensor(np.asarray(XA[ai[b][hp]]), device=DEV).float().unsqueeze(1)
                so, sa = spatial_aug([xo, xa])
                lo = fwd(m, intensity_aug(kernel_aug(so))); la = fwd(m, intensity_aug(kernel_aug(sa[torch.tensor(hp, device=DEV)]))) if hp.any() else None
                loss = F.cross_entropy(lo, yb, weight=w)
                if la is not None:
                    hpt = torch.tensor(hp, device=DEV)
                    loss = loss + F.cross_entropy(la, yb[hpt], weight=w) + 1.0 * (((lo[hpt, 1] - lo[hpt, 0]) - (la[:, 1] - la[:, 0])) ** 2).mean()
            else:
                (so,) = spatial_aug([xo]); loss = F.cross_entropy(fwd(m, intensity_aug(kernel_aug(so))), yb, weight=w)
            opt.zero_grad(set_to_none=True); loss.backward(); opt.step(); L.append(float(loss.detach()))
        sched.step()
        a = auc(y[va], predict(m, fwd, X[va])) if len(np.unique(y[va])) == 2 else 0.0
        hist.append(dict(ep=ep, loss=float(np.mean(L)) if L else None, val_auc=a))
        if a > best: best, best_ep, state = a, ep, {kk: v.detach().clone() for kk, v in m.state_dict().items()}
    rec = dict(arm=arm, tag=tag, fold=k, best_val_auc=best, best_epoch=best_ep, n_train=int(len(tr)), n_train_with_pair=npair if arm == "A3" else 0,
               n_val=int(len(va)), time_s=time.time() - t0, hist=hist, smoke=smoke)
    if smoke: log(f"fix smoke train {arm} {tag} f{k}: {json.dumps({k2: v for k2, v in rec.items() if k2 != 'hist'})}"); return rec
    os.makedirs(WD, exist_ok=True); torch.save(state, out)
    with open(f"{P7}/logs/fix_train.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")
    log(f"fix train {arm} {tag} fold{k}: val AUC {best:.4f} ep {best_ep} pairs {rec['n_train_with_pair']} {rec['time_s']:.0f}s")


def t1_inputs(smoke=False):
    """NLST primary pairs (Amendment-1 QC) -> CNN inputs of both members (original = paper-1 array, as in score_pairs.py)."""
    from luna_prep import one
    P = pd.read_csv(f"{DATA}/pairs_primary.csv", dtype={"PatientID": str}); Ck = pd.read_csv(f"{DATA}/full_checks.csv").drop_duplicates("aid", keep="last")
    qc = (Ck.ok.astype(str) == "True") & (Ck.ncc0 >= 0.80) & (Ck.best_shift == "0/0/0")
    P = P[P.aid.isin(Ck.aid[qc])].reset_index(drop=True)
    if smoke: P = P.iloc[:8]
    M = pd.read_csv(META, dtype={"PatientID": str}); ix = {a: i for i, a in enumerate(M.aid)}; ref = np.load(f"{HOME}/paper_fm/feats/nlst_cnn.npy", mmap_mode="r")
    Xo = np.stack([np.asarray(ref[ix[a]]) for a in P.aid]); Xa = []
    for r in P.itertuples():
        z = np.load(f"{BLK}/{r.aid}.npz"); Xa.append(one(z["alt"], z["sp_alt"])[0])
    return P.aid.values, Xo, np.stack(Xa)


def model_paths(arm, tag, k):
    return f"{EXP}/ckpt_luna25/{tag}_fold{k}.pt" if arm in ("A0", "A1") else f"{WD}/{arm}_{tag}_fold{k}.pt"


def score(smoke=False):
    arms = [a for a in ("A0", "A1", "A2", "A3") if a in ("A0", "A1") or all(os.path.exists(model_paths(a, t, k)) for t in SEEDS for k in range(5))]
    if smoke: arms = ["A0", "A1"]
    log(f"fix score: arms {arms}")
    aid1, X1o, X1a = t1_inputs(smoke)
    M = pd.read_csv(META, dtype={"PatientID": str}); ind = np.where((M.label >= 0) & (~M.in_luna25) & M.inside)[0]
    if smoke: ind = ind[:8]
    X3n = np.load(f"{HOME}/paper_fm/feats/nlst_cnn.npy", mmap_mode="r")
    meta = np.load(f"{EXP}/luna25_meta.npz", allow_pickle=True); XL = np.load(f"{EXP}/luna25_X.npy", mmap_mode="r")
    pats = np.array(sorted(set(meta["pid"]))); rng = np.random.RandomState(42); rng.shuffle(pats); fo = {p: i % 5 for i, p in enumerate(pats)}
    f_id = np.array([fo[p] for p in meta["pid"]]); XA, ai = alt_index(meta)
    lsel = np.arange(len(f_id)) if not smoke else np.arange(16)
    S = {}
    for arm in arms:
        for tag in SEEDS:
            T1o, T1a, T3n = [], [], []; T3l = np.full(len(f_id), np.nan); T2a = np.full(len(f_id), np.nan)
            for k in range(5):
                m, fwd = build(model_paths(arm, tag, k)); tta = arm == "A1"
                T1o.append(predict(m, fwd, X1o, tta)); T1a.append(predict(m, fwd, X1a, tta)); T3n.append(predict(m, fwd, X3n[ind], tta))
                sel = lsel[f_id[lsel] == k]; T3l[sel] = predict(m, fwd, XL[sel], tta)
                if XA is not None:
                    s2 = sel[ai[sel] >= 0]; T2a[s2] = predict(m, fwd, XA[ai[s2]], tta)
            S[f"{arm}_{tag}_T1o"] = np.mean(T1o, 0); S[f"{arm}_{tag}_T1a"] = np.mean(T1a, 0); S[f"{arm}_{tag}_T3n"] = np.mean(T3n, 0)
            S[f"{arm}_{tag}_T3l"] = T3l; S[f"{arm}_{tag}_T2a"] = T2a
            log(f"fix score: {arm} {tag} done")
    out = f"{DATA}/fix_scores{'_smoke' if smoke else ''}.npz"
    np.savez(out, aid_T1=aid1, idx_T3n=ind, aid_L=meta["aid"], alt_row=ai, **S)
    if not smoke:  # A0 check: reproduces the primary-run scores (frozen model, same inputs)
        fs = pd.read_csv(f"{DATA}/full_scores.csv"); o = fs[fs.member == "orig"].set_index("aid").cnn; a = fs[fs.member == "alt"].set_index("aid").cnn
        A0o = np.mean([S[f"A0_{t}_T1o"] for t in SEEDS], 0); A0a = np.mean([S[f"A0_{t}_T1a"] for t in SEEDS], 0)
        log(f"fix score check A0 vs primary: max|dp| orig {np.abs(A0o - o[aid1].values).max():.2e} alt {np.abs(A0a - a[aid1].values).max():.2e}")
    return out


def analyze(src=None, dst=None):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from analyze_secondary import Boot, agree, load_primary
    Z = np.load(src or f"{DATA}/fix_scores.npz", allow_pickle=True); arms = sorted({k.split("_")[0] for k in Z.files if k[:1] == "A"})
    ens = lambda arm, s: np.mean([Z[f"{arm}_{t}_{s}"] for t in SEEDS], 0)
    M = pd.read_csv(META, dtype={"PatientID": str}).iloc[Z["idx_T3n"]]; y3 = M.label.values.astype(int); b3 = Boot(M.PatientID.values)
    thr = {a: float(np.quantile(ens(a, "T3n")[y3 == 1], 0.05)) for a in arms}
    frozen = json.load(open(f"{P7}/results/frozen.json"))["thresholds"]["cnn"]; thr_used = dict(thr, A0=frozen)
    W = load_primary().set_index("aid").loc[Z["aid_T1"]].reset_index(); y1 = W.label.values; b1 = Boot(W.PatientID.values)
    lr6 = (W.seg_D_orig.values >= 6) != (W.seg_D_alt.values >= 6)
    sharp_orig = W.k0.map(family).values == "sharp"
    flip = {a: (ens(a, "T1o") >= thr_used[a]) != (ens(a, "T1a") >= thr_used[a]) for a in arms}
    meta = np.load(f"{EXP}/luna25_meta.npz", allow_pickle=True); yl = meta["label"].astype(int); bl = Boot(meta["pid"].astype(str))
    has2 = Z["alt_row"] >= 0
    res = dict(amendment="Protocol_v1 Amendment 2", arms=arms, thresholds_paper4_rule=thr, threshold_used=thr_used, N_T1=int(len(W)), N_T2=int(has2.sum()))
    E1, E2, sec = {}, {}, {}
    for a in arms:
        so, sa = ens(a, "T1o"), ens(a, "T1a"); soft = np.where(sharp_orig, sa, so); sharp = np.where(sharp_orig, so, sa)
        sec[a] = dict(F_T1=b1.rate(flip[a]), D_vs_LR6=b1.diff(flip[a], lr6), agreement_T1_sharp_minus_soft=agree(soft, sharp),
                      sens_soft=float((soft[y1 == 1] >= thr_used[a]).mean()), sens_sharp=float((sharp[y1 == 1] >= thr_used[a]).mean()),
                      spec_soft=float((soft[y1 == 0] < thr_used[a]).mean()), spec_sharp=float((sharp[y1 == 0] < thr_used[a]).mean()),
                      auc_T3_nlst=float(__import__("sklearn.metrics", fromlist=["x"]).roc_auc_score(y3, ens(a, "T3n"))),
                      auc_T3_luna25_oof=float(__import__("sklearn.metrics", fromlist=["x"]).roc_auc_score(yl, ens(a, "T3l"))))
        if has2.any():
            lo, la = ens(a, "T3l")[has2], ens(a, "T2a")[has2]; fl2 = (lo >= thr_used[a]) != (la >= thr_used[a]); b2 = Boot(meta["pid"].astype(str)[has2])
            sec[a]["F_T2"] = b2.rate(fl2); sec[a]["agreement_T2_alt_minus_orig"] = agree(lo, la)
            if a != "A0":
                f0 = (ens("A0", "T3l")[has2] >= thr_used["A0"]) != (ens("A0", "T2a")[has2] >= thr_used["A0"]); sec[a]["dF_T2_vs_A0"] = b2.diff(fl2, f0)
        if a == "A0": continue
        E1[a] = b1.diff(flip[a], flip["A0"])
        E2[a] = dict(nlst=b3.dauc(y3, ens("A0", "T3n"), ens(a, "T3n")), luna25_oof=bl.dauc(yl, ens("A0", "T3l"), ens(a, "T3l")))
        for kk in ("nlst", "luna25_oof"): E2[a][kk]["noninferior_0.01"] = bool(E2[a][kk]["ci95"][0] > -0.01)
    ps = sorted(E1, key=lambda a: E1[a]["mcnemar_exact_p"]); run = 0
    for i, a in enumerate(ps):
        run = max(run, min(1, (len(ps) - i) * E1[a]["mcnemar_exact_p"])); E1[a]["holm_p"] = float(run)
        E1[a]["fewer_flips"] = bool(E1[a]["ci95"][1] < 0 and run < 0.05)
    res.update(E1_dF_T1_vs_A0=E1, E2_dAUC_vs_A0=E2, secondary=sec,
               H5_met={a: bool(E1[a]["fewer_flips"] and E2[a]["nlst"]["noninferior_0.01"] and E2[a]["luna25_oof"]["noninferior_0.01"]) for a in E1})
    tr = [json.loads(l) for l in open(f"{P7}/logs/fix_train.jsonl")] if os.path.exists(f"{P7}/logs/fix_train.jsonl") else []
    res["training_log"] = [{k: v for k, v in r.items() if k != "hist"} for r in tr if not r.get("smoke")]
    json.dump(res, open(dst or f"{P7}/results/fix_arm.json", "w"), indent=1)
    print("fix analyze done:", {a: (round(E1[a]["D"], 4), [round(c, 4) for c in E1[a]["ci95"]], res["H5_met"][a]) for a in E1})


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("--arm"); ap.add_argument("--tag"); ap.add_argument("--fold", type=int)
    ap.add_argument("--epochs", type=int, default=20); ap.add_argument("--smoke", action="store_true"); ap.add_argument("--src"); ap.add_argument("--dst"); a = ap.parse_args()
    if a.cmd == "train": train(a.arm, a.tag, a.fold, a.epochs, smoke=a.smoke)
    elif a.cmd == "score": score(a.smoke)
    elif a.cmd == "analyze": analyze(a.src, a.dst)

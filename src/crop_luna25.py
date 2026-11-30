"""Secondary cohort crop (protocol 3.2): stream each alternate-kernel series of data/pairs_luna25.csv from IDC, cut the alternate
member with the unchanged paper-1 cut() at the LUNA25 world point, delete the raw series. The original member is the LUNA25 block
itself (~/paper_pathology/data/luna25/luna25_nodule_blocks; no whole original CT is on disk). Both 0.7 mm segmenter blocks are
resampled from the native blocks (same function for both members, so the comparison is symmetric). Alignment QC as Amendment 1
(NCC0 >= 0.80 and best integer shift 0 on the 0.7 mm grid), image-only. Output: <HDD>/blocks_luna25/<aid>.npz (compressed).
usage: ~/nlst/venv/bin/python crop_luna25.py data/pairs_luna25.csv data/luna25_checks.csv"""
import os, sys, shutil, time
import numpy as np, pandas as pd, SimpleITK as sitk
sys.path.insert(0, os.path.expanduser("~/nlst"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocks import client, download, read_series, cut
from common import RAW, HDD, HOME, log
from crop_pairs import resample07, ncc_shift, hdr, free_gb

LB = f"{HOME}/paper_pathology/data/luna25/luna25_nodule_blocks"
OUT = f"{HDD}/blocks_luna25"


def block_img(b, md):
    im = sitk.GetImageFromArray(b.astype(np.int16)); im.SetSpacing([float(v) for v in md["spacing"][::-1]])
    im.SetOrigin([float(v) for v in md["origin"][::-1]]); return im  # identity direction (axial OPA series)


if __name__ == "__main__":
    P = pd.read_csv(sys.argv[1], dtype={"PatientID": str}); OUTC = sys.argv[2]
    os.makedirs(RAW, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    done = set(pd.read_csv(OUTC).series) if os.path.exists(OUTC) else set()
    c = client(); t0 = time.time(); todo = [s for s in P.series.unique() if s not in done]
    log(f"luna25 crop start: {len(todo)} original series, {P.series.isin(todo).sum()} nodules")
    for i, s in enumerate(todo):
        g = P[P.series == s]; alt = g.alt.iloc[0]; dest = os.path.join(RAW, alt)
        fh = free_gb("/media/smart/LUNG_HDD1"); need = float(g.alt_mb.iloc[0]) / 1e3 + 0.01 * len(g)
        if fh - need < 12:
            log(f"luna25 STOP disk: LUNG_HDD1 {fh:.1f} GB free"); sys.exit(2)
        try:
            download(c, [alt], RAW); ai, _ = read_series(dest); h = hdr(dest)
        except Exception as e:
            log(f"luna25 FAIL read {s[-10:]} {repr(e)[:200]}"); shutil.rmtree(dest, ignore_errors=True); continue
        rows = []
        for r in g.itertuples():
            w = (r.x, r.y, r.z)
            bo = np.load(f"{LB}/image/{r.aid}.npy"); mo = np.load(f"{LB}/metadata/{r.aid}.npy", allow_pickle=True).item()
            ba, ma = cut(ai, w)
            if ba is None: rows.append(dict(aid=r.aid, series=s, ok=False)); continue
            so = resample07(block_img(bo, mo), w); sa = resample07(block_img(ba, ma), w); c0, cb, sh = ncc_shift(so, sa)
            np.savez_compressed(f"{OUT}/{r.aid}.npz", alt=ba, sp_alt=ma["spacing"], org_alt=ma["origin"], in_alt=ma["inside"], seg_orig=so, seg_alt=sa)
            rows.append(dict(aid=r.aid, series=s, ok=True, ncc0=c0, ncc_best=cb, best_shift="/".join(map(str, sh)), inside_alt=bool(ma["inside"]),
                             sp_orig="/".join(f"{v:.4f}" for v in mo["spacing"]), sp_alt="/".join(f"{v:.4f}" for v in ma["spacing"]),
                             org_diff_mm=float(np.abs(np.asarray(mo["origin"]) - ma["origin"]).max()), alt_nslices=ai.GetSize()[2], **h))
        pd.DataFrame(rows).to_csv(OUTC, mode="a", header=not os.path.exists(OUTC), index=False)
        shutil.rmtree(dest)
        if (i + 1) % 25 == 0 or i < 3:
            log(f"luna25 crop {i + 1}/{len(todo)} ncc0 {np.nanmean([x.get('ncc0', np.nan) for x in rows]):.3f} {time.time() - t0:.0f}s free {fh:.0f} GB")
    log("luna25 crop done")

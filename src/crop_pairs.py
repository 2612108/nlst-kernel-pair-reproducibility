"""Step 2: for every original series of a pair table, stream the alternate-kernel series from IDC, cut both members of each pair
with the unchanged paper-1 cut() (~/nlst/blocks.py) at the same world point, plus the 0.7 mm segmenter block (paper-2 resample()),
check the pipeline (P1: re-cut original == existing block; P2: NCC/shift between members) and delete the raw series.
Output per nodule: <HDD>/blocks/<aid>.npz (orig, alt native blocks; their metadata; seg_orig, seg_alt). Resumable.
usage: ~/nlst/venv/bin/python crop_pairs.py <pairs_csv> <checks_csv>"""
import os, sys, shutil, glob, time, json
import numpy as np, pandas as pd, pydicom, SimpleITK as sitk
sys.path.insert(0, os.path.expanduser("~/nlst"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocks import client, download, read_series, cut  # unchanged paper-1 functions
from common import RAW, BLK, NLST_VOL, NLST_BLK, log

ISO, N = 0.7, 64  # ~/paper_seg/prep_lidc.py


def resample07(img, centre):  # ~/paper_seg/prep_lidc.py resample(), linear, default -1024
    ref = sitk.Image([N] * 3, img.GetPixelIDValue()); ref.SetSpacing([ISO] * 3)
    ref.SetOrigin([float(centre[i] - ISO * (N - 1) / 2) for i in range(3)])
    return sitk.GetArrayFromImage(sitk.Resample(img, ref, sitk.Transform(), sitk.sitkLinear, -1024)).astype(np.int16)


def ncc_shift(a, b, r=3):
    a = np.clip(a.astype(np.float32), -1000, 400); b = np.clip(b.astype(np.float32), -1000, 400); best = (-2, None); c0 = None
    for dz in range(-r, r + 1):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                sa = a[r + dz:N - r + dz, r + dy:N - r + dy, r + dx:N - r + dx]; sb = b[r:N - r, r:N - r, r:N - r]
                x = sa - sa.mean(); y = sb - sb.mean(); c = float((x * y).sum() / (np.sqrt((x * x).sum() * (y * y).sum()) + 1e-6))
                if (dz, dy, dx) == (0, 0, 0): c0 = c
                if c > best[0]: best = (c, (dz, dy, dx))
    return c0, best[0], best[1]


def hdr(folder):
    fs = sorted(glob.glob(f"{folder}/*.dcm")); d = pydicom.dcmread(fs[0], stop_before_pixels=True)
    z = []
    for f in fs:  # slice positions, to flag non-uniform spacing (amendment 1; flag only, QC rule unchanged)
        try: z.append(float(pydicom.dcmread(f, stop_before_pixels=True, specific_tags=["ImagePositionPatient"]).ImagePositionPatient[2]))
        except Exception: pass
    dz = np.diff(np.sort(np.unique(np.round(z, 3)))) if len(z) > 2 else np.array([np.nan])
    return dict(alt_for=str(d.get("FrameOfReferenceUID", "")), alt_kernel=str(d.get("ConvolutionKernel", "")),
                alt_thk_hdr=float(d.get("SliceThickness", np.nan) or np.nan),
                alt_dz_nonuniform=bool(np.nanmax(dz) - np.nanmin(dz) > 0.05 * np.nanmedian(dz)) if len(dz) else True)


def free_gb(path):
    st = os.statvfs(path); return st.f_bavail * st.f_frsize / 1e9


if __name__ == "__main__":
    P = pd.read_csv(sys.argv[1], dtype={"PatientID": str}); OUTC = sys.argv[2]
    os.makedirs(RAW, exist_ok=True); os.makedirs(BLK, exist_ok=True)
    done = set(pd.read_csv(OUTC).series) if os.path.exists(OUTC) else set()
    c = client(); t0 = time.time(); todo = [s for s in P.series.unique() if s not in done]
    log(f"crop start: {len(todo)} original series, {P.series.isin(todo).sum()} nodules")
    for i, s in enumerate(todo):
        g = P[P.series == s]; alt = g.alt.iloc[0]; assert (g.alt == alt).all()
        dest = os.path.join(RAW, alt)
        need = float(g.alt_mb.iloc[0]) / 1e3 + 0.1 * len(g)
        fh, fu = free_gb("/media/smart/LUNG_HDD1"), free_gb("/media/smart/USB_SSD")
        if fh - need < 10 or fu < 10:
            log(f"STOP disk: LUNG_HDD1 {fh:.1f} GB, USB_SSD {fu:.1f} GB free, need {need:.1f} GB"); sys.exit(2)
        try:
            download(c, [alt], RAW)
            ai, _ = read_series(dest); h = hdr(dest)
            oi = sitk.ReadImage(f"{NLST_VOL}/{s}.nii.gz")
        except Exception as e:
            log(f"FAIL read {s[-10:]} {repr(e)[:200]}"); shutil.rmtree(dest, ignore_errors=True); continue
        rows = []
        for r in g.itertuples():
            w = (r.x, r.y, r.z)
            bo, mo = cut(oi, w); ba, ma = cut(ai, w)
            if bo is None or ba is None: rows.append(dict(aid=r.aid, series=s, ok=False)); continue
            ex = np.load(f"{NLST_BLK}/image/{r.aid}.npy")
            so = resample07(oi, w); sa = resample07(ai, w); c0, cb, sh = ncc_shift(so, sa)
            np.savez(f"{BLK}/{r.aid}.npz", orig=bo, alt=ba, seg_orig=so, seg_alt=sa,
                     sp_orig=mo["spacing"], sp_alt=ma["spacing"], org_orig=mo["origin"], org_alt=ma["origin"],
                     ci_orig=mo["center_index"], ci_alt=ma["center_index"], in_alt=ma["inside"])
            rows.append(dict(aid=r.aid, series=s, ok=True, p1_equal=bool(ex.shape == bo.shape and np.array_equal(ex, bo)),
                             p1_maxdiff=int(np.abs(ex.astype(np.int32) - bo).max()) if ex.shape == bo.shape else -1,
                             ncc0=c0, ncc_best=cb, best_shift="/".join(map(str, sh)), inside_alt=bool(ma["inside"]),
                             sp_orig="/".join(f"{v:.4f}" for v in mo["spacing"]), sp_alt="/".join(f"{v:.4f}" for v in ma["spacing"]),
                             alt_nslices=ai.GetSize()[2], orig_nslices=oi.GetSize()[2], **h))
        pd.DataFrame(rows).to_csv(OUTC, mode="a", header=not os.path.exists(OUTC), index=False)
        shutil.rmtree(dest)  # this alternate series only
        log(f"crop {i + 1}/{len(todo)} {s[-10:]} nodules {len(g)} ncc0 {np.mean([x.get('ncc0', np.nan) for x in rows]):.3f} {time.time() - t0:.0f}s")
    log("crop done")

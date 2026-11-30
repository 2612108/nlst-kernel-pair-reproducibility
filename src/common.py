"""Shared paths and rules for paper 7 (paired-kernel reproducibility of nodule malignancy AI in NLST)."""
import os
HOME = os.path.expanduser("~")
P7 = f"{HOME}/paper7"
DATA = f"{P7}/data"                      # per-nodule tables (git-ignored)
HDD = "/media/smart/LUNG_HDD1/paper7"    # large files only here (/ is nearly full)
RAW = f"{HDD}/raw"; BLK = os.environ.get("P7_BLK", f"{HDD}/blocks")  # P7_BLK: separate block dir per substudy (same aid in several pair tables)
NLST_VOL = "/media/smart/USB_SSD/nlst/volumes"   # original (annotated) series as NIfTI, written by ~/nlst/fetch_ct.py
NLST_BLK = f"{HOME}/nlst/blocks"                 # existing original-series blocks
META = f"{HOME}/paper_fm/feats/nlst_meta.csv"
LOG = f"{P7}/logs/progress.txt"

# Prespecified kernel families (protocol section 4). Vendor names from the NLST SeriesDescription field 5.
SOFT = {"STANDARD", "B30f", "B31f", "B", "C", "FC10", "FC11", "FC01", "FC02", "SOFT"}
SHARP = {"BONE", "LUNG", "B50f", "B60f", "B70f", "B80f", "D", "FC51", "FC30", "FC53", "EXPERIMENTAL7"}


def family(k):
    return "soft" if k in SOFT else ("sharp" if k in SHARP else "other")


def parse_desc(s):
    """NLST SeriesDescription: round,type,vendor,model,kernel,FOV,thickness,kVp,mA,..."""
    f = str(s).split(",") + [""] * 11
    return dict(round=f[0], typ=f[1], man=f[2], model=f[3], kernel=f[4], fov=f[5], thk=f[6], kvp=f[7], ma=f[8])


def log(msg):
    import time
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f: f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n")
    print(msg, flush=True)

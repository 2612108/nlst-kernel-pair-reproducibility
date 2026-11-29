"""Visual alignment check (protocol 5, P2): centre axial / coronal slices of both members (0.7 mm blocks) for n random pairs.
usage: ~/paper_fm/venv/bin/python visual_check.py <checks_csv> <out_png> [n]"""
import sys, os
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BLK
C = pd.read_csv(sys.argv[1]); C = C[C.ok]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
R = C.sample(min(n, len(C)), random_state=0)
f, ax = plt.subplots(len(R), 4, figsize=(8, 2 * len(R)))
for i, r in enumerate(R.itertuples()):
    z = np.load(f"{BLK}/{r.aid}.npz")
    for j, (k, v) in enumerate((("orig", 0), ("alt", 0), ("orig", 1), ("alt", 1))):
        b = z[f"seg_{k}"]; im = b[32] if v == 0 else b[:, 32]
        ax[i, j].imshow(np.clip(im, -1000, 400), cmap="gray", vmin=-1000, vmax=400, origin="lower" if v else "upper")
        ax[i, j].axhline(32, color="r", lw=.3); ax[i, j].axvline(32, color="r", lw=.3); ax[i, j].set_xticks([]); ax[i, j].set_yticks([])
        ax[i, j].set_title(f"{k} {'ax' if v == 0 else 'cor'} ncc {r.ncc0:.2f}" if j == 0 else f"{k} {'ax' if v == 0 else 'cor'}", fontsize=6)
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=110); print("saved", sys.argv[2])

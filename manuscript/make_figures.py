"""Figures 1-3 from aggregate results JSON only (no images, no per-nodule rows):
  Figure_1  study flowchart (primary kernel pairs, LUNA25 kernel pairs, thickness pairs)
  Figure_2  forest plot of D = flip(model) - flip(size) with 95% CI, margin +2 pp
  Figure_3  where flips occur (size category; distance from threshold and label) and Bland-Altman summary of logit agreement
Writes figures/Figure_N.{png,tif,eps}. usage: ~/paper_fm/venv/bin/python manuscript/make_figures.py"""
import os, sys, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import fill_values as F

OUT = f"{H}/figures"; os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6})
C_AI, C_SZ, C_4, GREY = "#0072B2", "#E69F00", "#009E73", "#7f7f7f"  # Okabe-Ito (colour-blind safe)


def save(fig, n):
    for ext, kw in (("png", dict(dpi=300)), ("tif", dict(dpi=600, pil_kwargs={"compression": "tiff_lzw"})), ("eps", {})):
        fig.savefig(f"{OUT}/Figure_{n}.{ext}", bbox_inches="tight", **kw)
    plt.close(fig)


# ---------------- Figure 1: flowchart ----------------
def box(ax, x, y, w, h, text, bold=False, fc="white"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.01,rounding_size=0.02", fc=fc, ec="black", lw=0.7))
    ax.text(x, y, text, ha="center", va="center", fontsize=6.8, fontweight="bold" if bold else "normal", wrap=True)


def arrow(ax, x0, y0, x1, y1):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.7, color="black", shrinkA=0, shrinkB=0))


def fig1():
    fp, lu, th, cc = F.FP["flow"], F.LU["flow"], F.TH["flow"], F.CC
    fig, ax = plt.subplots(figsize=(7.4, 5.2)); ax.set_xlim(-0.045, 1.0); ax.set_ylim(0, 1); ax.axis("off")
    cols = [
        ("Primary cohort: NLST kernel pairs", f"{cc['independent_nodules_eligible']} independent\nNLST nodules\n(LUNA25 participants\nexcluded)",
         f"No second kernel\nfrom the same\nacquisition: {cc['independent_nodules_eligible'] - fp['eligible_pairs']}",
         f"Soft–sharp kernel pairs\n{fp['eligible_pairs']} nodules\n{cc['primary_kernel_pairs']['patients']} participants",
         f"Excluded:\nnot in second\nseries, {fp['excluded_alt_does_not_contain_nodule']}\nalignment, {fp['excluded_misaligned_qc']}",
         f"Analyzed: {fp['analysed']} nodules\n({fp['analysed_malignant']} malignant)\n{fp['analysed_patients']} participants"),
        ("Supportive: LUNA25 kernel pairs", "LUNA25 training set\n(6163 annotations,\n2120 participants)", None,
         f"Different-kernel pairs\n{lu['eligible_pairs']} nodule\nannotations",
         f"Excluded:\nnot in second\nseries, {lu['excluded_alt_does_not_contain_nodule']}\nalignment, {lu['excluded_misaligned_qc']}",
         f"Analyzed: {lu['analysed']} pairs\n({lu['malignant']} malignant)\n{lu['patients']} participants\n(out-of-fold scores)"),
        ("Supportive: NLST thickness pairs", f"{cc['independent_nodules_eligible']} independent\nNLST nodules", None,
         f"Same kernel,\ndifferent slice\nthickness: {th['eligible_pairs']} nodules",
         f"Excluded:\nnot in second\nseries, {th['excluded_alt_does_not_contain_nodule']}\nalignment, {th['excluded_misaligned_qc']}",
         f"Analyzed: {th['analysed']} pairs\n({th['malignant']} malignant)\n{th['patients']} participants"),
    ]
    xs = [0.16, 0.49, 0.81]; w = 0.2; we = 0.12
    for x, (title, top, excl1, pairs, excl2, final) in zip(xs, cols):
        xm, xe = x - 0.06, x + 0.095
        ax.text(x, 0.975, title.replace(": ", ":\n"), ha="center", va="center", fontsize=7.6, fontweight="bold")
        box(ax, xm, 0.84, w, 0.12, top)
        arrow(ax, xm, 0.78, xm, 0.62)
        if excl1:
            arrow(ax, xm, 0.70, xe - (we + 0.02) / 2, 0.70); box(ax, xe, 0.70, we + 0.02, 0.09, excl1, fc="#f2f2f2")
        box(ax, xm, 0.56, w, 0.12, pairs)
        arrow(ax, xm, 0.50, xm, 0.27)
        arrow(ax, xm, 0.385, xe - we / 2, 0.385); box(ax, xe, 0.385, we, 0.13, excl2, fc="#f2f2f2")
        box(ax, xm, 0.17, w + 0.02, 0.2, final, bold=True)
    save(fig, 1)


# ---------------- Figure 2: forest plot ----------------
def fig2():
    fp, sx, lu, th = F.FP, F.SX, F.LU, F.TH
    sm = fp["secondary_models_vs_LR6"]; vv = sx["flip_by_vendor"]
    rows = [("NLST kernel pairs (primary cohort)", None),
            (f"CNN vs size ≥ 6 mm (primary endpoint; n = {fp['flow']['analysed']})", fp["primary"]),
            (f"  Excluding pilot nodules (n = {fp['sensitivity_analyses']['excluding_pilot_nodules']['N']})", fp["sensitivity_analyses"]["excluding_pilot_nodules"]),
            (f"FMCIB probe vs size ≥ 6 mm", sm["fmcib"]), (f"CT-FM probe vs size ≥ 6 mm", sm["ctfm"]),
            (f"Brock model vs size ≥ 6 mm (n = {sm['brock']['F']['N']})", sm["brock"]),
            (f"CNN vs four-category size", fp["cnn_vs_lr4cat"]),
            ("Public LUNA25 baseline vs size ≥ 6 mm (post hoc)", json.load(open(f"{os.path.dirname(H)}/results/pubbase.json"))["primary"]["pub3d"]["vs_size"]),
            (f"  GE scanners (n = {vv['GE']['D_cnn_minus_lr6']['N']})", vv["GE"]["D_cnn_minus_lr6"]),
            (f"  Siemens scanners (n = {vv['SE']['D_cnn_minus_lr6']['N']})", vv["SE"]["D_cnn_minus_lr6"]),
            (f"  Philips scanners (n = {vv['PH']['D_cnn_minus_lr6']['N']})", vv["PH"]["D_cnn_minus_lr6"]),
            ("LUNA25 kernel pairs (out-of-fold)", None),
            (f"CNN vs size ≥ 6 mm (n = {lu['primary_contrast']['N']})", lu["primary_contrast"]),
            (f"CNN vs four-category size", lu["cnn_vs_lr4cat"]),
            ("NLST thickness pairs", None),
            (f"CNN vs size ≥ 6 mm (n = {th['primary_contrast']['N']})", th["primary_contrast"])]
    fig, ax = plt.subplots(figsize=(7.2, 4.8)); n = len(rows); yt, yl = [], []
    for i, (lab, r) in enumerate(rows):
        y = n - i; yt.append(y); yl.append(lab)
        if r is None: continue
        d, lo, hi = 100 * r["D"], 100 * r["ci95"][0], 100 * r["ci95"][1]
        prim = i == 1
        ax.plot([lo, hi], [y, y], color="black", lw=0.9)
        ax.plot(d, y, marker="D" if prim else "s", ms=6 if prim else 4.5, color=C_AI if prim else "black", zorder=3)
        ax.text(1.03, y, f"{d:+.2f} ({lo:.2f}, {hi:.2f})".replace("-", "−"), ha="left", va="center", fontsize=7, transform=ax.get_yaxis_transform(), clip_on=False)
    ax.set_yticks(yt); ax.set_yticklabels(yl, fontsize=7.2); ax.tick_params(axis="y", length=0)
    for t, (lab, r) in zip(ax.get_yticklabels(), rows):
        if r is None: t.set_fontweight("bold")
    ax.axvline(0, color=GREY, lw=0.7); ax.axvline(2, color="#D55E00", lw=0.8, ls="--")
    ax.text(2.15, n + 0.8, "Margin +2 pp", color="#D55E00", fontsize=7, va="center")
    ax.text(1.03, n + 0.8, "D, pp (95% CI)", fontsize=7.2, fontweight="bold", va="center", transform=ax.get_yaxis_transform(), clip_on=False)
    ax.set_xlim(-4, 12.8); ax.set_ylim(0.4, n + 1.2)
    ax.set_xticks([-4, -2, 0, 2, 4, 6, 8, 10, 12]); ax.spines[["left", "top", "right"]].set_visible(False)
    ax.set_xlabel("Difference in flip proportion, model minus size decision (pp)", fontsize=7.6)
    ax.text(-0.2, 0.55, "← model flips less", fontsize=6.8, color=GREY, ha="right")
    ax.text(0.2, 0.55, "model flips more →", fontsize=6.8, color=GREY, ha="left")
    save(fig, 2)


# ---------------- Figure 3: where flips occur; agreement ----------------
def fig3():
    fp, lu, th = F.FP, F.LU, F.TH; fb = fp["flips_by"]
    fig = plt.figure(figsize=(7.2, 5.6)); gs = fig.add_gridspec(2, 2, hspace=0.55, wspace=0.3, height_ratios=[1.15, 1])
    axs = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, :])]
    # a: by size category of the annotated member
    ax = axs[0]; cats = [("2 (<6 mm)", "<6"), ("3 (6-<8)", "6–<8"), ("4A (8-<15)", "8–<15"), ("4B (>=15)", "≥15")]
    for j, (key, c) in enumerate([("cnn", C_AI), ("lr6", C_SZ), ("lr4cat", C_4)]):
        vals = [100 * fb["size_category_original"][k][key] / fb["size_category_original"][k]["N"] for k, _ in cats]
        ax.bar([i + (j - 1) * 0.26 for i in range(4)], vals, width=0.24, color=c, edgecolor="white", lw=0.5,
               label={"cnn": "CNN", "lr6": "Size ≥ 6 mm", "lr4cat": "Size category"}[key])
    ax.set_xticks(range(4)); ax.set_xticklabels([f"{c}\n(n = {fb['size_category_original'][k]['N']})" for k, c in cats], fontsize=6.6)
    ax.set_xlabel("Mean diameter, annotated member (mm)", fontsize=7); ax.set_ylabel("Nodules with a flip (%)", fontsize=7.4)
    ax.legend(frameon=False, fontsize=6.4, loc="upper right"); ax.set_title("a", loc="left", fontweight="bold")
    # b: by distance from threshold and by label (CNN vs size >= 6 mm)
    ax = axs[1]; dist = fb["cnn_logit_distance_from_threshold"]; lab = fb["label"]
    groups = [("≤ 1", dist["<=1"]), ("> 1", dist[">1"]), ("Malignant", lab["malignant"]), ("Benign", lab["benign"])]
    for j, (key, c) in enumerate([("cnn", C_AI), ("lr6", C_SZ)]):
        ax.bar([i + (j - 0.5) * 0.36 for i in range(4)], [100 * g[key] / g["N"] for _, g in groups], width=0.34, color=c, edgecolor="white", lw=0.5,
               label="CNN" if key == "cnn" else "Size ≥ 6 mm")
    ax.set_xticks(range(4)); ax.set_xticklabels([f"{n}\n(n = {g['N']})" for n, g in groups], fontsize=6.6)
    ax.axvline(1.5, color=GREY, lw=0.5, ls=":")
    ax.set_xlabel("Logit distance from threshold  |  Reference label", fontsize=7); ax.set_ylabel("Nodules with a flip (%)", fontsize=7.4)
    ax.legend(frameon=False, fontsize=6.4, loc="upper right"); ax.set_title("b", loc="left", fontweight="bold")
    # c: Bland-Altman summary (mean difference and 95% limits of agreement of logits)
    ax = axs[2]; ag = fp["agreement"]
    items = [("CNN, NLST kernel", ag["cnn"]["mean_dlogit_sharp_minus_soft"], ag["cnn"]["loa"], C_AI),
             ("FMCIB, NLST kernel", ag["fmcib"]["mean_dlogit_sharp_minus_soft"], ag["fmcib"]["loa"], "black"),
             ("CT-FM, NLST kernel", ag["ctfm"]["mean_dlogit_sharp_minus_soft"], ag["ctfm"]["loa"], "black"),
             ("CNN, LUNA25 kernel", lu["agreement_sharp_minus_soft"]["cnn"]["mean_diff_2_minus_1"], lu["agreement_sharp_minus_soft"]["cnn"]["loa"], C_AI),
             ("CNN, NLST thickness", th["agreement_thick_minus_thin"]["cnn"]["mean_diff_2_minus_1"], th["agreement_thick_minus_thin"]["cnn"]["loa"], C_AI)]
    for i, (n, mdiff, loa, c) in enumerate(items):
        y = len(items) - i; ax.plot(loa, [y, y], color=c, lw=1.2); ax.plot(mdiff, y, "o", color=c, ms=4)
        for v in loa: ax.plot([v, v], [y - 0.15, y + 0.15], color=c, lw=1.0)
    ax.axvline(0, color=GREY, lw=0.6); ax.set_yticks(range(len(items), 0, -1)); ax.set_yticklabels([x[0] for x in items], fontsize=7)
    ax.set_xlabel("Logit difference between members, sharp − soft (thickness pairs: thick − thin); mean and 95% limits of agreement", fontsize=7); ax.set_title("c", loc="left", fontweight="bold")
    ax.set_xlim(-1.8, 1.9)
    for a in axs: a.spines[["top", "right"]].set_visible(False); a.tick_params(labelsize=6.6)
    save(fig, 3)


# ---------------- Figure 4: operating-point sweep (Amendment 3, post hoc) ----------------
def fig4():
    sw = json.load(open(f"{os.path.dirname(H)}/results/pubbase.json"))["sweep"]
    models = [("cnn", "CNN (index model)", C_AI), ("fmcib", "FMCIB probe", "#CC79A7"), ("ctfm", "CT-FM probe", "#009E73"),
              ("pub3d", "LUNA25 baseline (public, post hoc)", "#D55E00")]
    fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.0), sharex=True, sharey=True)
    ymax = max(100 * v["ci95"][1] for k, _, _ in models + [("size", "", "")] for v in sw[k])
    def curve(ax, k, c, lab, lw):
        r = sw[k]; x = [100 * v["target_positive_rate"] for v in r]
        ax.fill_between(x, [100 * v["ci95"][0] for v in r], [100 * v["ci95"][1] for v in r], color=c, alpha=0.18, lw=0, rasterized=True, zorder=1)
        ax.plot(x, [100 * v["flip"] for v in r], color=c, lw=lw, label=lab, zorder=3)
        fp = sw["frozen_points"][k]
        ax.plot(100 * fp["positive_rate"], 100 * fp["flip"], "s" if k == "size" else "o", ms=6, mfc=c, mec="white", mew=0.8, zorder=4)
    for ax, (k, lab, c), t in zip(axs.flat, models, "abcd"):
        curve(ax, "size", C_SZ, "Mean diameter (size)", 1.6); curve(ax, k, c, lab, 1.8)
        ax.set_title(t, loc="left", fontweight="bold"); ax.legend(frameon=False, fontsize=6.6, loc="upper left")
        ax.set_xlim(5, 95); ax.set_ylim(0, ymax * 1.25); ax.grid(axis="y", color="#e6e6e6", lw=0.5); ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False); ax.tick_params(labelsize=6.8)
    for ax in axs[1]: ax.set_xlabel("Positive rate on the annotated member (%)", fontsize=7.4)
    for ax in axs[:, 0]: ax.set_ylabel("Nodules with a flip (%)", fontsize=7.4)
    fig.tight_layout()
    save(fig, 4)


if __name__ == "__main__":
    fig1(); fig2(); fig3()
    if os.path.exists(f"{os.path.dirname(H)}/results/pubbase.json"): fig4()
    print("figures written to", OUT)

"""Write notes/secondary_report.md from results/secondary_*.json and results/fix_arm.json (every number is read from JSON).
Sections whose JSON does not exist yet are listed as pending."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P7
pc = lambda x: "NA" if x is None else f"{100 * x:.1f}%"
pp = lambda x: "NA" if x is None else f"{100 * x:+.2f} pp"
ld = lambda n: json.load(open(f"{P7}/results/{n}.json")) if os.path.exists(f"{P7}/results/{n}.json") else None
rt = lambda r: f"{r['n']}/{r['N']} = {pc(r['rate'])} (95% CI {pc(r['ci95'][0])}–{pc(r['ci95'][1])})"
df = lambda d: (f"D {pp(d['D'])} (95% CI {pp(d['ci95'][0])} to {pp(d['ci95'][1])}); McNemar {d['mcnemar_discordant_ai_only']} vs "
                f"{d['mcnemar_discordant_size_only']}, P = {d['mcnemar_exact_p']:.3g}; NI (+2 pp) {'met' if d['noninferior_margin_2pp'] else 'not met'}; {d['direction']}")
ag = lambda a: f"median |diff| {a['median_abs_diff']:.3f}, mean {a['mean_diff_2_minus_1']:+.3f}, LoA {a['loa'][0]:+.3f} to {a['loa'][1]:+.3f}, ICC(2,1) {a['icc21']:.3f} (n={a['n']})"
L = ["# Secondary analyses report (bài 7)", "", "Protocol_v1 + Amendments 1–2. Frozen thresholds (results/frozen.json) and the primary endpoint unchanged.",
     "Sources: results/secondary_primary_extra.json, secondary_thickness.json, secondary_luna25.json, fix_arm.json "
     "(src/analyze_secondary.py, src/fix_arm.py). Patient-level bootstrap 2000, seed 0.", ""]

E = ld("secondary_primary_extra")
L += ["## A. Primary cohort, further secondary analyses (protocol 7.4, 7.6; N = %s pairs)" % (E["N"] if E else "NA")]
if E:
    L += ["", "### Flips by vendor (H4, descriptive)", "| Vendor | CNN flip | Size ≥6 mm flip | D (CNN − size) |", "|---|---|---|---|"]
    for v, d in E["flip_by_vendor"].items():
        dd = d["D_cnn_minus_lr6"]
        L.append(f"| {v} | {rt(d['cnn'])} | {rt(d['lr6'])} | " + (f"{pp(dd['D'])} ({pp(dd['ci95'][0])} to {pp(dd['ci95'][1])})" if dd else "N < 100, not estimated") + " |")
    L += [f"- Chi-square test of CNN flip rate across vendors with N >= 100: P = {E['cnn_flip_vendor_chi2_p']:.3g} (descriptive, not adjusted).", "",
          "### Flips by kernel pair (pairs with N >= 30)", "| Kernel pair | CNN flip | Size ≥6 mm flip |", "|---|---|---|"]
    for k, d in E["flip_by_kernel_pair_n>=30"].items(): L.append(f"| {k} | {rt(d['cnn'])} | {rt(d['lr6'])} |")
    L += ["", "### Kernel-conditional (Mondrian) conformal rule-out, alpha = 5% (patient-level 5-fold cross-fit within the paired cohort)",
          "Miss rate = malignant nodules ruled out; specificity = benign nodules ruled out.", "",
          "| Model | Threshold scheme | Miss soft | Miss sharp | Spec soft | Spec sharp | Decision flip |", "|---|---|---|---|---|---|---|"]
    for m, d in E["mondrian_conformal_alpha_0.05"].items():
        for s in ("frozen_global", "pooled_conformal", "mondrian_by_family"):
            x = d[s]
            L.append(f"| {m} | {s} | {pc(x['soft']['miss_rate']['rate'])} ({pc(x['soft']['miss_rate']['ci95'][0])}–{pc(x['soft']['miss_rate']['ci95'][1])}) | "
                     f"{pc(x['sharp']['miss_rate']['rate'])} ({pc(x['sharp']['miss_rate']['ci95'][0])}–{pc(x['sharp']['miss_rate']['ci95'][1])}) | "
                     f"{pc(x['soft']['spec']['rate'])} | {pc(x['sharp']['spec']['rate'])} | {pc(x['flip']['rate'])} |")
else: L.append("- pending")

T = ld("secondary_thickness")
L += ["", "## B. Thickness substudy (protocol 3.3; same kernel, different slice thickness; descriptive)"]
if T:
    f = T["flow"]; p = T["primary_contrast"]
    L += [f"- Flow: eligible {f['eligible_pairs']}, cropped {f['cropped']}, alternate lacks nodule {f['excluded_alt_does_not_contain_nodule']}, "
          f"alignment QC {f['excluded_misaligned_qc']}; analysed {f['analysed']} ({f['malignant']} malignant, {f['patients']} patients).",
          f"- Thickness combinations (mm): {f['thickness_combos_mm']}; kernels {f['kernels']}; vendors {f['vendor']}.",
          f"- Pipeline checks: {T['pipeline_checks']}",
          f"- CNN flip {rt(p['F_CNN'])}; size ≥6 mm flip {rt(p['F_LR6'])}; {df(p)}."]
    for k, v in T["models_vs_LR6"].items(): L.append(f"- {k}: flip {rt(v['F'])}; {df(v)}.")
    L += [f"- Lung-RADS 4-category size flip {rt(T['lungrads_4cat_flip'])}.",
          f"- CNN flip by label: malignant {rt(T['cnn_flip_label']['malignant'])}; benign {rt(T['cnn_flip_label']['benign'])}."]
    for k, a in T["agreement_thick_minus_thin"].items(): L.append(f"- Agreement {k} logit (thick − thin): {ag(a)}.")
    L.append(f"- Mean diameter (thick − thin, mm): {ag(T['seg_mean_diameter_thick_minus_thin'])}.")
    for k, a in T["auc_thin_vs_thick"].items():
        L.append(f"- {k}: AUC thin {a['auc_1']:.3f}, thick {a['auc_2']:.3f}, ΔAUC {a['dauc_2_minus_1']:+.4f} ({a['ci95'][0]:+.4f} to {a['ci95'][1]:+.4f}); "
                 f"sensitivity thin {pc(a['sens_thin'])}, thick {pc(a['sens_thick'])}.")
    for v, d in T["flip_by_vendor"].items(): L.append(f"- Vendor {v}: CNN {rt(d['cnn'])}; size {rt(d['lr6'])}.")
else: L.append("- pending (crop/score not finished)")

U = ld("secondary_luna25")
L += ["", "## C. LUNA25 kernel pairs, out-of-fold CNN (protocol 3.2)"]
if U:
    f = U["flow"]; p = U["primary_contrast"]
    L += [f"- Flow: eligible {f['eligible_pairs']}, cropped {f['cropped']}, not cropped {f['not_cropped']}, alternate lacks nodule "
          f"{f['excluded_alt_does_not_contain_nodule']}, alignment QC {f['excluded_misaligned_qc']}; analysed {f['analysed']} ({f['malignant']} malignant, {f['patients']} patients).",
          f"- Vendors {f['vendor']}; kernel combinations {f['kernel_combos']}.", f"- Pipeline checks: {U['pipeline_checks']}",
          f"- CNN (OOF) flip {rt(p['F_CNN'])}; size ≥6 mm flip {rt(p['F_LR6'])}; {df(p)}.",
          f"- Lung-RADS 4-category flip {rt(U['lungrads_4cat_flip'])}; CNN vs 4-category: {df(U['cnn_vs_lr4cat'])}.",
          f"- CNN flip by label: malignant {rt(U['cnn_flip_label']['malignant'])}; benign {rt(U['cnn_flip_label']['benign'])}; "
          f"original logit > 1 from threshold {rt(U['cnn_flip_far_from_threshold'])}.",
          f"- Agreement CNN logit (sharp − soft): {ag(U['agreement_sharp_minus_soft']['cnn'])}; diameter (mm): {ag(U['agreement_sharp_minus_soft']['seg_mean_diameter_mm'])}.",
          f"- AUC soft {U['auc_soft_vs_sharp']['auc_1']:.3f}, sharp {U['auc_soft_vs_sharp']['auc_2']:.3f}, ΔAUC {U['auc_soft_vs_sharp']['dauc_2_minus_1']:+.4f} "
          f"({U['auc_soft_vs_sharp']['ci95'][0]:+.4f} to {U['auc_soft_vs_sharp']['ci95'][1]:+.4f}).",
          f"- Per seed flip: " + "; ".join(f"{t} {rt(r)}" for t, r in U["flip_per_seed"].items())]
    for v, d in U["flip_by_vendor"].items(): L.append(f"- Vendor {v}: CNN {rt(d['cnn'])}; size {rt(d['lr6'])}.")
else: L.append("- pending (unit p7_luna25: stream/crop ~2,467 alternate series, ~207 GB, then CPU out-of-fold scoring)")

X = ld("fix_arm")
L += ["", "## D. Fix arm (Amendment 2)"]
if X:
    L.append(f"- Arms: {X['arms']}; thresholds used {X['threshold_used']}; N T1 {X['N_T1']}, N T2 {X['N_T2']}.")
    for a in X["arms"]:
        s = X["secondary"][a]
        L.append(f"- {a}: T1 flip {rt(s['F_T1'])}; vs size: {df(s['D_vs_LR6'])}; AUC NLST {s['auc_T3_nlst']:.4f}, LUNA25 OOF {s['auc_T3_luna25_oof']:.4f}"
                 + (f"; T2 flip {rt(s['F_T2'])}" if "F_T2" in s else "") + ".")
    for a, e in X["E1_dF_T1_vs_A0"].items():
        e2 = X["E2_dAUC_vs_A0"][a]
        L.append(f"- {a} vs A0: ΔF {pp(e['D'])} ({pp(e['ci95'][0])} to {pp(e['ci95'][1])}), McNemar P {e['mcnemar_exact_p']:.3g}, Holm {e['holm_p']:.3g}, fewer flips {e['fewer_flips']}; "
                 f"ΔAUC NLST {e2['nlst']['dauc_2_minus_1']:+.4f} ({e2['nlst']['ci95'][0]:+.4f} to {e2['nlst']['ci95'][1]:+.4f}), LUNA25 OOF {e2['luna25_oof']['dauc_2_minus_1']:+.4f} "
                 f"({e2['luna25_oof']['ci95'][0]:+.4f} to {e2['luna25_oof']['ci95'][1]:+.4f}); H5 met {X['H5_met'][a]}.")
else: L.append("- pending (GPU unit p7_fix queued behind p6_* and p7_* units)")
L += ["", "## Not done", "- Official LUNA25 baseline (protocol 6, 'if it runs'): not run. DLCS/LIDC by kernel group (3.4): later local run after user decision."]
open(f"{P7}/notes/secondary_report.md", "w").write("\n".join(L) + "\n"); print("secondary report written")

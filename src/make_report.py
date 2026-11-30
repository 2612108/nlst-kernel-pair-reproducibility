"""Write notes/full_report.md from results/full_primary.json only (every number is read from the JSON)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P7
R = json.load(open(f"{P7}/results/full_primary.json"))
pc = lambda x: f"{100 * x:.1f}%"; pp = lambda x: f"{100 * x:+.2f} pp"
f = R["flow"]; p = R["primary"]; L = []
L += ["# Full primary run report (bài 7)", "", "Source: results/full_primary.json (src/analyze_full.py). Protocol_v1 + Amendment 1, unchanged.", "",
      "## Cohort flow",
      f"- Eligible primary pairs: {f['eligible_pairs']}; cropped {f['cropped']}; not cropped {f['not_cropped']}.",
      f"- Excluded: alternate series does not contain the nodule {f['excluded_alt_does_not_contain_nodule']}; image-only alignment QC "
      f"{f['excluded_misaligned_qc']} ({f['excluded_misaligned_series']} series).",
      f"- Analysed: {f['analysed']} nodules ({f['analysed_malignant']} malignant, {f['analysed_benign']} benign), {f['analysed_patients']} patients "
      f"({f['analysed_patients_with_malignant']} with a malignant nodule). Alternate series flagged for non-uniform spacing among analysed: "
      f"{f['alt_nonuniform_spacing_flagged_analysed']}.",
      f"- Vendors: {f['vendor']}. Kernel combinations: {f['kernel_combos']}.",
      f"- Pipeline checks (scorer): {R['pipeline_checks']}", "",
      "## Primary endpoint",
      f"- CNN rule-out flip: {p['F_CNN']['n']}/{p['F_CNN']['N']} = {pc(p['F_CNN']['rate'])} (95% CI {pc(p['F_CNN']['ci95'][0])}–{pc(p['F_CNN']['ci95'][1])}).",
      f"- Lung-RADS size flip (>= 6 mm): {p['F_LR6']['n']}/{p['F_LR6']['N']} = {pc(p['F_LR6']['rate'])} (95% CI {pc(p['F_LR6']['ci95'][0])}–{pc(p['F_LR6']['ci95'][1])}).",
      f"- D = F_CNN − F_LR = {pp(p['D'])}, patient-level bootstrap 95% CI {pp(p['ci95'][0])} to {pp(p['ci95'][1])} ({R['n_bootstrap']} resamples).",
      f"- Exact McNemar: CNN-only flips {p['mcnemar_discordant_ai_only']}, size-only flips {p['mcnemar_discordant_size_only']}, P = {p['mcnemar_exact_p']:.3g}.",
      f"- Non-inferiority (upper bound < +2 pp): {'MET' if p['noninferior_margin_2pp'] else 'NOT MET'}. Equivalence within ±2 pp: "
      f"{'yes' if p['equivalence_within_2pp'] else 'no'}. Direction rule: {p['direction']}.", "",
      "## Secondary models vs Lung-RADS size flip (Holm across the three)"]
for k, v in R["secondary_models_vs_LR6"].items():
    L.append(f"- {k}: flip {v['F']['n']}/{v['F']['N']} = {pc(v['F']['rate'])}; LR6 on same nodules {pc(v['F_LR6_same_nodules']['rate'])}; "
             f"D {pp(v['D'])} (CI {pp(v['ci95'][0])} to {pp(v['ci95'][1])}); McNemar P {v['mcnemar_exact_p']:.3g}, Holm {v['holm_p']:.3g}; "
             f"NI met: {v['noninferior_margin_2pp']}.")
l4 = R["lungrads_4cat_flip"]; c4 = R["cnn_vs_lr4cat"]
L += [f"- Lung-RADS 4-category size flip: {l4['n']}/{l4['N']} = {pc(l4['rate'])}; CNN minus 4-category: {pp(c4['D'])} (CI {pp(c4['ci95'][0])} to {pp(c4['ci95'][1])}).",
      f"- Thresholds used: {R['thresholds']} (brock set on original members by the paper-4 rule).", "", "## Agreement (sharp minus soft member)"]
for k, v in R["agreement"].items(): L.append(f"- {k}: {v}")
L += ["", "## Discrimination and operating point by kernel family (label/source confound: see protocol 3.1)"]
for k, v in R["discrimination_by_family"].items(): L.append(f"- {k}: {v}")
L += ["", "## Flips by stratum (counts: cnn, fmcib, ctfm, lr6, lr4cat)"]
for k, v in R["flips_by"].items(): L.append(f"- {k}: {v}")
L += [f"- CNN flips with original logit > 1 from threshold: {R['cnn_flip_far_from_threshold']}",
      f"- CNN flip direction: {R['cnn_flip_direction']}", f"- CNN flips by label: {R['cnn_flip_label']}", f"- LR6 flips by label: {R['lr6_flip_label']}",
      "", "## Sensitivity analyses of the primary contrast"]
for k, v in R["sensitivity_analyses"].items(): L.append(f"- {k}: {v}")
L += ["", "## Not done (as instructed)", "- Fix arm, DLCS/LIDC, LUNA25 secondary cohort, thickness substudy, LUNA25 official baseline, conformal (Mondrian) analysis beyond the per-family miss rate."]
open(f"{P7}/notes/full_report.md", "w").write("\n".join(L) + "\n"); print("written")

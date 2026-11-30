# Secondary analyses report (bài 7)

Protocol_v1 + Amendments 1–2. Frozen thresholds (results/frozen.json) and the primary endpoint unchanged.
Sources: results/secondary_primary_extra.json, secondary_thickness.json, secondary_luna25.json, fix_arm.json (src/analyze_secondary.py, src/fix_arm.py). Patient-level bootstrap 2000, seed 0.

## A. Primary cohort, further secondary analyses (protocol 7.4, 7.6; N = 1318 pairs)

### Flips by vendor (H4, descriptive)
| Vendor | CNN flip | Size ≥6 mm flip | D (CNN − size) |
|---|---|---|---|
| GE | 19/594 = 3.2% (95% CI 1.6%–5.0%) | 16/594 = 2.7% (95% CI 1.3%–4.3%) | +0.51 pp (-1.52 pp to +2.38 pp) |
| PH | 9/109 = 8.3% (95% CI 3.5%–13.5%) | 3/109 = 2.8% (95% CI 0.0%–6.0%) | +5.50 pp (+1.15 pp to +9.68 pp) |
| SE | 25/572 = 4.4% (95% CI 2.7%–6.0%) | 20/572 = 3.5% (95% CI 1.9%–5.2%) | +0.87 pp (-1.44 pp to +3.20 pp) |
| TO | 0/43 = 0.0% (95% CI 0.0%–0.0%) | 1/43 = 2.3% (95% CI 0.0%–5.6%) | N < 100, not estimated |
- Chi-square test of CNN flip rate across vendors with N >= 100: P = 0.049 (descriptive, not adjusted).

### Flips by kernel pair (pairs with N >= 30)
| Kernel pair | CNN flip | Size ≥6 mm flip |
|---|---|---|
| B30f/B50f | 25/555 = 4.5% (95% CI 2.8%–6.2%) | 20/555 = 3.6% (95% CI 2.0%–5.4%) |
| BONE/STANDARD | 9/487 = 1.8% (95% CI 0.7%–3.2%) | 10/487 = 2.1% (95% CI 0.7%–3.8%) |
| LUNG/STANDARD | 10/107 = 9.3% (95% CI 2.7%–15.0%) | 6/107 = 5.6% (95% CI 1.4%–8.9%) |
| C/D | 5/93 = 5.4% (95% CI 1.1%–10.0%) | 2/93 = 2.2% (95% CI 0.0%–5.9%) |
| FC10/FC51 | 0/38 = 0.0% (95% CI 0.0%–0.0%) | 1/38 = 2.6% (95% CI 0.0%–6.1%) |

### Kernel-conditional (Mondrian) conformal rule-out, alpha = 5% (patient-level 5-fold cross-fit within the paired cohort)
Miss rate = malignant nodules ruled out; specificity = benign nodules ruled out.

| Model | Threshold scheme | Miss soft | Miss sharp | Spec soft | Spec sharp | Decision flip |
|---|---|---|---|---|---|---|
| cnn | frozen_global | 6.4% (3.5%–9.5%) | 5.7% (3.0%–8.5%) | 70.9% | 67.8% | 4.0% |
| cnn | pooled_conformal | 5.2% (2.6%–8.0%) | 4.7% (2.5%–6.9%) | 64.9% | 60.2% | 4.2% |
| cnn | mondrian_by_family | 4.7% (2.3%–7.3%) | 5.2% (2.9%–7.6%) | 64.0% | 61.6% | 4.2% |
| fmcib | frozen_global | 4.7% (2.3%–7.5%) | 3.7% (1.6%–6.1%) | 31.1% | 29.5% | 4.7% |
| fmcib | pooled_conformal | 5.0% (2.5%–7.7%) | 4.2% (2.0%–6.8%) | 32.8% | 30.1% | 5.5% |
| fmcib | mondrian_by_family | 5.0% (2.5%–7.7%) | 4.7% (2.2%–7.5%) | 31.5% | 32.4% | 5.2% |
| ctfm | frozen_global | 6.2% (3.5%–9.0%) | 4.0% (1.9%–6.1%) | 23.2% | 21.2% | 3.1% |
| ctfm | pooled_conformal | 6.2% (3.5%–9.0%) | 3.7% (1.8%–5.8%) | 22.9% | 20.8% | 3.0% |
| ctfm | mondrian_by_family | 4.7% (2.5%–7.1%) | 4.7% (2.4%–7.1%) | 19.1% | 22.6% | 4.2% |

## B. Thickness substudy (protocol 3.3; same kernel, different slice thickness; descriptive)
- Flow: eligible 314, cropped 314, alternate lacks nodule 2, alignment QC 33; analysed 279 (74 malignant, 70 patients).
- Thickness combinations (mm): {'2.0->5.0': 218, '1.2->2.5': 50, '1.2->5.0': 7, '5.0->2.0': 3, '2.0->1.2': 1}; kernels {'B50f': 196, 'BONE': 33, 'B30f': 31, 'STANDARD': 18, 'B60f': 1}; vendors {'SE': 228, 'GE': 51}.
- Pipeline checks: {'P1b_cnn_equal_frac': 1.0, 'P1b_fmcib_equal_frac': 1.0, 'P1b_raw64_equal_frac': 1.0, 'P3_cnn_maxabs': 1.1920928955078125e-07, 'P3_cnn_frac_lt_1e-3': 1.0, 'P3_fmcib_maxabs': 0.0023368000984191895, 'P3_fmcib_frac_lt_1e-3': 0.967741935483871, 'P3_ctfm_maxabs': 0.001730114221572876, 'P3_ctfm_frac_lt_1e-3': 0.9032258064516129, 'P3_size_auto_maxabs': 0.0, 'P3_size_auto_frac_lt_1e-3': 1.0, 'n_pairs': 279, 'device': 'cpu'}
- CNN flip 35/279 = 12.5% (95% CI 8.0%–17.2%); size ≥6 mm flip 17/279 = 6.1% (95% CI 3.0%–9.4%); D +6.45 pp (95% CI +1.07 pp to +12.19 pp); McNemar 31 vs 13, P = 0.00956; NI (+2 pp) not met; AI less reproducible (lower bound > 0).
- fmcib: flip 21/279 = 7.5% (95% CI 3.8%–11.5%); D +1.43 pp (95% CI -3.74 pp to +7.19 pp); McNemar 20 vs 16, P = 0.618; NI (+2 pp) not met; no significant difference.
- ctfm: flip 14/279 = 5.0% (95% CI 2.0%–8.6%); D -1.08 pp (95% CI -5.99 pp to +4.42 pp); McNemar 14 vs 17, P = 0.72; NI (+2 pp) not met; no significant difference.
- Lung-RADS 4-category size flip 34/279 = 12.2% (95% CI 7.9%–17.3%).
- CNN flip by label: malignant 0/74 = 0.0% (95% CI 0.0%–0.0%); benign 35/205 = 17.1% (95% CI 11.5%–23.3%).
- Agreement cnn logit (thick − thin): median |diff| 0.372, mean +0.110, LoA -1.412 to +1.632, ICC(2,1) 0.943 (n=279).
- Agreement fmcib logit (thick − thin): median |diff| 0.264, mean -0.141, LoA -1.012 to +0.729, ICC(2,1) 0.965 (n=279).
- Agreement ctfm logit (thick − thin): median |diff| 0.241, mean +0.186, LoA -0.681 to +1.053, ICC(2,1) 0.928 (n=279).
- Mean diameter (thick − thin, mm): median |diff| 0.400, mean +0.015, LoA -2.694 to +2.723, ICC(2,1) 0.978 (n=279).
- cnn: AUC thin 0.940, thick 0.922, ΔAUC -0.0183 (-0.0381 to -0.0009); sensitivity thin 97.3%, thick 97.3%.
- fmcib: AUC thin 0.878, thick 0.861, ΔAUC -0.0176 (-0.0346 to -0.0004); sensitivity thin 95.9%, thick 94.6%.
- ctfm: AUC thin 0.628, thick 0.687, ΔAUC +0.0585 (+0.0176 to +0.1079); sensitivity thin 93.2%, thick 91.9%.
- Vendor SE: CNN 33/228 = 14.5% (95% CI 9.3%–19.5%); size 15/228 = 6.6% (95% CI 3.0%–10.3%).
- Vendor GE: CNN 2/51 = 3.9% (95% CI 0.0%–9.4%); size 2/51 = 3.9% (95% CI 0.0%–9.4%).

## C. LUNA25 kernel pairs, out-of-fold CNN (protocol 3.2)
- pending (unit p7_luna25: stream/crop ~2,467 alternate series, ~207 GB, then CPU out-of-fold scoring)

## D. Fix arm (Amendment 2)
- pending (GPU unit p7_fix queued behind p6_* and p7_* units)

## Not done
- Official LUNA25 baseline (protocol 6, 'if it runs'): not run. DLCS/LIDC by kernel group (3.4): later local run after user decision.

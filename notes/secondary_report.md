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
- Flow: eligible 3901, cropped 3901, not cropped 0, alternate lacks nodule 161, alignment QC 107; analysed 3633 (269 malignant, 1268 patients).
- Vendors {'SE': 1779, 'GE': 1428, 'PH': 342, 'TO': 84}; kernel combinations {'B30f->B50f': 1115, 'STANDARD->BONE': 1114, 'B50f->B30f': 611, 'STANDARD->LUNG': 233, 'C->D': 232, 'BONE->STANDARD': 76, 'D->C': 74, 'FC51->FC10': 57, 'B30f->B80f': 26, 'B->D': 22, 'FC02->FC30': 14, 'B30f->B60f': 11, 'D->B': 9, 'FC10->FC30': 6, 'B20f->B50f': 5, 'LUNG->STANDARD': 5, 'FC01->FC30': 4, 'B30f->B': 3, 'A->D': 2, 'B60s->B30s': 2, 'B30f->B70f': 2, 'B70f->B30f': 2, 'A->C': 2, 'FC50->FC51': 1, 'C->A': 1, 'B30s->B60s': 1, 'FC51->FC01': 1, 'B60f->B30f': 1, 'FC10->FC51': 1}.
- Pipeline checks: {'P1_cnn_input_equal_frac': 1.0, 'n_pairs': 3633, 'device': 'cpu', 'P3_cvck_maxabs': 3.427267074584961e-07, 'P3_cvck_frac_lt_1e-3': 1.0, 'P3_cv_s1_maxabs': 2.980232238769531e-07, 'P3_cv_s1_frac_lt_1e-3': 1.0, 'P3_cv_s2_maxabs': 3.2782554626464844e-07, 'P3_cv_s2_frac_lt_1e-3': 1.0}
- CNN (OOF) flip 229/3633 = 6.3% (95% CI 5.4%–7.2%); size ≥6 mm flip 119/3633 = 3.3% (95% CI 2.7%–3.9%); D +3.03 pp (95% CI +1.99 pp to +4.07 pp); McNemar 215 vs 105, P = 7.6e-10; NI (+2 pp) not met; AI less reproducible (lower bound > 0).
- Lung-RADS 4-category flip 235/3633 = 6.5% (95% CI 5.7%–7.3%); CNN vs 4-category: D -0.17 pp (95% CI -1.36 pp to +1.01 pp); McNemar 212 vs 218, P = 0.809; NI (+2 pp) met; no significant difference.
- CNN flip by label: malignant 0/269 = 0.0% (95% CI 0.0%–0.0%); benign 229/3364 = 6.8% (95% CI 5.8%–7.7%); original logit > 1 from threshold 7/2317 = 0.3% (95% CI 0.1%–0.6%).
- Agreement CNN logit (sharp − soft): median |diff| 0.225, mean +0.141, LoA -0.722 to +1.004, ICC(2,1) 0.973 (n=3633); diameter (mm): median |diff| 0.200, mean -0.081, LoA -1.229 to +1.067, ICC(2,1) 0.992 (n=3633).
- AUC soft 0.887, sharp 0.876, ΔAUC -0.0111 (-0.0185 to -0.0044).
- Per seed flip: cvck 286/3633 = 7.9% (95% CI 6.9%–8.9%); cv_s1 230/3633 = 6.3% (95% CI 5.5%–7.2%); cv_s2 229/3633 = 6.3% (95% CI 5.4%–7.2%)
- Vendor GE: CNN 79/1428 = 5.5% (95% CI 4.4%–6.8%); size 25/1428 = 1.8% (95% CI 1.1%–2.4%).
- Vendor PH: CNN 36/342 = 10.5% (95% CI 6.6%–15.0%); size 10/342 = 2.9% (95% CI 1.4%–4.5%).
- Vendor SE: CNN 107/1779 = 6.0% (95% CI 4.8%–7.3%); size 82/1779 = 4.6% (95% CI 3.5%–5.7%).
- Vendor TO: CNN 7/84 = 8.3% (95% CI 2.4%–15.3%); size 2/84 = 2.4% (95% CI 0.0%–6.2%).

## D. Fix arm (Amendment 2)
- Arms: ['A0', 'A1', 'A2', 'A3']; thresholds used {'A0': 0.06905289739370347, 'A1': 0.07527679949998856, 'A2': 0.06361360102891922, 'A3': 0.2980027496814728}; N T1 1318, N T2 3633.
- A0: T1 flip 53/1318 = 4.0% (95% CI 2.9%–5.2%); vs size: D +0.99 pp (95% CI -0.39 pp to +2.41 pp); McNemar 51 vs 38, P = 0.203; NI (+2 pp) not met; no significant difference; AUC NLST 0.9291, LUNA25 OOF 0.8791; T2 flip 229/3633 = 6.3% (95% CI 5.4%–7.2%).
- A1: T1 flip 43/1318 = 3.3% (95% CI 2.3%–4.4%); vs size: D +0.23 pp (95% CI -1.24 pp to +1.68 pp); McNemar 40 vs 37, P = 0.82; NI (+2 pp) met; no significant difference; AUC NLST 0.9258, LUNA25 OOF 0.8785; T2 flip 216/3633 = 5.9% (95% CI 5.0%–6.9%).
- A2: T1 flip 44/1318 = 3.3% (95% CI 2.4%–4.3%); vs size: D +0.30 pp (95% CI -1.10 pp to +1.63 pp); McNemar 42 vs 38, P = 0.738; NI (+2 pp) met; no significant difference; AUC NLST 0.9295, LUNA25 OOF 0.8785; T2 flip 203/3633 = 5.6% (95% CI 4.8%–6.4%).
- A3: T1 flip 38/1318 = 2.9% (95% CI 2.0%–3.8%); vs size: D -0.15 pp (95% CI -1.51 pp to +1.08 pp); McNemar 36 vs 38, P = 0.908; NI (+2 pp) met; no significant difference; AUC NLST 0.9310, LUNA25 OOF 0.8747; T2 flip 162/3633 = 4.5% (95% CI 3.8%–5.1%).
- A1 vs A0: ΔF -0.76 pp (-1.99 pp to +0.46 pp), McNemar P 0.229, Holm 0.458, fewer flips False; ΔAUC NLST -0.0032 (-0.0062 to -0.0002), LUNA25 OOF -0.0006 (-0.0043 to +0.0032); H5 met False.
- A2 vs A0: ΔF -0.68 pp (-1.78 pp to +0.44 pp), McNemar P 0.243, Holm 0.458, fewer flips False; ΔAUC NLST +0.0004 (-0.0014 to +0.0022), LUNA25 OOF -0.0006 (-0.0032 to +0.0020); H5 met False.
- A3 vs A0: ΔF -1.14 pp (-2.16 pp to -0.15 pp), McNemar P 0.0674, Holm 0.202, fewer flips False; ΔAUC NLST +0.0019 (-0.0010 to +0.0050), LUNA25 OOF -0.0044 (-0.0094 to +0.0004); H5 met False.

## Not done
- Official LUNA25 baseline (protocol 6, 'if it runs'): not run. DLCS/LIDC by kernel group (3.4): later local run after user decision.

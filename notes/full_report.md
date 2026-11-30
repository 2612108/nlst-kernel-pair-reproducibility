# Full primary run report (bài 7)

Source: results/full_primary.json (src/analyze_full.py). Protocol_v1 + Amendment 1, unchanged.

## Cohort flow
- Eligible primary pairs: 1452; cropped 1452; not cropped 0.
- Excluded: alternate series does not contain the nodule 36; image-only alignment QC 98 (27 series).
- Analysed: 1318 nodules (404 malignant, 914 benign), 330 patients (185 with a malignant nodule). Alternate series flagged for non-uniform spacing among analysed: 0.
- Vendors: {'GE': 594, 'SE': 572, 'PH': 109, 'TO': 43}. Kernel combinations: {'B50f->B30f': 431, 'BONE->STANDARD': 402, 'B30f->B50f': 124, 'LUNG->STANDARD': 89, 'STANDARD->BONE': 85, 'D->C': 71, 'FC51->FC10': 33, 'C->D': 22, 'STANDARD->LUNG': 18, 'D->B': 14, 'B80f->B30f': 10, 'B30f->B80f': 6, 'FC10->FC51': 5, 'B->D': 2, 'FC30->FC01': 2, 'B30f->B60f': 1, 'FC30->FC02': 1, 'FC10->FC30': 1, 'FC01->FC30': 1}.
- Pipeline checks (scorer): {'P1b_cnn_equal_frac': 1.0, 'P1b_fmcib_equal_frac': 1.0, 'P1b_raw64_equal_frac': 1.0, 'P3_cnn_maxabs': 6.794929504394531e-05, 'P3_cnn_frac_lt_1e-3': 1.0, 'P3_fmcib_maxabs': 0.0009435415267944336, 'P3_fmcib_frac_lt_1e-3': 1.0, 'P3_ctfm_maxabs': 0.00017303228378295898, 'P3_ctfm_frac_lt_1e-3': 1.0, 'P3_size_auto_maxabs': 0.0, 'P3_size_auto_frac_lt_1e-3': 1.0, 'n_pairs': 1318, 'device': 'cuda'}

## Primary endpoint
- CNN rule-out flip: 53/1318 = 4.0% (95% CI 2.9%–5.2%).
- Lung-RADS size flip (>= 6 mm): 40/1318 = 3.0% (95% CI 2.1%–4.2%).
- D = F_CNN − F_LR = +0.99 pp, patient-level bootstrap 95% CI -0.39 pp to +2.41 pp (2000 resamples).
- Exact McNemar: CNN-only flips 51, size-only flips 38, P = 0.203.
- Non-inferiority (upper bound < +2 pp): NOT MET. Equivalence within ±2 pp: no. Direction rule: no significant difference.

## Secondary models vs Lung-RADS size flip (Holm across the three)
- fmcib: flip 62/1318 = 4.7%; LR6 on same nodules 3.0%; D +1.67 pp (CI +0.08 pp to +3.32 pp); McNemar P 0.028, Holm 0.0841; NI met: False.
- ctfm: flip 41/1318 = 3.1%; LR6 on same nodules 3.0%; D +0.08 pp (CI -1.36 pp to +1.50 pp); McNemar P 1, Holm 1; NI met: True.
- brock: flip 3/303 = 1.0%; LR6 on same nodules 2.0%; D -0.99 pp (CI -2.68 pp to +0.67 pp); McNemar P 0.453, Holm 0.906; NI met: True.
- Lung-RADS 4-category size flip: 65/1318 = 4.9%; CNN minus 4-category: -0.91 pp (CI -2.56 pp to +0.67 pp).
- Thresholds used: {'cnn': 0.06905289739370347, 'fmcib': 0.07742076516151428, 'ctfm': 0.19315115213394166, 'brock': 0.0205079335902731} (brock set on original members by the paper-4 rule).

## Agreement (sharp minus soft member)
- cnn: {'n': 1318, 'median_abs_dlogit': 0.16757619512329902, 'mean_dlogit_sharp_minus_soft': 0.13002257007362794, 'loa': [-0.5346513992333853, 0.7946965393806412], 'icc21_logit': 0.987843939381246}
- fmcib: {'n': 1318, 'median_abs_dlogit': 0.147484351408705, 'mean_dlogit_sharp_minus_soft': 0.06546157706171248, 'loa': [-0.4021152665572703, 0.5330384206806953], 'icc21_logit': 0.9895872464274635}
- ctfm: {'n': 1318, 'median_abs_dlogit': 0.11834060217988109, 'mean_dlogit_sharp_minus_soft': 0.08716178237629843, 'loa': [-0.28982125088624633, 0.46414481563884313], 'icc21_logit': 0.9854574784976242}
- brock: {'n': 303, 'median_abs_dlogit': 0.018485726114281675, 'mean_dlogit_sharp_minus_soft': -0.022194570624910506, 'loa': [-0.47561197782394427, 0.4312228365741233], 'icc21_logit': 0.9919899324471936}
- seg_mean_diameter_mm: {'median_abs_diff': 0.20000000000000018, 'mean_diff_sharp_minus_soft': -0.15584218512898335, 'loa': [-1.4089239607694266, 1.09723959051146], 'icc21': 0.9950362825657104}

## Discrimination and operating point by kernel family (label/source confound: see protocol 3.1)
- cnn: {'auc_soft': 0.9254690512814957, 'auc_sharp': 0.9265821002231514, 'dauc_sharp_minus_soft': 0.0011130489416556477, 'dauc_ci95': [-0.0037263113818978206, 0.006030923279887487], 'sens_soft': 0.9356435643564357, 'sens_sharp': 0.943069306930693, 'miss_rate_soft': 0.06435643564356436, 'miss_rate_sharp': 0.05693069306930693, 'spec_soft': 0.7089715536105032, 'spec_sharp': 0.6783369803063457, 'calibration': {'soft': {'slope': 1.0095566985025795, 'intercept': 0.3782317163247194}, 'sharp': {'slope': 1.044036430146883, 'intercept': 0.2777473802001104}}}
- fmcib: {'auc_soft': 0.8629812379487403, 'auc_sharp': 0.8668430573910783, 'dauc_sharp_minus_soft': 0.003861819442337988, 'dauc_ci95': [-0.0023653133613190823, 0.011379058565269466], 'sens_soft': 0.9529702970297029, 'sens_sharp': 0.9628712871287128, 'miss_rate_soft': 0.04702970297029703, 'miss_rate_sharp': 0.03712871287128713, 'spec_soft': 0.31072210065645517, 'spec_sharp': 0.29540481400437635, 'calibration': {'soft': {'slope': 1.055424373053483, 'intercept': 0.026949000383072543}, 'sharp': {'slope': 1.0794355239447257, 'intercept': -0.020565491574967263}}}
- ctfm: {'auc_soft': 0.6976189960352708, 'auc_sharp': 0.7047468422991096, 'dauc_sharp_minus_soft': 0.007127846263838777, 'dauc_ci95': [6.472567161092136e-05, 0.014485075014950183], 'sens_soft': 0.9381188118811881, 'sens_sharp': 0.9603960396039604, 'miss_rate_soft': 0.06188118811881188, 'miss_rate_sharp': 0.039603960396039604, 'spec_soft': 0.23194748358862144, 'spec_sharp': 0.212253829321663, 'calibration': {'soft': {'slope': 0.662391324213704, 'intercept': -0.6915814445068017}, 'sharp': {'slope': 0.7043844850795613, 'intercept': -0.7464110513042006}}}
- brock: {'auc_soft': 0.9208480199046236, 'auc_sharp': 0.9246838067592784, 'dauc_sharp_minus_soft': 0.003835786854654799, 'dauc_ci95': [-0.0019835366503431874, 0.010541932916784808], 'sens_soft': 0.9528301886792453, 'sens_sharp': 0.9481132075471698, 'miss_rate_soft': 0.04716981132075472, 'miss_rate_sharp': 0.05188679245283019, 'spec_soft': 0.7032967032967034, 'spec_sharp': 0.7252747252747253, 'calibration': {'soft': {'slope': 1.3708399421031134, 'intercept': 4.88245978853999}, 'sharp': {'slope': 1.4518673466810696, 'intercept': 5.199475293240115}}}
- lr6: {'sens_soft': 0.9232673267326733, 'sens_sharp': 0.9133663366336634, 'spec_soft': 0.7582056892778993, 'spec_sharp': 0.7800875273522976}

## Flips by stratum (counts: cnn, fmcib, ctfm, lr6, lr4cat)
- vendor: {'GE': {'N': 594, 'cnn': 19, 'fmcib': 32, 'ctfm': 19, 'lr6': 16, 'lr4cat': 24}, 'SE': {'N': 572, 'cnn': 25, 'fmcib': 23, 'ctfm': 16, 'lr6': 20, 'lr4cat': 34}, 'PH': {'N': 109, 'cnn': 9, 'fmcib': 6, 'ctfm': 4, 'lr6': 3, 'lr4cat': 4}, 'TO': {'N': 43, 'cnn': 0, 'fmcib': 1, 'ctfm': 2, 'lr6': 1, 'lr4cat': 3}}
- kernel_combo: {'STANDARD->BONE': {'N': 85, 'cnn': 2, 'fmcib': 5, 'ctfm': 2, 'lr6': 1, 'lr4cat': 2}, 'B50f->B30f': {'N': 431, 'cnn': 22, 'fmcib': 21, 'ctfm': 13, 'lr6': 18, 'lr4cat': 26}, 'B30f->B50f': {'N': 124, 'cnn': 3, 'fmcib': 2, 'ctfm': 3, 'lr6': 2, 'lr4cat': 7}, 'BONE->STANDARD': {'N': 402, 'cnn': 7, 'fmcib': 16, 'ctfm': 15, 'lr6': 9, 'lr4cat': 14}, 'D->C': {'N': 71, 'cnn': 5, 'fmcib': 5, 'ctfm': 4, 'lr6': 1, 'lr4cat': 2}, 'C->D': {'N': 22, 'cnn': 0, 'fmcib': 0, 'ctfm': 0, 'lr6': 1, 'lr4cat': 1}, 'LUNG->STANDARD': {'N': 89, 'cnn': 10, 'fmcib': 10, 'ctfm': 2, 'lr6': 6, 'lr4cat': 7}, 'STANDARD->LUNG': {'N': 18, 'cnn': 0, 'fmcib': 1, 'ctfm': 0, 'lr6': 0, 'lr4cat': 1}, 'FC01->FC30': {'N': 1, 'cnn': 0, 'fmcib': 0, 'ctfm': 0, 'lr6': 0, 'lr4cat': 1}, 'FC30->FC01': {'N': 2, 'cnn': 0, 'fmcib': 0, 'ctfm': 0, 'lr6': 0, 'lr4cat': 1}, 'B->D': {'N': 2, 'cnn': 1, 'fmcib': 0, 'ctfm': 0, 'lr6': 0, 'lr4cat': 0}, 'B30f->B60f': {'N': 1, 'cnn': 0, 'fmcib': 0, 'ctfm': 0, 'lr6': 0, 'lr4cat': 0}, 'FC30->FC02': {'N': 1, 'cnn': 0, 'fmcib': 0, 'ctfm': 0, 'lr6': 0, 'lr4cat': 0}, 'FC10->FC30': {'N': 1, 'cnn': 0, 'fmcib': 0, 'ctfm': 0, 'lr6': 0, 'lr4cat': 0}, 'FC51->FC10': {'N': 33, 'cnn': 0, 'fmcib': 1, 'ctfm': 2, 'lr6': 1, 'lr4cat': 1}, 'FC10->FC51': {'N': 5, 'cnn': 0, 'fmcib': 0, 'ctfm': 0, 'lr6': 0, 'lr4cat': 0}, 'B30f->B80f': {'N': 6, 'cnn': 0, 'fmcib': 0, 'ctfm': 0, 'lr6': 0, 'lr4cat': 0}, 'B80f->B30f': {'N': 10, 'cnn': 0, 'fmcib': 0, 'ctfm': 0, 'lr6': 0, 'lr4cat': 1}, 'D->B': {'N': 14, 'cnn': 3, 'fmcib': 1, 'ctfm': 0, 'lr6': 1, 'lr4cat': 1}}
- annotated_member_family: {'soft': {'N': 265, 'cnn': 6, 'fmcib': 8, 'ctfm': 5, 'lr6': 4, 'lr4cat': 12}, 'sharp': {'N': 1053, 'cnn': 47, 'fmcib': 54, 'ctfm': 36, 'lr6': 36, 'lr4cat': 53}}
- label: {'malignant': {'N': 404, 'cnn': 7, 'fmcib': 12, 'ctfm': 9, 'lr6': 4, 'lr4cat': 20}, 'benign': {'N': 914, 'cnn': 46, 'fmcib': 50, 'ctfm': 32, 'lr6': 36, 'lr4cat': 45}}
- size_category_original: {'4A (8-<15)': {'N': 226, 'cnn': 3, 'fmcib': 6, 'ctfm': 7, 'lr6': 0, 'lr4cat': 16}, '3 (6-<8)': {'N': 172, 'cnn': 15, 'fmcib': 8, 'ctfm': 10, 'lr6': 12, 'lr4cat': 16}, '2 (<6 mm)': {'N': 744, 'cnn': 35, 'fmcib': 47, 'ctfm': 23, 'lr6': 28, 'lr4cat': 28}, '4B (>=15)': {'N': 176, 'cnn': 0, 'fmcib': 1, 'ctfm': 1, 'lr6': 0, 'lr4cat': 5}}
- cnn_logit_distance_from_threshold: {'>1': {'N': 914, 'cnn': 2, 'fmcib': 36, 'ctfm': 21, 'lr6': 19, 'lr4cat': 41}, '<=1': {'N': 404, 'cnn': 51, 'fmcib': 26, 'ctfm': 20, 'lr6': 21, 'lr4cat': 24}}
- source: {'nlst_sybil': {'N': 211, 'cnn': 4, 'fmcib': 9, 'ctfm': 2, 'lr6': 3, 'lr4cat': 14}, 'nlstseg': {'N': 172, 'cnn': 3, 'fmcib': 3, 'ctfm': 7, 'lr6': 1, 'lr4cat': 6}, 'lidc_annot_nlst501': {'N': 935, 'cnn': 46, 'fmcib': 50, 'ctfm': 32, 'lr6': 36, 'lr4cat': 45}}
- CNN flips with original logit > 1 from threshold: {'n': 2, 'N': 914, 'rate': 0.002188183807439825, 'ci95': [0.0, 0.005656108597285068]}
- CNN flip direction: {'ruled_out_on_sharp_only': 11, 'ruled_out_on_soft_only': 42}
- CNN flips by label: {'malignant': {'n': 7, 'N': 404, 'rate': 0.017326732673267328, 'ci95': [0.005405405405405406, 0.03022377938517177]}, 'benign': {'n': 46, 'N': 914, 'rate': 0.05032822757111598, 'ci95': [0.03540604004224435, 0.06632460484029643]}}
- LR6 flips by label: {'malignant': {'n': 4, 'N': 404, 'rate': 0.009900990099009901, 'ci95': [0.0022471910112359553, 0.020454690769588467]}, 'benign': {'n': 36, 'N': 914, 'rate': 0.03938730853391685, 'ci95': [0.025888200075201744, 0.0552997940540761]}}

## Sensitivity analyses of the primary contrast
- excluding_pilot_nodules: {'N': 1209, 'D': 0.008271298593879237, 'ci95': [-0.006531013059888438, 0.022848109843383375], 'mcnemar_discordant_ai_only': 46, 'mcnemar_discordant_size_only': 36, 'mcnemar_exact_p': 0.3202933636380142, 'noninferior_margin_2pp': False, 'equivalence_within_2pp': False, 'direction': 'no significant difference'}
- excluding_alt_nonuniform_spacing: {'N': 1318, 'D': 0.009863429438543243, 'ci95': [-0.0038792778161818235, 0.024068790509007898], 'mcnemar_discordant_ai_only': 51, 'mcnemar_discordant_size_only': 38, 'mcnemar_exact_p': 0.20311681873649565, 'noninferior_margin_2pp': False, 'equivalence_within_2pp': False, 'direction': 'no significant difference'}
- one_nodule_per_patient_random: {'N': 330, 'D': 0.00909090909090909, 'mcnemar_discordant_ai_only': 11, 'mcnemar_discordant_size_only': 8, 'mcnemar_exact_p': 0.6476058959960938}

## Not done (as instructed)
- Fix arm, DLCS/LIDC, LUNA25 secondary cohort, thickness substudy, LUNA25 official baseline, conformal (Mondrian) analysis beyond the per-family miss rate.

"""Fill placeholders in manuscript_src.md and supplement_src.md from the results JSON files -> *_filled.md.
Every number in the text comes from here (one source per number; same rounding as the tables).

  {{key}}      value computed below from results/*.json (fails if a key is unknown)
  [[FIX_...]]  fix-arm value (protocol Amendment 2) from results/fix_arm.json. If that file does not exist yet, the
               placeholder is kept verbatim (and highlighted by build_docx.py) so the text can be refreshed later.

usage: python3 manuscript/fill_values.py [--print]   (standard library only)"""
import json, os, re, sys

H = os.path.dirname(os.path.abspath(__file__)); P7 = os.path.dirname(H); R = f"{P7}/results"
J = lambda f: json.load(open(f"{R}/{f}"))
FP, SX, TH, LU, CC, FR, DM = (J("full_primary.json"), J("secondary_primary_extra.json"), J("secondary_thickness.json"),
                              J("secondary_luna25.json"), J("cohort_counts.json"), J("frozen.json"), J("demographics.json"))
FIXP = os.environ.get("P7_FIX_JSON", f"{R}/fix_arm.json"); FX = json.load(open(FIXP)) if os.path.exists(FIXP) else None


# ---------------- formatting (European Radiology style: "95% CI: a, b", italic p, minus sign) ----------------
def m(s): return s.replace("-", "−")
def pc(x, d=1): return m(f"{100 * x:.{d}f}%")
def ppn(x, d=2, sign=True): return m(f"{100 * x:+.{d}f}" if sign else f"{100 * x:.{d}f}")
def f2(x): return m(f"{x:.2f}")
def f3(x): return m(f"{x:.3f}")
def ci_pc(c, d=1): return f"95% CI: {m(f'{100 * c[0]:.{d}f}')}, {m(f'{100 * c[1]:.{d}f}')}"
def ci_pp(c): return f"95% CI: {ppn(c[0], sign=False)}, {ppn(c[1], sign=False)}"
def ci3(c): return f"95% CI: {f3(c[0])}, {f3(c[1])}"
def f3s(x): return m(f"{x:.4f}") if 0 < abs(x) < 0.0005 else f3(x)  # small AUC changes: keep the sign visible
def ci3s(c): return f"95% CI: {f3s(c[0])}, {f3s(c[1])}"
def pfmt(p):
    if p < 0.001: return "*p* < 0.001"
    if p < 0.01 or 0.045 <= p <= 0.055: return f"*p* = {p:.3f}"
    if p > 0.995: return "*p* > 0.99"
    return f"*p* = {p:.2f}"
def rate(r, d=1): return f"{r['n']} of {r['N']} ({pc(r['rate'], d)})"
def rate_ci(r, d=1): return f"{rate(r, d)}; {ci_pc(r['ci95'], d)}"
def dtxt(r): return f"{ppn(r['D'])} percentage points (pp); {ci_pp(r['ci95'])}"
def dshort(r): return f"{ppn(r['D'])} pp; {ci_pp(r['ci95'])}"
def dp(r): return f"{dshort(r)}; {pfmt(r['mcnemar_exact_p'])}"
def num(n): return f"{n:,}" if n >= 10000 else str(n)


V = {}
# ---------------- cohort flow (primary) ----------------
fl = FP["flow"]
V.update(n_elig=fl["eligible_pairs"], n_nocov=fl["excluded_alt_does_not_contain_nodule"], n_qc=fl["excluded_misaligned_qc"],
         n_qc_series=fl["excluded_misaligned_series"], n=fl["analysed"], n_mal=fl["analysed_malignant"], n_ben=fl["analysed_benign"],
         n_pt=fl["analysed_patients"], n_pt_mal=fl["analysed_patients_with_malignant"],
         n_ge=fl["vendor"]["GE"], n_se=fl["vendor"]["SE"], n_ph=fl["vendor"]["PH"], n_to=fl["vendor"]["TO"])
V["n_kcombo"] = len(fl["kernel_combos"])
fb = FP["flips_by"]
V["n_ann_sharp"] = fb["annotated_member_family"]["sharp"]["N"]; V["n_ann_soft"] = fb["annotated_member_family"]["soft"]["N"]
V["pc_ann_sharp"] = pc(V["n_ann_sharp"] / V["n"], 0)
# eligible-pair counts known before download (idc-index), protocol 3.1
pkc = CC["primary_kernel_pairs"]
V.update(cc_indep=CC["independent_nodules_eligible"], cc_nopair=CC["independent_nodules_eligible"] - pkc["nodules"], cc_pt=pkc["patients"],
         cc_mal=pkc["malignant"], cc_alt_series=pkc["alternate_series"], cc_alt_gb=pkc["alternate_GB"])
# threshold set (independent NLST nodules, paper-4 rule)
V.update(thr_nmal=FR["n_malignant"], thr_nben=FR["n_benign"], thr_n=FR["n_malignant"] + FR["n_benign"],
         thr_cnn=f"{FR['thresholds']['cnn']:.3f}", thr_fmcib=f"{FR['thresholds']['fmcib']:.3f}", thr_ctfm=f"{FR['thresholds']['ctfm']:.3f}",
         thr_brock=f"{FP['thresholds']['brock']:.3f}")
pk = FP["pipeline_checks"]
V["p3_cnn_max"] = f"{pk['P3_cnn_maxabs']:.1e}".replace("e-0", " × 10^{−").replace("e-", " × 10^{−") + "}"

# ---------------- demographics ----------------
for k, d in DM.items():
    if k == "note": continue
    V[f"{k}_age"] = f"{d['age_mean']:.1f} ± {d['age_sd']:.1f}"; V[f"{k}_men"] = d["men"]; V[f"{k}_women"] = d["women"]
    V[f"{k}_pt"] = d["participants"]; V[f"{k}_nod"] = d["nodules"]; V[f"{k}_mal"] = d["malignant"]
    V[f"{k}_pt_mal"] = d["participants_with_malignant_nodule"]

# ---------------- primary endpoint ----------------
pr = FP["primary"]
V.update(F_cnn=rate(pr["F_CNN"]), F_cnn_ci=rate_ci(pr["F_CNN"]), F_lr6=rate(pr["F_LR6"]), F_lr6_ci=rate_ci(pr["F_LR6"]),
         F_cnn_pc=pc(pr["F_CNN"]["rate"]), F_lr6_pc=pc(pr["F_LR6"]["rate"]),
         D=ppn(pr["D"]), D_txt=dtxt(pr), D_short=dshort(pr), D_ci=ci_pp(pr["ci95"]), D_lo=ppn(pr["ci95"][0]), D_hi=ppn(pr["ci95"][1]),
         mc_ai=pr["mcnemar_discordant_ai_only"], mc_sz=pr["mcnemar_discordant_size_only"], D_p=pfmt(pr["mcnemar_exact_p"]))
assert pr["noninferior_margin_2pp"] is False and pr["direction"] == "no significant difference"  # text below states this
V["n_flip_cnn"] = pr["F_CNN"]["n"]; V["n_flip_lr6"] = pr["F_LR6"]["n"]
sa = FP["sensitivity_analyses"]
V["sa_pilot_N"] = sa["excluding_pilot_nodules"]["N"]; V["sa_pilot"] = dp(sa["excluding_pilot_nodules"])
V["sa_pilot_n"] = V["n"] - sa["excluding_pilot_nodules"]["N"]
V["sa_onepp"] = f"{ppn(sa['one_nodule_per_patient_random']['D'])} pp; {pfmt(sa['one_nodule_per_patient_random']['mcnemar_exact_p'])}"
V["sa_onepp_N"] = sa["one_nodule_per_patient_random"]["N"]

# secondary models (Holm across FMCIB, CT-FM, Brock)
for k in ("fmcib", "ctfm", "brock"):
    r = FP["secondary_models_vs_LR6"][k]
    V[f"F_{k}"] = rate(r["F"]); V[f"F_{k}_pc"] = pc(r["F"]["rate"]); V[f"D_{k}"] = dshort(r); V[f"holm_{k}"] = pfmt(r["holm_p"])
    V[f"ni_{k}"] = "met" if r["noninferior_margin_2pp"] else "not met"
br = FP["secondary_models_vs_LR6"]["brock"]; V["brock_N"] = br["F"]["N"]; V["brock_lr6"] = rate(br["F_LR6_same_nodules"])
lr4 = FP["lungrads_4cat_flip"]; V["F_lr4"] = rate(lr4); V["F_lr4_pc"] = pc(lr4["rate"]); V["D_cnn_lr4"] = dshort(FP["cnn_vs_lr4cat"])

# agreement (sharp minus soft)
ag = FP["agreement"]
for k in ("cnn", "fmcib", "ctfm"):
    a = ag[k]; V[f"icc_{k}"] = f"{a['icc21_logit']:.3f}"; V[f"mad_{k}"] = f"{a['median_abs_dlogit']:.2f}"
    V[f"bias_{k}"] = m(f"{a['mean_dlogit_sharp_minus_soft']:+.2f}"); V[f"loa_{k}"] = f"{f2(a['loa'][0])} to {f2(a['loa'][1])}"
sd = ag["seg_mean_diameter_mm"]
V.update(icc_diam=f"{sd['icc21']:.3f}", mad_diam=f"{sd['median_abs_diff']:.1f}", bias_diam=m(f"{sd['mean_diff_sharp_minus_soft']:+.2f}"),
         loa_diam=f"{f2(sd['loa'][0])} to {f2(sd['loa'][1])}")

# discrimination by family
dc = FP["discrimination_by_family"]["cnn"]
V.update(auc_soft=f3(dc["auc_soft"]), auc_sharp=f3(dc["auc_sharp"]), dauc=f3(dc["dauc_sharp_minus_soft"]), dauc_ci=ci3(dc["dauc_ci95"]),
         sens_soft=pc(dc["sens_soft"]), sens_sharp=pc(dc["sens_sharp"]), spec_soft=pc(dc["spec_soft"]), spec_sharp=pc(dc["spec_sharp"]))
lr6d = FP["discrimination_by_family"]["lr6"]; V.update(lr6_sens_soft=pc(lr6d["sens_soft"]), lr6_sens_sharp=pc(lr6d["sens_sharp"]))

# where flips occur
far = FP["cnn_flip_far_from_threshold"]; V["far"] = rate(far); V["far_N"] = far["N"]
near = fb["cnn_logit_distance_from_threshold"]["<=1"]; V["near"] = f"{near['cnn']} of {near['N']} ({pc(near['cnn'] / near['N'])})"
V["near_share"] = pc(near["cnn"] / pr["F_CNN"]["n"], 0)
dr = FP["cnn_flip_direction"]; V["dir_soft"] = dr["ruled_out_on_soft_only"]; V["dir_sharp"] = dr["ruled_out_on_sharp_only"]
fl_lab = FP["cnn_flip_label"]; V["flip_mal"] = rate(fl_lab["malignant"]); V["l_flip_mal_n"] = f"{LU['cnn_flip_label']['malignant']['n']} of {LU['cnn_flip_label']['malignant']['N']}"; V["t_flip_mal_n"] = f"{TH['cnn_flip_label']['malignant']['n']} of {TH['cnn_flip_label']['malignant']['N']}"; V["flip_ben"] = rate(fl_lab["benign"]); V["flip_ben_pc"] = pc(fl_lab["benign"]["rate"])
lrl = FP["lr6_flip_label"]; V["lr6_flip_mal"] = rate(lrl["malignant"]); V["lr6_flip_ben"] = rate(lrl["benign"])
szc = fb["size_category_original"]
V["sz2"] = f"{szc['2 (<6 mm)']['cnn']} of {szc['2 (<6 mm)']['N']}"; V["sz3"] = f"{szc['3 (6-<8)']['cnn']} of {szc['3 (6-<8)']['N']}"
V["sz4a"] = f"{szc['4A (8-<15)']['cnn']} of {szc['4A (8-<15)']['N']}"; V["sz4b"] = f"{szc['4B (>=15)']['cnn']} of {szc['4B (>=15)']['N']}"

# vendor (secondary extra)
vv = SX["flip_by_vendor"]
for v in ("GE", "SE", "PH", "TO"):
    V[f"v_{v}_cnn"] = rate(vv[v]["cnn"]); V[f"v_{v}_lr6"] = rate(vv[v]["lr6"])
    if vv[v].get("D_cnn_minus_lr6"): V[f"v_{v}_D"] = dshort(vv[v]["D_cnn_minus_lr6"])
V["vendor_chi2_p"] = pfmt(SX["cnn_flip_vendor_chi2_p"])
kp = SX["flip_by_kernel_pair_n>=30"]
V["kp_ls"] = rate(kp["LUNG/STANDARD"]["cnn"]); V["kp_bs"] = rate(kp["BONE/STANDARD"]["cnn"]); V["kp_b35"] = rate(kp["B30f/B50f"]["cnn"])
# Mondrian conformal
cf = SX["mondrian_conformal_alpha_0.05"]["cnn"]
V.update(cf_glob_soft=pc(cf["frozen_global"]["soft"]["miss_rate"]["rate"]), cf_glob_sharp=pc(cf["frozen_global"]["sharp"]["miss_rate"]["rate"]),
         cf_mon_soft=pc(cf["mondrian_by_family"]["soft"]["miss_rate"]["rate"]), cf_mon_sharp=pc(cf["mondrian_by_family"]["sharp"]["miss_rate"]["rate"]),
         cf_mon_spec_soft=pc(cf["mondrian_by_family"]["soft"]["spec"]["rate"]), cf_mon_spec_sharp=pc(cf["mondrian_by_family"]["sharp"]["spec"]["rate"]),
         cf_mon_flip=pc(cf["mondrian_by_family"]["flip"]["rate"]), cf_pool_flip=pc(cf["pooled_conformal"]["flip"]["rate"]))
cfr = SX["mondrian_conformal_alpha_0.05"]
allm = [cfr[k]["mondrian_by_family"][f]["miss_rate"]["rate"] for k in ("cnn", "fmcib", "ctfm") for f in ("soft", "sharp")]
V["cf_mon_range"] = f"{pc(min(allm))} to {pc(max(allm))}"

# ---------------- LUNA25 secondary cohort ----------------
lf = LU["flow"]; lp = LU["primary_contrast"]
V.update(l_elig=lf["eligible_pairs"], l_nocov=lf["excluded_alt_does_not_contain_nodule"], l_qc=lf["excluded_misaligned_qc"],
         l_n=lf["analysed"], l_mal=lf["malignant"], l_pt=lf["patients"],
         l_F_cnn=rate(lp["F_CNN"]), l_F_lr6=rate(lp["F_LR6"]), l_F_cnn_pc=pc(lp["F_CNN"]["rate"]), l_F_lr6_pc=pc(lp["F_LR6"]["rate"]),
         l_D=dshort(lp), l_D_p=pfmt(lp["mcnemar_exact_p"]), l_mc_ai=lp["mcnemar_discordant_ai_only"], l_mc_sz=lp["mcnemar_discordant_size_only"],
         l_F_lr4=rate(LU["lungrads_4cat_flip"]), l_F_lr4_pc=pc(LU["lungrads_4cat_flip"]["rate"]), l_D_lr4=dshort(LU["cnn_vs_lr4cat"]),
         l_D_lr4_p=pfmt(LU["cnn_vs_lr4cat"]["mcnemar_exact_p"]),
         l_flip_mal=rate(LU["cnn_flip_label"]["malignant"]), l_flip_ben=rate(LU["cnn_flip_label"]["benign"]),
         l_far=rate(LU["cnn_flip_far_from_threshold"]))
assert lp["direction"].startswith("AI less reproducible") and LU["cnn_flip_label"]["malignant"]["n"] == 0
assert LU["cnn_vs_lr4cat"]["equivalence_within_2pp"] is True
la = LU["agreement_sharp_minus_soft"]["cnn"]; V.update(l_icc=f"{la['icc21']:.3f}", l_mad=f"{la['median_abs_diff']:.2f}",
                                                    l_bias=m(f"{la['mean_diff_2_minus_1']:+.2f}"), l_loa=f"{f2(la['loa'][0])} to {f2(la['loa'][1])}")
lau = LU["auc_soft_vs_sharp"]; V.update(l_auc_soft=f3(lau["auc_1"]), l_auc_sharp=f3(lau["auc_2"]), l_dauc=f3(lau["dauc_2_minus_1"]), l_dauc_ci=ci3(lau["ci95"]),
                                        l_sens=pc(lau["sens_soft"]))
for v in ("GE", "SE", "PH", "TO"):
    V[f"l_v_{v}_cnn"] = rate(LU["flip_by_vendor"][v]["cnn"]); V[f"l_v_{v}_lr6"] = rate(LU["flip_by_vendor"][v]["lr6"])
ps = LU["flip_per_seed"]; V["l_seed_range"] = f"{pc(min(r['rate'] for r in ps.values()))} to {pc(max(r['rate'] for r in ps.values()))}"

# ---------------- thickness substudy ----------------
tf = TH["flow"]; tp = TH["primary_contrast"]
V.update(t_elig=tf["eligible_pairs"], t_nocov=tf["excluded_alt_does_not_contain_nodule"], t_qc=tf["excluded_misaligned_qc"], t_n=tf["analysed"],
         t_mal=tf["malignant"], t_pt=tf["patients"], t_F_cnn=rate(tp["F_CNN"]), t_F_lr6=rate(tp["F_LR6"]), t_D=dshort(tp), t_D_p=pfmt(tp["mcnemar_exact_p"]),
         t_F_cnn_pc=pc(tp["F_CNN"]["rate"]), t_F_lr6_pc=pc(tp["F_LR6"]["rate"]),
         t_F_lr4=rate(TH["lungrads_4cat_flip"]), t_flip_mal=rate(TH["cnn_flip_label"]["malignant"]), t_flip_ben=rate(TH["cnn_flip_label"]["benign"]),
         t_n_2to5=tf["thickness_combos_mm"].get("2.0->5.0", 0), t_n_12to25=tf["thickness_combos_mm"].get("1.2->2.5", 0))
for k in ("fmcib", "ctfm"):
    r = TH["models_vs_LR6"][k]; V[f"t_F_{k}"] = rate(r["F"]); V[f"t_D_{k}"] = dshort(r)
ta = TH["auc_thin_vs_thick"]["cnn"]; V.update(t_auc_thin=f3(ta["auc_1"]), t_auc_thick=f3(ta["auc_2"]), t_dauc=f3(ta["dauc_2_minus_1"]), t_dauc_ci=ci3(ta["ci95"]))
tag = TH["agreement_thick_minus_thin"]["cnn"]; V.update(t_icc=f"{tag['icc21']:.3f}", t_loa=f"{f2(tag['loa'][0])} to {f2(tag['loa'][1])}")
V["t_v_SE_cnn"] = rate(TH["flip_by_vendor"]["SE"]["cnn"]); V["t_v_SE_lr6"] = rate(TH["flip_by_vendor"]["SE"]["lr6"])

# ---------------- fix arm (Amendment 2) ----------------
ARMS = {"A1": "test-time augmentation", "A2": "kernel-augmentation fine-tuning", "A3": "paired-consistency fine-tuning"}
FIXV = {}
if FX:
    a0 = FX["secondary"]["A0"]
    FIXV["FIX_A0_F"] = rate(a0["F_T1"]); FIXV["FIX_N_T2"] = str(FX.get("N_T2", ""))
    FIXV["FIX_A0_AUCN"] = f3(a0["auc_T3_nlst"]); FIXV["FIX_A0_AUCL"] = f3(a0["auc_T3_luna25_oof"])
    FIXV["FIX_A0_F_T2"] = rate(a0["F_T2"]) if "F_T2" in a0 else "not available"
    run = [a for a in ("A1", "A2", "A3") if a in FX["E1_dF_T1_vs_A0"]]
    FIXV["FIX_ARMS_RUN"] = ", ".join(run)
    met = [a for a in run if FX["H5_met"][a]]
    for a in ("A1", "A2", "A3"):
        if a not in run:
            for k in ("F", "DF", "AUCN", "DAUCN", "AUCL", "DAUCL", "H5", "F_T2", "DF_T2", "D_LR6", "THR"):
                FIXV[f"FIX_{a}_{k}"] = "not run"
            continue
        e1, e2, s = FX["E1_dF_T1_vs_A0"][a], FX["E2_dAUC_vs_A0"][a], FX["secondary"][a]
        FIXV[f"FIX_{a}_F"] = rate(s["F_T1"]); FIXV[f"FIX_{a}_DF"] = f"{dshort(e1)}; Holm-adjusted {pfmt(e1['holm_p'])}"
        FIXV[f"FIX_{a}_AUCN"] = f3(e2["nlst"]["auc_2"]); FIXV[f"FIX_{a}_DAUCN"] = f"{f3s(e2['nlst']['dauc_2_minus_1'])}; {ci3s(e2['nlst']['ci95'])}"
        FIXV[f"FIX_{a}_AUCL"] = f3(e2["luna25_oof"]["auc_2"]); FIXV[f"FIX_{a}_DAUCL"] = f"{f3s(e2['luna25_oof']['dauc_2_minus_1'])}; {ci3s(e2['luna25_oof']['ci95'])}"
        FIXV[f"FIX_{a}_DF_TAB"] = f"{ppn(e1['D'])} ({ppn(e1['ci95'][0], sign=False)}, {ppn(e1['ci95'][1], sign=False)})"
        FIXV[f"FIX_{a}_HOLM_TAB"] = f"{e1['holm_p']:.2f}"
        for k_, key in (("nlst", "N"), ("luna25_oof", "L")):
            r_ = e2[k_]; FIXV[f"FIX_{a}_DAUC{key}_TAB"] = f"{f3s(r_['dauc_2_minus_1'])} ({f3s(r_['ci95'][0])}, {f3s(r_['ci95'][1])})"
        FIXV[f"FIX_{a}_H5"] = "met" if FX["H5_met"][a] else "not met"
        FIXV[f"FIX_{a}_F_T2"] = rate(s["F_T2"]) if "F_T2" in s else "not available"
        FIXV[f"FIX_{a}_DF_T2"] = dshort(s["dF_T2_vs_A0"]) if "dF_T2_vs_A0" in s else "not available"
        FIXV[f"FIX_{a}_D_LR6"] = dshort(s["D_vs_LR6"]); FIXV[f"FIX_{a}_THR"] = f"{FX['threshold_used'][a]:.3f}"
    # templated summary sentences (decision rules of Amendment 2; wording fixed in advance, not tuned to the result)
    fewer = [a for a in run if FX["E1_dF_T1_vs_A0"][a]["fewer_flips"]]
    if met:
        FIXV["FIX_ABS"] = "Prespecified fix criteria were met by " + " and ".join(f"{ARMS[a]} (flips, {pc(FX['secondary'][a]['F_T1']['rate'])})" for a in met) + "."
    else:
        FIXV["FIX_ABS"] = "No prespecified fix met the success criteria."
    FIXV["FIX_RES"] = (f"Fewer flips (upper 95% CI bound < 0 and Holm-adjusted *p* < 0.05) were shown for {len(fewer)} of {len(run)} arms"
                       + (f" ({', '.join(ARMS[a] for a in fewer)})" if fewer else "") + f"; the prespecified success criteria were met by {len(met)} of {len(run)} arms"
                       + (f" ({', '.join(ARMS[a] for a in met)})" if met else "") + ".")
    FIXV["FIX_DISC"] = ("In the fix arm, " + " and ".join(ARMS[a] for a in met) + " reduced flips without a loss in discrimination, so part of this instability can be reduced." if met else
                        "In the fix arm, none of the prespecified fixes met the criteria, so test-time augmentation and kernel-robust fine-tuning did not remove this instability.")
    FIXV["FIX_KP"] = ("A prespecified kernel-robust fix reduced flips without loss of discrimination." if met else
                      "None of three prespecified fixes met the criteria for fewer flips without loss of discrimination.")
    FIXV["FIX_CONC"] = ("Kernel-robust fine-tuning or test-time augmentation reduced flips under prespecified criteria." if met else
                        "Three prespecified fixes did not meet the criteria for fewer flips without loss of discrimination.")
    # hand-written fix-arm text (Results/Discussion/Conclusion) uses these values; descriptive extras from src/fix_arm_extra.py
    FIXV["FIX_A0_THR"] = f"{FX['threshold_used']['A0']:.3f}"; FIXV["FIX_A0_THR_RULE"] = f"{FX['thresholds_paper4_rule']['A0']:.3f}"
    for a in run:
        e1 = FX["E1_dF_T1_vs_A0"][a]; s = FX["secondary"][a]
        FIXV[f"FIX_{a}_P_UNADJ"] = pfmt(e1["mcnemar_exact_p"]); FIXV[f"FIX_{a}_PC"] = pc(s["F_T1"]["rate"])
        FIXV[f"FIX_{a}_SENS"] = f"{pc(s['sens_soft'])} and {pc(s['sens_sharp'])}"; FIXV[f"FIX_{a}_SPEC"] = f"{pc(s['spec_soft'])} and {pc(s['spec_sharp'])}"
        if "dF_T2_vs_A0" in s: FIXV[f"FIX_{a}_DF_T2P"] = dp(s["dF_T2_vs_A0"]); FIXV[f"FIX_{a}_PC_T2"] = pc(s["F_T2"]["rate"])
        FIXV[f"FIX_{a}_DAUCL_LO"] = f3(FX["E2_dAUC_vs_A0"][a]["luna25_oof"]["ci95"][0])
    for a in ["A0"] + run:
        s = FX["secondary"][a]
        FIXV[f"FIX_{a}_SENS"] = f"{pc(s['sens_soft'])} and {pc(s['sens_sharp'])}"; FIXV[f"FIX_{a}_SPEC"] = f"{pc(s['spec_soft'])} and {pc(s['spec_sharp'])}"
        FIXV[f"FIX_{a}_ICC"] = f"{s['agreement_T1_sharp_minus_soft']['icc21']:.3f}"
    FIXV["FIX_A0_PC"] = pc(FX["secondary"]["A0"]["F_T1"]["rate"])
    FIXV["FIX_A0_PC_T2"] = pc(FX["secondary"]["A0"]["F_T2"]["rate"])
    FIXV["FIX_AUC_ALL_NI"] = "all" if all(FX["E2_dAUC_vs_A0"][a][s_]["noninferior_0.01"] for a in run for s_ in ("nlst", "luna25_oof")) else "not all"
    XP = f"{R}/fix_arm_extra.json"
    if os.path.exists(XP):
        XJ = json.load(open(XP)); XA = XJ["arms"]; FIXV["FIX_THR_NMAL"] = str(XJ["threshold_set"]["n_malignant"])
        for a, r in XA.items():
            FIXV[f"FIX_{a}_LSD"] = f2(r["logit_sd"]); FIXV[f"FIX_{a}_REL"] = f2(r["sd_diff_over_sd_logit"])
            FIXV[f"FIX_{a}_MAL"] = f"{r['flips_malignant'][0]} of {r['flips_malignant'][1]}"; FIXV[f"FIX_{a}_BEN"] = f"{r['flips_benign'][0]} of {r['flips_benign'][1]}"
            if a != "A0":
                FIXV[f"FIX_{a}_GONE"] = str(r["flip_A0_only"]); FIXV[f"FIX_{a}_NEW"] = str(r["flip_arm_only"]); FIXV[f"FIX_{a}_BOTH"] = str(r["flip_both"])
                if "n_models" in r: FIXV[f"FIX_{a}_EP0"] = f"{r['best_epoch_first']} of {r['n_models']}"
        FIXV["FIX_A0_NFLIP"] = str(XA["A0"]["flips_malignant"][0] + XA["A0"]["flips_benign"][0])

# ---------------- exploratory analyses added after the mock review (src/review_extra.py) ----------------
RX = J("review_extra.json") if os.path.exists(f"{R}/review_extra.json") else None
if RX:
    g = RX["size_ge6_annotated"]; V.update(ge6_N=g["cnn"]["N"], ge6_mal=g["malignant"], ge6_cnn=rate(g["cnn"]), ge6_size=rate(g["size"]), ge6_D=dshort(g["D"]), ge6_p=pfmt(g["D"]["mcnemar_exact_p"]))
    op = {o["size_mm"]: o for o in RX["operating_point_matched"]}
    V.update(op6_thr=f3(op[6]["cnn_threshold"]), op6_cnn=pc(op[6]["cnn"]["rate"]), op6_size=pc(op[6]["size"]["rate"]), op6_D=dshort(op[6]["D"]),
             op10_cnn=pc(op[10]["cnn"]["rate"]), op10_size=pc(op[10]["size"]["rate"]), op10_D=dshort(op[10]["D"]))
    lt = RX["luna25_threshold"]
    V.update(lthr_cnn=f3(lt["A0"]["threshold"]), lthr_sens=pc(lt["A0"]["sens_nlst"]), lthr_F=rate(lt["A0"]["flips"]), lthr_pc=pc(lt["A0"]["flips"]["rate"]), lthr_D=dshort(lt["A0"]["D_vs_size"]))
    for a in ("A1", "A2", "A3"):
        if a in lt: V[f"lthr_{a}_dF"] = dshort(lt[a]["dF_vs_A0"]); V[f"lthr_{a}_F"] = pc(lt[a]["flips"]["rate"]); V[f"lthr_{a}_p"] = pfmt(lt[a]["dF_vs_A0"]["mcnemar_exact_p"])
    lp = RX["luna25_pairs"]
    V.update(lp_sens_frozen=pc(lp["sens_frozen_threshold"]), lp_sens_l=pc(lp["sens_luna25_threshold"]), lp_F=pc(lp["luna25_threshold"]["cnn"]["rate"]),
             lp_size=pc(lp["luna25_threshold"]["size"]["rate"]), lp_D=dp(lp["luna25_threshold"]["D"]), opp_n=lp["soft_sharp_only"]["n"],
             opp_nonopp=lp["n"] - lp["soft_sharp_only"]["n"], opp_D=dp(lp["soft_sharp_only"]["D"]),
             l_other=lp["annotated_family_counts"].get("other", 0))
    mf = RX["malignant_flips"]
    V.update(mf_n=mf["n"], mf_soft=mf["ruled_out_on_soft_only"], mf_sharp=mf["ruled_out_on_sharp_only"], mf_lt6=mf["size_category"].get("<6", 0),
             mf_6to8=mf["size_category"].get("6-<8", 0), mf_8to15=mf["size_category"].get("8-<15", 0), mf_ge15=mf["size_category"].get(">=15", 0),
             mf_noseg=sum(1 for x in mf["mean_diameter_mm"] if x == 0), mf_size_also=mf["size_decision_also_flipped"])
    sr = [v["flips"]["rate"] for v in RX["per_seed"].values()]; sm = RX["single_model"]
    V.update(seed_min=pc(min(sr)), seed_max=pc(max(sr)), single_min=pc(sm["rate_min"]), single_med=pc(sm["rate_median"]), single_max=pc(sm["rate_max"]),
             single_above=f"{sm['n_models_rate_above_size']} of {len(sm['models'])}", single_n=len(sm["models"]))
    sv = RX["size_vs_reference"]["radiologist_long_axis"]
    V.update(sv_n=sv["n"], sv_icc=f2(sv["icc21"]), sv_mad=f"{sv['median_abs_diff']:.1f}", sv_bias=m(f"{sv['mean_diff_2_minus_1']:+.1f}"),
             sv_agree6=pc(RX["size_vs_reference"]["radiologist_ge6_agreement"]))
    ld = RX["logit_distance"]; V.update(ld_mal=ld["gt1_malignant"], ld_ben=ld["gt1_benign"], ld_med_mal=f2(ld["median_malignant"]), ld_med_ben=f2(ld["median_benign"]))
RX3 = J("review_extra3.json") if os.path.exists(f"{R}/review_extra3.json") else None
if RX3:
    o_ = RX3["one_nodule_per_participant"]; V["sa_onepp"] = f"{ppn(o_['D'])} pp; {ci_pp(o_['ci95'])}; {pfmt(o_['mcnemar_exact_p'])}"
    pw = RX3["prevalence_reweighted"]["0.01"]
    V.update(pw_cnn=pc(pw["cnn"]["rate"]), pw_size=pc(pw["size"]["rate"]), pw_pub=pc(pw["pub3d"]["rate"]),
             pw_D=f"{ppn(pw['cnn']['D_vs_size'])} pp; {ci_pp(pw['cnn']['D_ci95'])}", pw_Dpub=f"{ppn(pw['pub3d']['D_vs_size'])} pp; {ci_pp(pw['pub3d']['D_ci95'])}")
    ac = RX3["auc_within_category"]
    V["awc_8"] = m(f"{ac['8-<15']['diff']:+.2f}")
    V["awc_sig"] = ", ".join(lab for c, lab in (("<6", "< 6 mm"), ("6-<8", "6 to < 8 mm"), ("8-<15", "8 to < 15 mm"), (">=15", "≥ 15 mm")) if ac[c]["diff_ci95"][0] > 0)
    bg_ = RX3["benign_ge6"]; V.update(bg_N=bg_["N"], bg_cnn=rate(bg_["cnn"]), bg_size=rate(bg_["size"]), bg_D=dshort(bg_["D_cnn"]))
    q_ = RX3["second_size_measure"]; V.update(ss_F=pc(q_["flip_matched"]["rate"]), ss_D=dshort(q_["D_cnn_vs_matched"]), ss_rho=f2(q_["spearman_vs_segmenter"]))
RX4 = J("review_extra4.json") if os.path.exists(f"{R}/review_extra4.json") else None
if RX4:
    V.update(cat_any=rate(RX4["any_change"]), cat_cnn_both=RX4["cnn_flip_and_category_change"], cat_down=RX4["downstaged_on_sharp"], cat_up=RX4["upstaged_on_sharp"],
             cat_jump2=RX4["jump_two_or_more"])
    ex = RX4["exclusion_characteristics"]; e_, a_ = ex["excluded_misaligned"], ex["analysed"]
    V.update(ex_n=e_["nodules"], ex_mal=pc(e_["malignant_pct"], 0), an_mal=pc(a_["malignant_pct"], 0), ex_nonuni=e_["alt_nonuniform_spacing"])
RX2 = J("review_extra2.json") if os.path.exists(f"{R}/review_extra2.json") else None
if RX2:
    c = RX2["crossfit"]; V.update(cf_F=pc(c["flips"]["rate"]), cf_D=dshort(c["D"]), cf_sens=pc(c["sens_annotated"]),
                                 bp_p=pfmt(RX2["primary_bootstrap_p"]["p_two_sided"]), bp_hw=f"{RX2['primary_bootstrap_p']['ci_halfwidth_pp']:.1f}")
    dz = RX2["discrimination"]; bc = dz["by_category"]
    V.update(auc_cnn_all=f3(dz["overall"]["cnn"]), auc_diam_all=f3(dz["overall"]["diameter"]),
             auc_cnn_cat=f"{f2(min(v['cnn'] for v in bc.values()))} to {f2(max(v['cnn'] for v in bc.values()))}",
             auc_diam_cat=f"{f2(min(v['diameter'] for v in bc.values()))} to {f2(max(v['diameter'] for v in bc.values()))}")
    V["cat_ns"] = ", ".join(str(v["n"]) for v in list(bc.values())[:3]) + f" and {list(bc.values())[3]['n']}"
    sw = RX2["software"]; V["sw"] = f"Python {sw['python']}, PyTorch {sw['torch'].split('+')[0]}, scikit-learn {sw['sklearn']} and SimpleITK {sw['simpleitk']}"
if RX: V["mf_per1000"] = f"{1000 * RX['malignant_flips']['n'] / FP['cnn_flip_label']['malignant']['N']:.0f}"

# ---------------- public model, post hoc (Amendment 3; src/analyze_pubbase.py) ----------------
PB = J("pubbase.json") if os.path.exists(f"{R}/pubbase.json") else None
if PB:
    p3, p2, PP = PB["primary"]["pub3d"], PB["primary"]["pub2d"], PB["primary"]
    V.update(pub_thr=f"{PB['thresholds']['pub3d']:.4f}", pub_auc_ind=f3(PB["auc_original_members_independent_nlst"]["pub3d"]),
             pub_F=rate(p3["F"]), pub_F_ci=rate_ci(p3["F"]), pub_F_pc=pc(p3["F"]["rate"]), pub_D=dshort(p3["vs_size"]), pub_D_p=pfmt(p3["vs_size"]["mcnemar_exact_p"]),
             pub_Dcnn=dshort(p3["vs_cnn"]), pub_Dcnn_p=pfmt(p3["vs_cnn"]["mcnemar_exact_p"]),
             pub_icc=f"{p3['agreement_sharp_minus_soft']['icc21']:.3f}", pub_bias=m(f"{p3['agreement_sharp_minus_soft']['mean_diff_2_minus_1']:+.2f}"),
             pub_auc_soft=f3(p3["auc"]["auc_1"]), pub_auc_sharp=f3(p3["auc"]["auc_2"]), pub_dauc=f"{f3(p3['auc']['dauc_2_minus_1'])}; {ci3(p3['auc']['ci95'])}",
             pub_sens=f"{pc(p3['sens_soft'])} and {pc(p3['sens_sharp'])}", pub_spec=f"{pc(p3['spec_soft'])} and {pc(p3['spec_sharp'])}",
             pub_mal=rate(p3["flip_malignant"]), pub_ben=rate(p3["flip_benign"]), pub_far=rate(p3["flip_far_logit_gt1"]),
             pub_near_share=pc((p3["flip_near_logit_le1"]["n"]) / max(p3["n_flip"], 1), 0), pub_nflip=p3["n_flip"],
             pub_soft=p3["ruled_out_soft_only"], pub_sharp=p3["ruled_out_sharp_only"], pub_pos=pc(p3["positive_rate_orig"]),
             pub_rho=f2(PP["spearman_pub3d_cnn_orig"]),
             pub2_thr=f"{PB['thresholds']['pub2d']:.1e}", pub2_F=rate(p2["F"]), pub2_D=dshort(p2["vs_size"]), pub2_D_p=pfmt(p2["vs_size"]["mcnemar_exact_p"]),
             pub2_auc_ind=f3(PB["auc_original_members_independent_nlst"]["pub2d"]), pub2_icc=f"{p2['agreement_sharp_minus_soft']['icc21']:.3f}")
    LD = PB["luna25_descriptive_in_sample"]
    V.update(pubL_N=LD["N"], pubL_F=rate(LD["pub3d"]), pubL_size=rate(LD["size"]), pubL_mal=LD["pub3d_flip_malignant"], pubL_sens=pc(LD["pub3d_sens_orig"]),
             pubL_auc=f3(LD["auc_orig_in_sample"]), pubL_2d=rate(LD["pub2d"]))
    sw = PB["sweep"]; ms = sw["matched_summary"]
    for r_ in ("20%", "40%", "60%"):
        for k_ in ("cnn", "fmcib", "ctfm", "pub3d", "size"): V[f"sw{r_[:-1]}_{k_}"] = pc(ms[r_][k_])
    def band(lo, hi, keys):
        v = [100 * x["flip"] for k_ in keys for x in sw[k_] if lo - 1e-9 <= x["target_positive_rate"] <= hi + 1e-9]
        return f"{min(v):.1f}% to {max(v):.1f}%"
    V.update(swl_size=band(0.05, 0.35, ["size"]), swl_ai=band(0.05, 0.35, ["cnn", "fmcib", "ctfm", "pub3d"]),
             swm_all=band(0.5, 0.8, ["cnn", "fmcib", "ctfm", "pub3d", "size"]), swh_size=band(0.9, 0.95, ["size"]),
             swh_ai=band(0.9, 0.95, ["cnn", "fmcib", "ctfm", "pub3d"]), swp_pub=band(0.3, 0.85, ["pub3d"]))
    for k_, v_ in sw["size_matched_to_model_positive_rate"].items():
        V[f"mt_{k_}_D"] = dshort(v_["D"]); V[f"mt_{k_}_p"] = pfmt(v_["D"]["mcnemar_exact_p"]); V[f"mt_{k_}_size"] = pc(v_["size"]["rate"])
        V[f"mt_{k_}_cut"] = f"{v_['size_cut_mm']:.1f}"; V[f"mt_{k_}_Dpp"] = ppn(v_["D"]["D"])
    fz = sw["frozen_points"]; V.update(sw_pos_cnn=pc(fz["cnn"]["positive_rate"]), sw_pos_size=pc(fz["size"]["positive_rate"]), sw_pos_pub=pc(fz["pub3d"]["positive_rate"]))
V["fix_ready"] = "yes" if FX else "no"


def fill(src):
    def rep(mt):
        k = mt.group(1)
        if k not in V: raise KeyError(f"unknown key {{{{{k}}}}}")
        return str(V[k])
    out = re.sub(r"\{\{([A-Za-z0-9_]+)\}\}", rep, src)
    return re.sub(r"\[\[(FIX_[A-Za-z0-9_]+)\]\]", lambda mt: FIXV.get(mt.group(1), mt.group(0)), out)


if __name__ == "__main__":
    for name in ("manuscript", "supplement"):
        s = f"{H}/{name}_src.md"
        if not os.path.exists(s): continue
        out = fill(open(s).read()); open(f"{H}/{name}_filled.md", "w").write(out)
        left = sorted(set(re.findall(r"\[\[(FIX_[A-Za-z0-9_]+)\]\]", out)))
        print(f"{name}: filled; fix-arm placeholders remaining: {len(left)}" + (f" ({', '.join(left)})" if left else ""))
    json.dump({k: str(v) for k, v in {**V, **FIXV}.items()}, open(f"{H}/values_used.json", "w"), indent=0)
    if "--print" in sys.argv:
        for k, v in V.items(): print(f"{k:16s} {v}")

@TITLE Stability of AI rule-out decisions for lung nodules across paired CT reconstruction kernels

@ABSTRACT
**Objectives** Nodule malignancy models are often proposed to rule out benign nodules at a fixed threshold. It is unknown how often the CT reconstruction kernel alone changes such decisions. We compared these decision flips with flips of the size-based Lung-RADS decision.

**Materials and methods** This retrospective study used paired soft- and sharp-kernel reconstructions of the same National Lung Screening Trial (NLST) acquisitions. A frozen convolutional neural network (CNN) trained on LUNA25 was applied at a prespecified 95%-sensitivity threshold. The comparator was an automatic mean diameter ≥ 6 mm. The primary endpoint was the difference (D) between flip proportions (non-inferiority margin, +2 percentage points [pp]). Secondary cohorts were out-of-fold LUNA25 pairs and slice-thickness pairs. Three prespecified fixes were tested.

**Results** The primary cohort had {{n}} nodules ({{n_mal}} malignant) in {{n_pt}} participants. The CNN decision flipped in {{F_cnn_pc}} and the size decision in {{F_lr6_pc}} (D, {{D_short}}; {{D_p}}); non-inferiority was not shown. In {{l_n}} LUNA25 pairs, flips were {{l_F_cnn_pc}} versus {{l_F_lr6_pc}} (D, {{l_D}}; {{l_D_p}}), all in benign nodules, similar to four-category size flips ({{l_F_lr4_pc}}). Across slice thicknesses, flips were {{t_F_cnn_pc}} versus {{t_F_lr6_pc}}. [[FIX_ABS]]

**Conclusion** The kernel alone changed the rule-out decision of a frozen CNN for {{F_cnn_pc}} to {{l_F_cnn_pc}} of nodules. Compared with the size decision, the primary result was inconclusive, and the CNN flipped more often in the secondary cohort. Most flips were in benign nodules near the threshold.

@KEYPOINTS
**Question** Can the choice of CT reconstruction kernel alone change whether a nodule malignancy algorithm rules out a screen-detected lung nodule?

**Findings** On paired reconstructions, the algorithm decision changed for {{F_cnn_pc}} to {{l_F_cnn_pc}} of nodules and the 6-mm size decision for {{F_lr6_pc}} to {{l_F_lr6_pc}}.

**Clinical relevance** A rule-out algorithm validated on one reconstruction kernel gave a different decision on another kernel for some nodules, mostly benign ones near the threshold. Validation should cover every kernel a site sends to the algorithm.

@KEYWORDS Lung neoplasms; Pulmonary nodules; Tomography, X-ray computed; Deep learning; Reproducibility of results

@ABBREV CNN, convolutional neural network; CT-FM, CT foundation model; FMCIB, foundation model for cancer imaging biomarkers; ICC, intraclass correlation coefficient; IDC, Imaging Data Commons; LIDC, Lung Image Database Consortium; LoA, limits of agreement; NLST, National Lung Screening Trial; pp, percentage points

# Introduction
Low-dose CT screening reduces lung cancer mortality [@nlst]. Screen-detected pulmonary nodules are managed mainly by size, as in Lung-RADS [@lungrads]. Deep learning models now estimate nodule malignancy risk with high discrimination [@ardila; @venk21; @luna25ch; @peeters; @erlcp; @chetan]. One proposed use is rule-out: below a threshold set for high sensitivity, a nodule could stay in routine follow-up.

A rule-out decision is only useful if it is reproducible. One CT acquisition can be reconstructed with a soft or a sharp kernel, and sites differ in the series they send to software. The kernel changes radiomic features [@berenguer; @choe; @lee] and the output of nodule software [@blazis; @mao]. Deep learning can harmonize kernels [@choe; @du]. For whole-scan risk, the Sybil model kept its discrimination across matched NLST reconstructions [@sybil; @simon]. The kernel also shifted the diameter measured by a nodule detector and changed the Fleischner category in 5.2% of paired nodules [@soliman]. Size categories themselves vary between readers and software [@revel; @park; @jobstl].

It is unknown how often a nodule-level malignancy model changes its rule-out decision when only the kernel changes. It is also unknown whether this happens more often than for the size decision the model would support. The area under the receiver operating characteristic curve (AUC) for each kernel cannot answer this. Two kernels can give the same AUC while different nodules cross the threshold.

The NLST archive often holds two reconstructions of one acquisition. Within such a pair, only the kernel differs. We used these pairs as a natural experiment. The prespecified primary endpoint was the difference in decision-flip proportions between a frozen convolutional neural network (CNN) and the Lung-RADS size decision, with a non-inferiority margin. We also tested three prespecified fixes. To our knowledge, this is the first paired-reconstruction study of decision flips of a nodule malignancy model against a size-based comparator.

# Materials and methods
## Study design and data
This retrospective study used only publicly available, de-identified data; institutional review board approval and informed consent were not required. The protocol was frozen on November 29, 2026, before any second reconstruction was downloaded or scored. Two dated amendments followed (ESM Methods S1). Amendment 1 added an image-only alignment check before scoring. Amendment 2 defined the fix arm after the primary result and before any fix-arm training. Reporting follows GRRAS and CLAIM [@kottner; @claim].

The NLST enrolled 53,454 adults at high risk between 2002 and 2004 and offered three annual screens [@nlst; @nlsttcia]. CT series were retrieved from the National Cancer Institute Imaging Data Commons (IDC; release v25) in November 2026 [@idc]. Nodules came from three expert annotation collections. NLST-Sybil and NLSTSeg mark screen-detected cancers, and LIDC-annot-NLST501 marks nodules read with the LIDC protocol [@sybilds; @nlstseg; @lidcnlst]. A nodule was malignant if it matched an annotated cancer and benign if it was an LIDC-protocol nodule in a participant never diagnosed with lung cancer during the trial. Participants included in LUNA25 were excluded, because LUNA25 was used for model training. This left {{thr_n}} independent nodules ({{thr_nmal}} malignant), of which {{cc_indep}} lay inside the scanned volume and could be paired.

## Paired reconstructions
For each annotated series, we searched the same examination for another axial series from the same scanner. It had to have the same slice thickness, tube voltage and tube current, but a different kernel. Kernels were grouped before the analysis as soft (for example, B30f, STANDARD, C and FC10) or sharp (B50f, BONE, LUNG, D and FC51). Every pair had one soft and one sharp member (ESM Table S1). A pair was found for {{n_elig}} nodules in {{cc_pt}} participants (Fig. 1).

Both members were processed in the same way. The annotation point in scanner coordinates is shared by the two reconstructions. A block of 64 × 128 × 128 voxels was cut around this point from each member, and all model inputs were derived from these blocks. Before any score was computed, an image-only check was applied (Amendment 1). The second series had to contain the nodule. The normalized cross-correlation between the two members had to be at least 0.80, with a best integer shift of 0 voxels (ESM Methods S2).

## Index model, comparators and operating points
The primary index model was a three-dimensional residual CNN with 0.21 million parameters, previously developed in-house. It was trained on the public LUNA25 training set (6163 nodule annotations in 2120 NLST participants) [@luna25img; @luna25ann; @luna25ch] in five participant-level folds with three seeds. The mean probability of the 15 models was the score. Secondary models were logistic probes on frozen features of two foundation models, FMCIB and CT-FM [@fmcib; @ctfm; @lighter], trained on LUNA25. The Brock model [@brock] was computed with the NLST radiologist record and the automatic long-axis diameter of each member, for nodules linked to that record (ESM Methods S3).

The size comparator was a three-dimensional U-shaped segmentation network, previously developed in-house and trained only on LIDC-IDRI [@lidc]. It was applied to each member on a 0.7-mm grid. The mean diameter (the mean of the long and short axes on the axial slice of largest area) was computed as in Lung-RADS v2022 [@lungrads]. The binary size decision was positive at ≥ 6 mm. The four size categories were < 6, 6 to < 8, 8 to < 15 and ≥ 15 mm.

Each rule-out threshold was the 5th percentile of the scores of malignant nodules (95% sensitivity) on the annotated reconstructions of {{thr_n}} independent NLST nodules ({{thr_nmal}} malignant). It was {{thr_cnn}} for the CNN, {{thr_fmcib}} for FMCIB, {{thr_ctfm}} for CT-FM and {{thr_brock}} for the Brock model. A score at or above the threshold meant "not ruled out". Models, thresholds and processing were frozen, with file checksums, before any second reconstruction was scored.

## Endpoints
A flip was a decision that differed between the two members of a pair. The primary endpoint was D = F_{CNN} − F_{size}, the difference between the flip proportions of the CNN and of the binary size decision. The CNN was non-inferior if the upper 95% confidence bound of D was below +2 percentage points (pp). It was less reproducible if the lower bound was above 0. A confidence interval including 0 was not called equivalence unless it lay within ±2 pp. The margin was set below the 5.2% category change reported for kernel pairs [@soliman]; it allows one extra changed decision per 50 nodules.

Prespecified secondary endpoints compared the flips of FMCIB, CT-FM and the Brock model with those of the size decision, and the CNN with four-category size flips. Agreement of logit scores used Bland–Altman limits of agreement (LoA) and the intraclass correlation coefficient ICC(2,1) [@blandaltman; @koo]. We also report AUC and sensitivity by kernel family, and flips by vendor, kernel pair, size, label and distance from the threshold. We also derived kernel-specific (Mondrian) conformal rule-out thresholds at a 5% miss level [@vovk; @angelopoulos] (ESM Methods S4).

Two secondary cohorts used the same pair rule and alignment check. In LUNA25 kernel pairs, each nodule was scored only by the fold models that had not been trained on its participant. In thickness pairs, the members had the same kernel but a different slice thickness; this substudy was descriptive.

## Fix arm
Amendment 2 defined three fixes, all starting from the 15 frozen CNN checkpoints and trained on LUNA25 only. Arm A1 averaged predictions over four views of the input: the original, two Gaussian blurs and an unsharp mask [@tta]. Arm A2 fine-tuned each model for 20 epochs with random blurring, sharpening and noise that imitate a kernel change. Arm A3 added the second-kernel member of LUNA25 pairs from training participants, with a loss term that penalized different outputs for the two members. Checkpoints were selected on inner validation participants, and each arm received a threshold by the same 95%-sensitivity rule (ESM Methods S5). The fix endpoint (E1) was the change in flip proportion against the frozen CNN on the primary pairs. Fewer flips required an upper 95% confidence bound below 0 and a Holm-adjusted *p* < 0.05. The safety endpoint (E2) was non-inferior AUC (margin 0.01) on the {{cc_indep}} independent NLST nodules and on out-of-fold LUNA25 predictions. A fix succeeded only if E1 and both E2 tests were met.

## Statistical analysis
All 95% confidence intervals came from participant-level bootstrap with 2000 resamples, because a participant could have several nodules [@efron]. Flip proportions were compared with the exact McNemar test on discordant nodules. The secondary models were Holm-adjusted. Sensitivity analyses excluded the {{sa_pilot_n}} nodules of the pilot study and used one random nodule per participant. Analyses used Python 3.12 with PyTorch, scikit-learn and SimpleITK. An AI assistant (Claude; Anthropic) helped write analysis code and draft the manuscript; the authors checked all analyses and text.

# Results
## Cohorts
The primary cohort included {{n}} nodules ({{n_mal}} malignant, {{n_ben}} benign) in {{n_pt}} participants (mean age, {{primary_age}} years; {{primary_men}} men). Of {{n_elig}} nodules with a pair, {{n_nocov}} were excluded because the second series did not contain the nodule, and {{n_qc}} failed the alignment check (Fig. 1; Table 1). Scanners were from GE ({{n_ge}} nodules), Siemens ({{n_se}}), Philips ({{n_ph}}) and Toshiba ({{n_to}}). The annotated member was the sharp one for {{n_ann_sharp}} nodules ({{pc_ann_sharp}}). Re-scored annotated members reproduced the frozen scores (largest probability difference < 0.001).

@FIGURE 1

@TABLE 1

## Primary endpoint
The CNN decision flipped for {{F_cnn_ci}}. The size decision flipped for {{F_lr6_ci}}. The difference was {{D_txt}}. The discordant nodules numbered {{mc_ai}} (CNN only) and {{mc_sz}} (size only; {{D_p}}). Non-inferiority was not shown, because the upper bound exceeded +2 pp. No significant difference was shown either (Fig. 2). The result was similar without the pilot nodules (D, {{sa_pilot}}) and with one nodule per participant (D, {{sa_onepp}}; ESM Table S2).

@FIGURE 2

## Secondary models and agreement
Table 2 shows all models. FMCIB flipped for {{F_fmcib}} (D, {{D_fmcib}}; Holm-adjusted {{holm_fmcib}}). CT-FM flipped for {{F_ctfm}} (D, {{D_ctfm}}), within the margin. The Brock model flipped for {{F_brock}} linked nodules. Four-category size flips occurred for {{F_lr4}}; the CNN did not differ from them (D, {{D_cnn_lr4}}).

@TABLE 2

The CNN logits agreed closely between kernels (ICC, {{icc_cnn}}). The sharp member scored higher on average (mean difference, {{bias_cnn}}; LoA, {{loa_cnn}}). The AUC was {{auc_soft}} on soft and {{auc_sharp}} on sharp reconstructions (difference, {{dauc}}; {{dauc_ci}}). Sensitivity at the threshold was {{sens_soft}} and {{sens_sharp}} (ESM Table S3).

## Where flips occurred
Of the {{n_flip_cnn}} CNN flips, {{near_share}} occurred in nodules whose logit lay within 1 of the threshold. Only {{far}} nodules farther from the threshold flipped. A nodule was ruled out on the soft member only in {{dir_soft}} flips and on the sharp member only in {{dir_sharp}}. Flips involved {{flip_mal}} malignant and {{flip_ben}} benign nodules (Fig. 3). By vendor, CNN flips were {{v_PH_cnn}} for Philips, against {{v_PH_lr6}} for size (D, {{v_PH_D}}). They were {{v_GE_cnn}} for GE and {{v_SE_cnn}} for Siemens (vendor test, {{vendor_chi2_p}}; ESM Table S4). With the frozen threshold, the miss rate of malignant nodules was {{cf_glob_soft}} on soft and {{cf_glob_sharp}} on sharp reconstructions; kernel-specific conformal thresholds gave {{cf_mon_soft}} and {{cf_mon_sharp}} (ESM Table S5).

@FIGURE 3

## Secondary cohorts
The LUNA25 cohort included {{l_n}} pairs ({{l_mal}} malignant) in {{l_pt}} participants (Table 3). The CNN flipped for {{l_F_cnn}} and the size decision for {{l_F_lr6}} (D, {{l_D}}; {{l_D_p}}). Here the CNN was less reproducible than the binary size decision. All CNN flips were in benign nodules; no malignant nodule flipped ({{l_flip_mal_n}}). Four-category size flips occurred for {{l_F_lr4}}; the difference from the CNN was {{l_D_lr4}}, within ±2 pp. The AUC was {{l_auc_soft}} on soft and {{l_auc_sharp}} on sharp members (difference, {{l_dauc}}; {{l_dauc_ci}}; ESM Table S6).

The thickness cohort included {{t_n}} pairs ({{t_mal}} malignant) in {{t_pt}} participants, mostly 2-mm versus 5-mm sections. The CNN flipped for {{t_F_cnn}} and the size decision for {{t_F_lr6}} (D, {{t_D}}). No malignant nodule flipped ({{t_flip_mal_n}}; ESM Table S7).

@TABLE 3

## Fix arm
Table 4 and ESM Table S8 show the fix arm. Against the frozen CNN ({{F_cnn_pc}} flips), flips were [[FIX_A1_F]] with test-time augmentation (change, [[FIX_A1_DF]]), [[FIX_A2_F]] with kernel-augmentation fine-tuning (change, [[FIX_A2_DF]]) and [[FIX_A3_F]] with paired-consistency fine-tuning (change, [[FIX_A3_DF]]). [[FIX_RES]]

@TABLE 4

# Discussion
On NLST reconstructions that differed only in kernel, a frozen CNN changed its rule-out decision for {{F_cnn_pc}} of nodules and the 6-mm size decision for {{F_lr6_pc}}. The primary result was inconclusive: the data neither showed non-inferiority within 2 pp nor a difference. In the larger LUNA25 cohort, the CNN flipped about twice as often as the binary size decision, and as often as the four-category size result. A change in slice thickness caused more flips than a change in kernel. Almost all flips occurred near the threshold, and most were in benign nodules.

These results add a decision-level view to earlier work. Sybil kept its AUC across NLST kernel pairs [@simon], and our CNN also had almost the same AUC on soft and sharp members. Yet the same model changed {{n_flip_cnn}} rule-out decisions. A stable AUC therefore does not mean stable decisions for individual nodules. Mao et al found that the kernel changed the nodule type assigned by commercial software [@mao]. Soliman reported Fleischner category changes in 5.2% of kernel pairs from a nodule detector [@soliman]; our four-category size flips ({{F_lr4_pc}} and {{l_F_lr4_pc}}) were of the same order. Radiomic features also vary with the kernel [@berenguer], and image conversion can reduce this variation [@choe; @du; @lee]. Most CNN flips lay within one logit of the threshold. Flagging nodules near the threshold, as proposed for uncertainty estimation [@peeters], could therefore capture most of them. The mean score shift toward sharp kernels also suggests that a threshold should be validated for each kernel family. [[FIX_DISC]]

This study has limitations. First, benign nodules came mostly from one annotation collection and malignant nodules from two others. This can bias the AUCs, but not the flip proportions, which are within-nodule comparisons. Second, the thresholds were set on the annotated reconstructions of the same NLST population, which keeps sensitivity near 95% on those members by design. Third, the size comparator was an automatic measurement. Radiologist measurements vary more [@revel; @park], so size flips in practice may be more frequent. Fourth, NLST scanners date from 2002 to 2007 and used filtered back-projection; current iterative and deep learning reconstructions were not studied. Fifth, a flip shows instability, not which decision is correct. Sixth, the primary model was a single in-house CNN; the foundation-model probes gave similar results, but other models may behave differently. Finally, the LUNA25 cohort came from the same trial, and its result was not prespecified as confirmatory.

# Conclusion
In paired CT reconstructions of the same acquisitions, the kernel alone changed the rule-out decision of a frozen nodule malignancy CNN in {{F_cnn_pc}} to {{l_F_cnn_pc}} of nodules. The primary comparison with the 6-mm size decision was inconclusive, and the secondary LUNA25 cohort showed more flips for the CNN. Flips occurred near the threshold and mostly in benign nodules. [[FIX_CONC]] Rule-out algorithms should be validated on each kernel that a site sends to them, and their decisions near the threshold should be treated as uncertain. Future work should test current reconstructions and reader decisions.

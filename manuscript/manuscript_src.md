@TITLE Stability of AI rule-out decisions for lung nodules across paired CT reconstruction kernels

@ABSTRACT
**Purpose** Nodule malignancy models are proposed to rule out benign nodules at a fixed threshold. We asked how often the CT reconstruction kernel alone changes such decisions, compared with an automatic 6-mm size decision.

**Methods** This retrospective study used paired soft- and sharp-kernel reconstructions of the same National Lung Screening Trial (NLST) acquisitions. A frozen convolutional neural network (CNN) trained on LUNA25 was applied at a prespecified 95%-sensitivity threshold. The comparator was an automatic mean diameter ≥ 6 mm. The primary endpoint was the difference (D) between flip proportions (non-inferiority margin, +2 percentage points [pp]). Supportive cohorts were LUNA25 and slice-thickness pairs. Three fixes, defined after the primary result and before training, were tested.

**Results** The primary cohort had {{n}} nodules ({{n_mal}} malignant) in {{n_pt}} participants. The CNN decision flipped in {{F_cnn_pc}} and the size decision in {{F_lr6_pc}} (D, {{D_short}}; {{D_p}}); non-inferiority was not shown. A public challenge model, added post hoc, flipped in {{pub_F_pc}} (D, {{pub_D}}). Against size cut-offs matched to each model's positive rate, no model flipped significantly more often (public model, {{mt_pub3d_D}}). In {{l_n}} LUNA25 pairs, flips were {{l_F_cnn_pc}} versus {{l_F_lr6_pc}} (D, {{l_D}}; all benign). [[FIX_ABS]]

**Conclusion** The kernel alone changed {{F_cnn_pc}} of rule-out decisions of a frozen CNN, mostly in benign nodules near the threshold. Whether this exceeds the size decision was inconclusive. Flip rates depended mainly on the operating point.

@HIGHLIGHTS
The CT kernel alone changed {{F_cnn_pc}} of a nodule CNN's rule-out decisions.
An automatic 6-mm size decision changed in {{F_lr6_pc}}; the comparison was inconclusive.
At matched positive rates, no model flipped significantly more than size.
Flips occurred near the threshold and mostly in benign nodules.
Rule-out software should be validated on every kernel a site sends to it.

@KEYWORDS Lung neoplasms; Pulmonary nodules; Tomography, X-ray computed; Deep learning; Reproducibility of results

@ABBREV AUC, area under the receiver operating characteristic curve; CNN, convolutional neural network; CT-FM, CT foundation model; FMCIB, foundation model for cancer imaging biomarkers; ICC, intraclass correlation coefficient; IDC, Imaging Data Commons; LIDC, Lung Image Database Consortium; LoA, limits of agreement; NLST, National Lung Screening Trial; pp, percentage points

# Introduction
Low-dose CT screening reduces lung cancer mortality [@nlst]. Screen-detected pulmonary nodules are managed mainly by size, as in Lung-RADS [@lungrads]. Deep learning models now estimate nodule malignancy risk with high discrimination [@ardila; @venk21; @luna25ch; @peeters]. One proposed use is rule-out: below a threshold set for high sensitivity, a nodule could stay in routine follow-up or leave follow-up earlier [@gimbel].

A rule-out decision is only useful if it is reproducible. One CT acquisition can be reconstructed with a soft or a sharp kernel, and sites differ in the series they send to software. The kernel changes radiomic features [@berenguer; @choe] and the output of nodule software [@fu; @blazis; @mao]. Deep learning can harmonize kernels [@choe; @du]. For whole-scan risk, the Sybil model kept its discrimination across matched NLST reconstructions [@sybil; @simon]. The kernel also changed the Fleischner category in 5.2% of paired nodules measured by a nodule detector [@soliman]. Size categories themselves vary between readers and software [@revel; @park; @soo; @maoejr].

It is unknown how often a nodule-level malignancy model changes its rule-out decision when only the kernel changes. It is also unknown whether this happens more often than for the size decision. The area under the receiver operating characteristic curve (AUC) for each kernel cannot answer this. Two kernels can give the same AUC while different nodules cross the threshold.

The NLST archive often holds two reconstructions of one acquisition. Within such a pair, only the kernel differs. We used these pairs as a natural experiment. The prespecified primary endpoint was the difference in decision-flip proportions between a frozen convolutional neural network (CNN) and the Lung-RADS size decision, with a non-inferiority margin. We also tested three fixes defined before their training and, post hoc, a public challenge model.

# Materials and methods
## Study design and data
This retrospective study used only publicly available, de-identified data; institutional review board approval and informed consent were not required. The protocol was frozen on November 29, 2026, before any second reconstruction was downloaded or scored. Three dated amendments followed, each recorded in a time-stamped repository (Methods S1). Amendment 1 added an image-only alignment check before any pair was scored. Amendment 2 defined the fix arm after the primary result and before any fix-arm training. Amendment 3 added, post hoc, a public model and an operating-point sweep, before the public model was scored. Reporting follows the Guidelines for Reporting Reliability and Agreement Studies (GRRAS) and CLAIM [@kottner; @claim].

The NLST enrolled 53,454 adults at high risk between 2002 and 2004 [@nlst; @nlsttcia]. CT series were retrieved from the National Cancer Institute Imaging Data Commons (IDC; release v25) in November 2026 [@idc]. Nodules came from three expert annotation collections. NLST-Sybil and NLSTSeg mark screen-detected cancers, and LIDC-annot-NLST501 marks nodules read with the LIDC protocol [@sybilds; @nlstseg; @lidcnlst]. A nodule was malignant if it matched an annotated cancer (one annotation kept per cancer) and benign if it was an LIDC-protocol nodule in a participant never diagnosed with lung cancer during the trial. Participants included in LUNA25 were excluded, because LUNA25 was used for model training. This left {{thr_n}} independent nodules ({{thr_nmal}} malignant), of which {{cc_indep}} lay inside the scanned volume.

## Paired reconstructions
For each annotated series, we searched the same examination for another axial series from the same scanner. It had to have the same slice thickness, tube voltage and tube current, but a different kernel. Kernels were grouped before the analysis as soft (for example, B30f, STANDARD, C and FC10) or sharp (B50f, BONE, LUNG, D and FC51). Every primary pair had one soft and one sharp member (Table S1).

A block of 64 × 128 × 128 voxels was cut around the shared annotation point from each member. Before any score was computed, an image-only check was applied (Amendment 1). The second series had to contain the nodule. The normalized cross-correlation between the members had to be at least 0.80, with a best integer shift of 0 voxels (Methods S2).

## Index model, comparators and operating points
The primary index model was a three-dimensional residual CNN with 0.21 million parameters, previously developed in-house. It was trained on the public LUNA25 training set (6163 nodule annotations in 2120 NLST participants) [@luna25img; @luna25ann; @luna25ch] in five participant-level folds with three seeds. The mean probability of the 15 models was the score. Secondary models were logistic probes on frozen features of two foundation models, FMCIB and CT-FM [@fmcib; @ctfm; @lighter], and the Brock model [@brock] for nodules linked to the NLST radiologist record (Methods S3). Post hoc, we added the official LUNA25 challenge baseline, a public three-dimensional network whose weights the organizers released under the Apache 2.0 license [@luna25ch]. It was trained on LUNA25 and never saw a primary-cohort participant. We applied it unchanged, with the challenge's own patch extraction (Methods S7).

The size comparator was a three-dimensional U-shaped segmentation network, previously developed in-house and trained only on LIDC-IDRI [@lidc]. The mean diameter (mean of the long and short axes on the axial slice of largest area) was computed as in Lung-RADS v2022 [@lungrads]. The binary size decision was positive at ≥ 6 mm. The four size categories were < 6, 6 to < 8, 8 to < 15 and ≥ 15 mm.

Each rule-out threshold was the 5th percentile of the scores of malignant nodules (95% sensitivity) on the annotated reconstructions of the {{thr_n}} independent NLST nodules. It was {{thr_cnn}} for the CNN, {{thr_fmcib}} for FMCIB, {{thr_ctfm}} for CT-FM, {{thr_brock}} for the Brock model and {{pub_thr}} for the public model. Models, thresholds and processing were frozen, with file checksums, before any second reconstruction was scored.

## Endpoints
A flip was a decision that differed between the two members of a pair. The primary endpoint was D = F_{CNN} − F_{size}, the difference between the flip proportions of the CNN and of the binary size decision. The CNN was non-inferior if the upper 95% confidence bound of D was below +2 percentage points (pp), and less reproducible if the lower bound was above 0. A margin of 2 pp allows 20 extra changed decisions per 1000 nodules. It was set below the 5.2% category change reported for kernel pairs [@soliman]. The sample was fixed by the available pairs; no sample size was calculated.

Secondary endpoints compared FMCIB, CT-FM and the Brock model with the size decision, and the CNN with four-category size flips. Agreement of logit scores used Bland–Altman limits of agreement (LoA) and the intraclass correlation coefficient ICC(2,1) [@blandaltman; @koo]. We also report AUC and sensitivity by kernel family, flips by vendor, size, label and distance from the threshold, and kernel-specific conformal thresholds [@vovk; @angelopoulos] (Methods S4).

Two supportive cohorts used the same pair rule and alignment check. In LUNA25 kernel pairs, each nodule was scored only by the three fold models (one per seed) not trained on its participant. In thickness pairs, the members had the same kernel but a different slice thickness; this substudy was descriptive.

## Fix arm
Amendment 2 defined three fixes, all starting from the 15 frozen CNN models and trained on LUNA25 only. Arm A1 averaged predictions over four views: the original, two Gaussian blurs and an unsharp mask [@tta]. Arm A2 fine-tuned each model with random blurring, sharpening and noise. Arm A3 added the second-kernel member of LUNA25 pairs from training participants, with a loss that penalized different outputs for the two members. Each arm received its own threshold by the same rule (Methods S5). Fewer flips (E1) required an upper 95% confidence bound of the change below 0 and a Holm-adjusted *p* < 0.05. Safety (E2) required non-inferior AUC (margin 0.01) on the {{cc_indep}} independent NLST nodules and on out-of-fold LUNA25 predictions. A fix succeeded only if E1 and both E2 tests were met.

## Statistical analysis
All 95% confidence intervals came from participant-level bootstrap with 2000 resamples [@efron]. Flip proportions were compared with the exact McNemar test. For the primary endpoint, a participant-level bootstrap test was added because nodules cluster within participants. P values of the secondary models were Holm-adjusted; their confidence intervals were not adjusted. Prespecified sensitivity analyses excluded the {{sa_pilot_n}} pilot nodules and used one random nodule per participant. Exploratory analyses were added before submission (Methods S6). They covered nodules ≥ 6 mm, operating points matched to the size rule, and thresholds set on LUNA25 or cross-fitted across participant folds. They also covered single models and discrimination within size categories. A post hoc sweep varied the threshold of each model and of the diameter. Positive rates on the annotated members ran from 5% to 95%, and flip rates received bootstrap bands. Analyses used {{sw}}. An AI assistant (Claude; Anthropic) helped write analysis code; the authors checked all analyses.

# Results
## Cohorts
The primary cohort included {{n}} nodules ({{n_mal}} malignant, {{n_ben}} benign) in {{n_pt}} participants (mean age, {{primary_age}} years; {{primary_men}} men). Of {{n_elig}} nodules with a pair, {{n_nocov}} were excluded because the second series did not contain the nodule, and {{n_qc}} failed the alignment check (Fig. 1; Table 1). Scanners were from GE ({{n_ge}} nodules), Siemens ({{n_se}}), Philips ({{n_ph}}) and Toshiba ({{n_to}}). The annotated member was the sharp one for {{n_ann_sharp}} nodules ({{pc_ann_sharp}}).

@FIGURE 1

@TABLE 1

## Primary endpoint
The CNN decision flipped for {{F_cnn_ci}}. The size decision flipped for {{F_lr6_ci}}. The difference was {{D_txt}} (McNemar {{D_p}}; bootstrap {{bp_p}}). Non-inferiority was not shown, because the upper bound exceeded +2 pp. No significant difference was shown either (Fig. 2). The result was similar without the pilot nodules (D, {{sa_pilot}}) and with one nodule per participant (D, {{sa_onepp}}; Table S2).

@FIGURE 2

## Secondary models and agreement
FMCIB flipped for {{F_fmcib}} (D, {{D_fmcib}}; Holm-adjusted {{holm_fmcib}}). Its confidence interval excluded 0, but the adjusted test was not significant. CT-FM flipped for {{F_ctfm}} (D, {{D_ctfm}}), but its specificity was low (Table S3). The Brock model flipped for {{F_brock}} linked nodules; its flips reflect only its size term. Four-category size flips occurred for {{F_lr4}} (CNN minus size, {{D_cnn_lr4}}; Table 2).

@TABLE 2

The CNN logits agreed closely between kernels (ICC, {{icc_cnn}}). The sharp member scored higher on average (mean difference, {{bias_cnn}}; LoA, {{loa_cnn}}). The AUC was {{auc_soft}} on soft and {{auc_sharp}} on sharp reconstructions (difference, {{dauc}}; {{dauc_ci}}).

## Public challenge model (post hoc)
The public LUNA25 baseline had an AUC of {{pub_auc_ind}} on the threshold set. On the primary pairs, its decision flipped for {{pub_F_ci}}. This exceeded the size decision (D, {{pub_D}}; {{pub_D_p}}) and the CNN (difference, {{pub_Dcnn}}; {{pub_Dcnn_p}}). Its logit ICC was {{pub_icc}} (Table 2). Flips involved {{pub_mal}} malignant and {{pub_ben}} benign nodules; {{pub_near_share}} lay within 1 logit of the threshold. Its positive rate on the annotated members was {{pub_pos}}, against {{sw_pos_size}} for the 6-mm rule. A size cut-off with the same positive rate ({{mt_pub3d_cut}} mm) flipped in {{mt_pub3d_size}} (D, {{mt_pub3d_D}}; {{mt_pub3d_p}}). The 2D version flipped for {{pub2_F}} (Table S11).

## Where flips occurred
Of the {{n_flip_cnn}} CNN flips, {{near_share}} occurred in nodules whose logit lay within 1 of the threshold; {{far}} nodules farther away flipped. A nodule was ruled out on the soft member only in {{dir_soft}} flips and on the sharp member only in {{dir_sharp}}. Flips involved {{flip_mal}} malignant and {{flip_ben}} benign nodules (Fig. 3). There were {{mf_n}} malignant flips ({{mf_per1000}} per 1000 cancers); {{mf_soft}} were ruled out on the soft member. By size, {{mf_lt6}} were < 6 mm (one without a segmented diameter), {{mf_6to8}} were 6 to < 8 mm and {{mf_8to15}} was 8 to < 15 mm. The size decision flipped in none of them (Table S9c). In the {{ge6_N}} nodules ≥ 6 mm, flips were {{ge6_cnn}} for the CNN and {{ge6_size}} for size (D, {{ge6_D}}).

@FIGURE 3

## Operating point and single models
When the CNN threshold was matched to the positive rate of the 6-mm rule, both flipped in about 3% ({{op6_cnn}} vs {{op6_size}}). At stricter matched points, the CNN flipped more (10 mm: {{op10_cnn}} vs {{op10_size}}; Table S9a). A threshold set on out-of-fold LUNA25 scores ({{lthr_cnn}}) gave {{lthr_sens}} sensitivity on NLST and {{lthr_F}} flips (D, {{lthr_D}}). Thresholds cross-fitted across five participant folds of the independent NLST set gave {{cf_sens}} sensitivity and {{cf_F}} flips (D, {{cf_D}}). Across the full sweep (Fig. 4), flip rates of every rule depended on the positive rate. At positive rates of 35% or less, size flipped in {{swl_size}} and the four models in {{swl_ai}}. Between 50% and 80%, all rules flipped in {{swm_all}}. Between positive rates of 30% and 85%, the public model flipped in {{swp_pub}}. Against a size cut-off matched to each model's own positive rate, D was {{mt_cnn_D}} for the CNN, {{mt_fmcib_D}} for FMCIB and {{mt_ctfm_D}} for CT-FM. At positive rates of 90% or more, size flipped in {{swh_size}} and the models in {{swh_ai}}. Per-seed ensembles flipped in {{seed_min}} to {{seed_max}}. Single models, each at its own 95%-sensitivity threshold, flipped in {{single_min}} to {{single_max}} (median, {{single_med}}); {{single_above}} flipped more often than the size decision (Table S10).

@FIGURE 4

## Supportive cohorts
The LUNA25 cohort included {{l_n}} pairs ({{l_mal}} malignant) in {{l_pt}} participants (Table 3). The CNN flipped for {{l_F_cnn}} and the size decision for {{l_F_lr6}} (D, {{l_D}}; {{l_D_p}}). No malignant nodule flipped. Sensitivity at the frozen threshold was {{lp_sens_frozen}}; at the LUNA25-derived threshold ({{lp_sens_l}}), flips were {{lp_F}} versus {{lp_size}} (D, {{lp_D}}). The thickness cohort included {{t_n}} pairs ({{t_mal}} malignant), mostly 2-mm versus 5-mm sections; flips were {{t_F_cnn}} versus {{t_F_lr6}}.

@TABLE 3

## Fix arm
Against the frozen CNN ({{F_cnn_pc}}), flips were [[FIX_A1_PC]] with test-time augmentation, [[FIX_A2_PC]] with kernel-augmentation fine-tuning and [[FIX_A3_PC]] with paired-consistency fine-tuning (change, [[FIX_A3_DF]]; Table 4). No arm met the prespecified success criteria. For paired-consistency fine-tuning, the upper confidence bound was below 0, but the McNemar test was not significant (unadjusted [[FIX_A3_P_UNADJ]]). AUC was non-inferior for [[FIX_AUC_ALL_NI]] arms. This arm changed the score scale: its threshold was [[FIX_A3_THR]] against [[FIX_A0_THR]]. Of the [[FIX_A0_NFLIP]] frozen-CNN flips, [[FIX_A3_GONE]] disappeared, but [[FIX_A3_NEW]] new flips appeared. With thresholds set on LUNA25, no arm significantly reduced flips (paired-consistency change, {{lthr_A3_dF}}; Table S9b).

@TABLE 4

# Discussion
On NLST reconstructions that differed only in kernel, a frozen CNN changed its rule-out decision for {{F_cnn_pc}} of nodules and the 6-mm size decision for {{F_lr6_pc}}. The primary result was inconclusive: the data showed neither non-inferiority within 2 pp nor a difference. Flips occurred near the threshold and mostly in benign nodules. A public challenge model, added post hoc, flipped more often than the 6-mm rule and the CNN. Against size rules with matched positive rates, however, no model flipped significantly more often. Flip rates thus depended mainly on the operating point.

A stable AUC did not mean stable decisions. Sybil kept its AUC across NLST kernel pairs [@simon], and our CNN also had almost the same AUC on both kernels. Yet it changed {{n_flip_cnn}} decisions. Kernel effects on nodule software have been shown for detection, volume and nodule type [@fu; @blazis; @mao]. Soliman reported Fleischner category changes in 5.2% of kernel pairs [@soliman]; our four-category size flips ({{F_lr4_pc}} and {{l_F_lr4_pc}}) were similar.

The flip rate depended on the operating point, so D compares rules at different positive rates. The sweep showed this for every model and for size (Fig. 4). At strict operating points, size flipped least. At the high positive rates used for rule-out, the foundation-model probes flipped least. No ranking held across all operating points. At a screening prevalence near 1%, the overall flip rate would approach the benign rate ({{flip_ben_pc}}). The 15-model ensemble was also more stable than most of its single models (median, {{single_med}}). A site that deploys one model or another threshold may therefore see a different flip rate. Because most flips lay near the threshold, flagging such nodules as uncertain [@peeters] could capture most of them. The score shift toward sharp kernels also suggests validating the threshold for each kernel family.

None of the prespecified fixes met the success criteria. The lower flip rate with paired-consistency fine-tuning ([[FIX_A0_PC]] to [[FIX_A3_PC]]) is exploratory. This fine-tuning moved the threshold ([[FIX_A0_THR]] to [[FIX_A3_THR]]), created new flips and gave no benefit with LUNA25 thresholds. Most checkpoints came from the first epoch, so paired training deserves a larger test.

The study asked whether decisions are reproducible, not whether the CNN adds value over size. On the annotated members, the CNN did not discriminate better than the diameter overall (AUC, {{auc_cnn_all}} vs {{auc_diam_all}}), but it did within size categories ({{auc_cnn_cat}} vs {{auc_diam_cat}}; Methods S6).

This study has limitations. First, the thresholds were set on the same NLST population; a LUNA25-derived threshold gave lower sensitivity and fewer flips, and cross-fitted thresholds gave similar results. Second, the size comparator was automatic. It agreed moderately with the NLST radiologist diameter (ICC, {{sv_icc}}; Methods S6). NLST holds one reader measurement per nodule, so reader flips could not be measured. Reader measurements vary more [@revel; @park], so size flips in practice may be more frequent. Third, pairs that failed the alignment check were not scored and may be less stable. Fourth, NLST scanners used filtered back-projection; current reconstructions were not studied. Fifth, a flip shows instability, not which decision is correct. Sixth, benign and malignant nodules came from different annotation collections, which can bias AUCs and thresholds but not within-nodule flips. Seventh, the index model was a small in-house CNN; only one public model was tested, post hoc. Finally, the LUNA25 cohort came from the same trial and was supportive only.

# Conclusion
In paired CT reconstructions of the same acquisitions, the kernel alone changed {{F_cnn_pc}} of the rule-out decisions of a frozen nodule malignancy CNN. The comparison with the 6-mm size decision was inconclusive. Flips occurred near the threshold and mostly in benign nodules. A public challenge model flipped more often than the 6-mm rule, but not significantly more often than a size rule with the same positive rate. In exploratory analyses, flip rates depended on the operating point and were higher for most single models. None of three prespecified fixes met the success criteria. These results suggest validating rule-out algorithms on each kernel and operating point that a site uses, and treating decisions near the threshold as uncertain.

# Declaration of generative AI and AI-assisted technologies in the writing process
During the preparation of this work the authors used Claude (Anthropic) in order to help write analysis code and draft and edit the manuscript text. After using this tool, the authors reviewed and edited the content as needed and take full responsibility for the content of the publication.

# Data availability
All images and annotations are public (NCI Imaging Data Commons; LUNA25 on Zenodo). The analysis code, aggregate results, protocol and amendment log are in a public repository (link on the title page). Model weights, pair lists of public series identifiers and fold assignments are available from the corresponding author on request.

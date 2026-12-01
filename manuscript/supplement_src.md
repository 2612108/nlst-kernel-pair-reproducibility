@TITLE Supplementary material

Stability of AI rule-out decisions for lung nodules across paired CT reconstruction kernels

# Methods S1. Protocol and amendments
The study protocol (version 1.0) was frozen on November 29, 2026, before any second reconstruction was downloaded or scored. It defined the hypotheses, cohorts, kernel families, image processing, frozen models and thresholds, endpoints, the non-inferiority margin and the statistical methods. All later changes were written into a dated amendment log before the data they concerned were seen.

Amendment 1 (November 29, 2026) was written after the pilot crop and before any second member was scored; no score or label had been seen. In the pilot, a re-cut of the annotated member from a NIfTI copy differed by one voxel from the archived block for 7 of 119 nodules, because the copy stored the geometry in single precision. The archived block was therefore used as the annotated member, and the NIfTI re-cut was kept only as a check. The pilot also showed series whose slice positions were not uniform and one scrambled archived volume. An image-only alignment rule was therefore added (Methods S2). The go/no-go rule of the pilot was unchanged.

Amendment 2 (November 30, 2026) defined the fix arm (Methods S5). It was written after the primary result was known and before any fix-arm model was trained or scored. It did not change the primary endpoint, the thresholds or the alignment rule.

Amendment 3 (December 1, 2026) was written after the primary, secondary and fix-arm results and is post hoc. Before the public model scored any nodule, it fixed the model (official LUNA25 challenge baseline), its input, its threshold rule, its endpoints and an operating-point sweep (Methods S7). It did not change any earlier endpoint or analysis set.

The pilot study checked the pipeline and a prespecified go/no-go signal (a flip proportion ≥ 3% or a median absolute logit change > 0.30). Of 129 cropped pilot nodules, 10 second series did not contain the nodule; the remaining 119 were checked, and 10 failed the alignment rule, leaving {{sa_pilot_n}} analyzed. The pilot was scored after Amendment 1, and the go/no-go rule was applied once to these scores. Pilot nodules are part of the primary cohort; a sensitivity analysis excludes them.

Time stamps. Every step was committed to a version-controlled repository before the next step: protocol and frozen thresholds (commit 903877d, November 29, 2026, 13:45 UTC); Amendment 1 (c2f4f30, 14:28 UTC, before any pair was scored); pilot result (6dcbf79, November 30, 03:24 UTC); full primary analysis (a6e0db4, 06:48 UTC); Amendment 2 (533a7e8, 08:34 UTC, before any fix-arm training); Amendment 3 (ff01052, December 1, 15:35 UTC, before the public model was scored). The repository is public (link on the title page).

# Methods S2. Pair selection, image processing and alignment check
Series metadata came from the IDC index (release v25). For each annotated series, a second series qualified if it belonged to the same examination, was axial, came from the same scanner manufacturer and had the same slice thickness, tube voltage and tube current (the same acquisition), but had a different reconstruction kernel. When several series qualified, the series with the same reconstruction field of view was preferred, then a series from the opposite kernel family, then the lowest series identifier. The prespecified kernel families were soft (STANDARD, B30f, B31f, B, C, FC10, FC11, FC01 and FC02) and sharp (BONE, LUNG, B50f, B60f, B70f, B80f, D, FC51, FC30 and FC53). All primary pairs had one soft and one sharp member (Table S1). Before download, {{n_elig}} nodules ({{cc_mal}} malignant) in {{cc_pt}} participants had a qualifying pair ({{cc_alt_series}} second series, {{cc_alt_gb}} GB); these series were streamed from IDC, cropped and deleted.

The annotated member was the archived 64 × 128 × 128-voxel block (z, y, x) at native spacing, centered on the annotation point in patient coordinates and padded with −1024 Hounsfield units (HU). The second member was cut from its DICOM series with the same function and the same reader, around the same point. The two members share a frame of reference, so the block centers describe the same physical point. Model inputs were derived from the blocks with identical code for both members. The CNN input was resampled to 1-mm voxels and windowed to −1000 to 400 HU, and the network used the central 32-mm cube. FMCIB used a 50-mm cube at 1 mm, and CT-FM a 64-mm cube at 1 mm in raw HU. The segmentation network used a 64^{3} grid at 0.7 mm centered on the same point (linear interpolation).

Alignment check (Amendment 1). Both members were resampled to the common 0.7-mm grid. A pair was analyzed only if the second series contained the nodule location, the normalized cross-correlation of the two members was at least 0.80, and the best integer shift within ±3 voxels was 0 in every axis. The check used images only, before any score or label was joined. In the primary cohort, {{n_nocov}} nodules failed the coverage rule and {{n_qc}} nodules in {{n_qc_series}} series failed the alignment rule.

Pipeline checks. The CNN, FMCIB and CT-FM inputs of all re-processed annotated members equaled the arrays used to set the thresholds. The re-scored probabilities of the annotated members matched the frozen scores (largest absolute difference below 0.001 for all models).

@TABLE S1

# Methods S3. Models and comparators
CNN. The primary model was a three-dimensional residual network with three convolutional stages (16, 32 and 64 channels), global average pooling and 0.21 million parameters, developed in-house before this study. It was trained from random initialization on the LUNA25 training set in five participant-level folds, with three seeds per fold, using class-weighted cross-entropy, the AdamW optimizer, a cosine learning-rate schedule and flip, rotation, translation and intensity augmentation. An inner validation set (15% of training participants) selected the epoch. For the NLST cohorts, the mean probability of all 15 models was the score. For the LUNA25 pair cohort, each nodule was scored by the three seed models of the fold that held out its participant.

Foundation-model probes. FMCIB [@fmcib] and CT-FM [@ctfm] features were extracted with frozen weights (4096 and 512 dimensions) and classified with L2-regularized logistic regression trained on LUNA25 (five fold probes, mean probability). These probes were secondary models. FMCIB was pretrained on DeepLesion lesions. CT-FM was pretrained without labels on CT scans from IDC, which may include NLST series; no labels of this study were used in pretraining.

Brock model. The full Brock model with spiculation [@brock] was computed for nodules linked to the NLST radiologist record of a non-calcified nodule ≥ 4 mm in the same screening round. The record supplied attenuation, spiculation, lobe, nodule count and emphysema; age and sex came from the participant table. Family history is not in the public NLST data and was set to absent. For each member, the automatic long-axis diameter replaced the recorded size, so only the size term differed between members. Its threshold ({{thr_brock}}) was set by the 95%-sensitivity rule on the annotated members before any second member was scored.

Size comparator. The segmentation network was a three-dimensional U-shaped encoder–decoder with four resolution levels, developed in-house before this study and trained only on LIDC-IDRI with outlines of individual readers. The largest connected component near the block center was kept. On the axial slice with the largest mask area, the long axis was the largest distance between two mask points, and the short axis was the largest extent perpendicular to it. The mean diameter was the mean of the two axes, rounded to 0.1 mm as in Lung-RADS v2022. The binary size decision was positive at ≥ 6 mm; the size categories were < 6 mm (category 2), 6 to < 8 mm (3), 8 to < 15 mm (4A) and ≥ 15 mm (4B). Attenuation-specific rules of Lung-RADS were not applied.

Thresholds. Each threshold was the 5th percentile of the scores of the {{thr_nmal}} malignant nodules among {{thr_n}} independent NLST nodules (annotated reconstructions), that is, a fixed 95% sensitivity. The rule was prespecified in the study protocol and applied unchanged to every model.

# Methods S4. Kernel-specific (Mondrian) conformal rule-out thresholds
For each model, participants of the primary cohort were split at random into five folds. In each fold, a lower-tail split-conformal threshold was computed from the scores of malignant nodules in the other four folds: the ⌊α(n + 1)⌋-th smallest score with α = 0.05, so that an exchangeable malignant nodule falls below it with probability at most 5% [@vovk; @angelopoulos]. The pooled scheme used the soft and sharp members together; the Mondrian scheme computed one threshold per kernel family. Miss rate (malignant nodules ruled out), specificity (benign nodules ruled out) and decision flips were then computed in the held-out fold. This analysis is exploratory: it reuses the primary cohort for calibration by cross-fitting.

@TABLE S2

@TABLE S3

@TABLE S4

@TABLE S5

@TABLE S6

@TABLE S7

# Methods S5. Fix arm (protocol Amendment 2)
Data separation. Training and validation used LUNA25 only (6163 nodule annotations, 2120 participants) with the participant-level five-fold split of the frozen CNN. For fold *k*, training participants were those of the other four folds minus 15% held out as the inner validation set, which selected the checkpoint (highest AUC). No participant of the primary NLST pairs is in LUNA25.

Arms. All arms start from the 15 frozen checkpoints (three seeds × five folds), and the mean probability is the score. A0 is the frozen CNN at its frozen threshold. A1 (test-time augmentation, no training) averages the probabilities of four views of the 1-mm input: the original, Gaussian blur with σ = 0.75 and 1.5 voxels, and an unsharp mask (σ = 1.0, amount 0.75), each clipped to the input range. A2 (kernel-augmentation fine-tuning) trains each checkpoint for 20 epochs with AdamW (learning rate 10^{−4}, cosine schedule, weight decay 10^{−3}, batch 32) and class-weighted cross-entropy. The original augmentation is used. In addition, each sample receives, with probability 0.8, either a Gaussian blur (σ from 0.3 to 1.2 voxels) or an unsharp mask (σ from 0.5 to 1.5, amount from 0.3 to 1.5). White noise follows (standard deviation 0 to 0.04 of the input range, about 0 to 56 HU). A3 (paired-consistency fine-tuning) is A2 plus, for each training nodule with a second-kernel member in the LUNA25 pair set, that member in the same batch with the same spatial augmentation. Its loss is the cross-entropy of both members plus the mean squared difference of their logit margins (weight 1.0). Second-kernel images of inner-validation and held-out participants are never used in training. The checkpoint of A2 and A3 is the epoch with the best inner-validation AUC.

Thresholds. Each arm receives its own threshold by the same rule (5th percentile of malignant scores among the {{cc_indep}} independent NLST nodules inside the scanned volume); A0 keeps its frozen threshold.

Endpoints. E1: the change in flip proportion against A0 on the {{n}} primary pairs, with a participant-level bootstrap CI and the exact McNemar test; fewer flips require an upper 95% bound below 0 and a Holm-adjusted *p* < 0.05 across the three arms. E2: the change in AUC against A0, with a non-inferiority margin of 0.01 (lower 95% bound above −0.01), on the {{cc_indep}} independent NLST nodules and on the pooled out-of-fold LUNA25 predictions. A fix succeeds only if E1 and both E2 tests hold. Secondary, descriptive endpoints are the flip change on out-of-fold LUNA25 pairs, D against the size decision, sensitivity and specificity by kernel family, and logit agreement.

Thresholds obtained. Applied to the re-scored frozen CNN on the {{cc_indep}} in-volume nodules ([[FIX_THR_NMAL]] malignant), the rule gave [[FIX_A0_THR_RULE]]; as prespecified, A0 kept its frozen threshold of [[FIX_A0_THR]] (set on all {{thr_n}} nodules, {{thr_nmal}} malignant). The re-scored A0 probabilities on the primary pairs matched the primary run (largest difference < 0.001). The thresholds were [[FIX_A1_THR]] (A1), [[FIX_A2_THR]] (A2) and [[FIX_A3_THR]] (A3).

Training outcome. The A3 checkpoint was the first epoch in [[FIX_A3_EP0]] models and the A2 checkpoint in [[FIX_A2_EP0]] models.

Descriptive extras (computed after the fix-arm result, not prespecified). Because fine-tuning can change the score scale, logit differences between kernels are not comparable across arms. We therefore report the standard deviation (SD) of the logits of both members pooled, and the ratio of the SD of the sharp-minus-soft logit difference to that SD. The logit SD was [[FIX_A0_LSD]] (A0), [[FIX_A1_LSD]] (A1), [[FIX_A2_LSD]] (A2) and [[FIX_A3_LSD]] (A3); the ratio was [[FIX_A0_REL]], [[FIX_A1_REL]], [[FIX_A2_REL]] and [[FIX_A3_REL]]. Flips in malignant nodules were [[FIX_A0_MAL]] (A0), [[FIX_A1_MAL]] (A1), [[FIX_A2_MAL]] (A2) and [[FIX_A3_MAL]] (A3); in benign nodules, [[FIX_A0_BEN]], [[FIX_A1_BEN]], [[FIX_A2_BEN]] and [[FIX_A3_BEN]]. Of the [[FIX_A0_NFLIP]] A0 flips, [[FIX_A3_BOTH]] also flipped with A3 and [[FIX_A3_GONE]] did not; A3 had [[FIX_A3_NEW]] flips that A0 did not have.

@TABLE S8

# Methods S6. Exploratory analyses added before submission
These analyses were not prespecified. They were added after an internal review and used only existing scores, except that the 15 frozen fold models were re-run (on a CPU) to obtain single-model scores. Confidence intervals and tests follow the main analysis.

Size strata and malignant flips. Flips were compared in nodules with a mean diameter ≥ 6 mm on the annotated member ({{ge6_N}} nodules, {{ge6_mal}} malignant), where a rule-out could change management: CNN {{ge6_cnn}}, size {{ge6_size}} (D, {{ge6_D}}; {{ge6_p}}). Of the {{mf_n}} malignant CNN flips, {{mf_soft}} were ruled out on the soft member only and {{mf_sharp}} on the sharp member only; {{mf_noseg}} had no segmented diameter, and the size decision flipped in {{mf_size_also}} of them (Table S9c).

Operating points. For size cut-offs of 4 to 10 mm, the CNN threshold was set to the quantile that gave the same positive rate on the annotated members. Flips of both rules were then compared (Table S9a). Thresholds were also set outside the NLST test population, as the 5th percentile of malignant out-of-fold LUNA25 scores of each arm. The same LUNA25-derived threshold was applied to the LUNA25 pairs (Table S9b). In a cross-fitted variant, participants of the {{cc_indep}} independent NLST nodules were split into five folds, and each primary pair received the threshold computed from malignant nodules of the other four folds: sensitivity {{cf_sens}}, flips {{cf_F}}, D {{cf_D}}.

Cluster-aware test. A participant-level bootstrap test of the primary D (2000 resamples) gave {{bp_p}}; the half-width of the 95% CI was {{bp_hw}} pp.

Discrimination of the diameter. On the annotated members of the primary pairs, the AUC was {{auc_cnn_all}} for the CNN and {{auc_diam_all}} for the mean diameter. Within the four size categories ({{cat_ns}} nodules), the AUC ranged from {{auc_cnn_cat}} for the CNN and from {{auc_diam_cat}} for the diameter (confidence intervals in Table S12b; exploratory). The pooled AUC on the annotated members is lower than the AUC within each kernel family because the annotated members mix soft and sharp reconstructions, whose scores are shifted (mean sharp-minus-soft logit difference, {{bias_cnn}}).

Single models. Each of the 15 fold models and each of the three per-seed ensembles received its own threshold by the 95%-sensitivity rule on the {{cc_indep}} in-volume independent NLST nodules (Table S10).

LUNA25 pair composition. In LUNA25, a pair with one soft and one sharp member was preferred; {{opp_nonopp}} of {{l_n}} pairs had another combination, including {{l_other}} annotated members with a kernel outside the prespecified lists (Table S1). With only soft–sharp pairs ({{opp_n}}), D was {{opp_D}}.

Size comparator against radiologists. For the {{sv_n}} nodules linked to the NLST radiologist record, the automatic long axis agreed moderately with the recorded diameter (ICC, {{sv_icc}}; median absolute difference, {{sv_mad}} mm; mean difference, {{sv_bias}} mm), and the ≥ 6 mm decision agreed in {{sv_agree6}}.

Logit distance. The {{far_N}} nodules with a CNN logit more than 1 from the threshold were {{ld_mal}} malignant and {{ld_ben}} benign; the equality of this count with the number of benign nodules is a coincidence. The median distance was {{ld_med_mal}} for malignant and {{ld_med_ben}} for benign nodules.

Prevalence reweighting. The primary cohort is enriched with cancers (31%). Flip rates were reweighted to a malignancy prevalence of 1%, 2% and 4%, as the prevalence-weighted mean of the flip rates in malignant and benign nodules (Table S12a). At 1%, flips were {{pw_cnn}} for the CNN, {{pw_size}} for size (D, {{pw_D}}) and {{pw_pub}} for the public model (D, {{pw_Dpub}}).

Within-category discrimination. Participant-level bootstrap 95% CIs were added for the AUC of the CNN and of the mean diameter within each size category (Table S12b).

Second size measure. A rule-based measure without learning was computed on both members: the diameter of the largest sphere inside the region above −400 HU at the block center. Its cut-off was set to the positive rate of the 6-mm rule. It flipped in {{ss_F}} (CNN minus measure, {{ss_D}}). It agreed poorly with the segmenter (Spearman, {{ss_rho}}) and takes coarse values, so it is not a validated size tool (Table S12c).

One nodule per participant. The CI of D in this analysis is a bootstrap over the selected nodules (Table S2).

@TABLE S9

@TABLE S10

# Methods S7. Public challenge model (post hoc, Amendment 3)
Model. The official LUNA25 challenge baseline (DIAGNijmegen/luna25-baseline-public, commit eff2776, Apache 2.0 license) [@luna25ch] was used with the weights released by the organizers and its own code, unchanged. The three-dimensional I3D network was the index public model; the two-dimensional ResNet18 was supplementary. The released weights were trained on the LUNA25 development data, which contain only NLST participants. Participants of the primary cohort are not in LUNA25, so the model never saw them. The organizers' training split is not public, so the model is not out-of-fold for any LUNA25 nodule.

Input. Each member was processed with the challenge's own block-level patch extraction: a 64-voxel cube (3D) or a single axial 64 × 64 patch (2D) spanning 50 mm, centered on the block center, linear interpolation, intensities clipped to −1000 to 400 HU and scaled to 0 to 1, without augmentation. The same native blocks as for the other models were used. The output was the sigmoid probability.

Threshold and endpoints. The threshold was the 5th percentile of the scores of the {{thr_nmal}} malignant annotated members among the {{thr_n}} independent NLST nodules ({{pub_thr}} for 3D, {{pub2_thr}} for 2D). It was written, with file checksums, before any second member was scored. Flips, D against the size decision and the difference against the CNN were computed with the same code as the main analysis (participant-level bootstrap, exact McNemar test, no multiplicity adjustment). The Spearman correlation between public-model and CNN scores on the annotated members was {{pub_rho}}. In LUNA25 pairs, the annotated member may have been in the model's training data (AUC on these members, {{pubL_auc}}; sensitivity at the threshold, {{pubL_sens}}). These flips are therefore descriptive only.

Operating-point sweep. For each model and for the mean diameter, the threshold was set to the quantile of the annotated-member scores that gave a positive rate of 5% to 95% (steps of 2.5%). The flip proportion at each point received a participant-level bootstrap 95% CI (2000 resamples); the thresholds were held fixed within the bootstrap (Fig. 4). After an internal review, each model was also compared with a size cut-off giving the same positive rate as the model's 95%-sensitivity threshold (same bootstrap and McNemar test).

@TABLE S11

@TABLE S12

# Methods S8. Size-category transitions and excluded pairs (descriptive)
Size-category transitions. The four Lung-RADS size categories of the soft and the sharp member were cross-tabulated (Table S13). Categories changed in {{cat_any}} nodules, never by more than one category. The sharp member gave the lower category in {{cat_down}} and the higher in {{cat_up}}. Only {{cat_cnn_both}} of the {{n_flip_cnn}} CNN flips coincided with a category change, so the two rules flipped in different nodules.

Excluded pairs. The {{ex_n}} nodules excluded by the alignment check came from {{n_qc_series}} series and held fewer cancers than the analyzed pairs ({{ex_mal}} vs {{an_mal}}). Their second series more often had non-uniform slice spacing ({{ex_nonuni}} nodules), and their median normalized cross-correlation was low (Table S14). No scores were computed for them.

@TABLE S13

@TABLE S14

# References

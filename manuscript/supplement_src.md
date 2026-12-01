@TITLE Electronic Supplementary Material

Stability of AI rule-out decisions for lung nodules across paired CT reconstruction kernels

# Methods S1. Protocol and amendments
The study protocol (version 1.0) was frozen on November 29, 2026, before any second reconstruction was downloaded or scored. It defined the hypotheses, cohorts, kernel families, image processing, frozen models and thresholds, endpoints, the non-inferiority margin and the statistical methods. All later changes were written into a dated amendment log before the data they concerned were seen.

Amendment 1 (November 29, 2026) was written after the pilot crop and before any second member was scored; no score or label had been seen. In the pilot, a re-cut of the annotated member from a NIfTI copy differed by one voxel from the archived block for 7 of 119 nodules, because the copy stored the geometry in single precision. The archived block was therefore used as the annotated member, and the NIfTI re-cut was kept only as a check. The pilot also showed series whose slice positions were not uniform and one scrambled archived volume. An image-only alignment rule was therefore added (Methods S2). The go/no-go rule of the pilot was unchanged.

Amendment 2 (November 30, 2026) defined the fix arm (Methods S5). It was written after the primary result was known and before any fix-arm model was trained or scored. It did not change the primary endpoint, the thresholds or the alignment rule.

The pilot study (129 nodules cropped, {{sa_pilot_n}} analyzed) checked the pipeline and a prespecified go/no-go signal (a flip proportion ≥ 3% or a median absolute logit change > 0.30). Pilot nodules are part of the primary cohort; a sensitivity analysis excludes them.

# Methods S2. Pair selection, image processing and alignment check
Series metadata came from the IDC index (release v25). For each annotated series, a second series qualified if it belonged to the same examination, was axial, came from the same scanner manufacturer and had the same slice thickness, tube voltage and tube current (the same acquisition), but had a different reconstruction kernel. When several series qualified, the series with the same reconstruction field of view was preferred, then a series from the opposite kernel family, then the lowest series identifier. The prespecified kernel families were soft (STANDARD, B30f, B31f, B, C, FC10, FC11, FC01 and FC02) and sharp (BONE, LUNG, B50f, B60f, B70f, B80f, D, FC51, FC30 and FC53). All primary pairs had one soft and one sharp member (Table S1). Before download, {{n_elig}} nodules ({{cc_mal}} malignant) in {{cc_pt}} participants had a qualifying pair ({{cc_alt_series}} second series, {{cc_alt_gb}} GB); these series were streamed from IDC, cropped and deleted.

The annotated member was the archived 64 × 128 × 128-voxel block (z, y, x) at native spacing, centered on the annotation point in patient coordinates and padded with −1024 HU. The second member was cut from its DICOM series with the same function and the same reader, around the same point. The two members share a frame of reference, so the block centers describe the same physical point. Model inputs were derived from the blocks with identical code for both members. The CNN input was resampled to 1-mm voxels and windowed to −1000 to 400 HU, and the network used the central 32-mm cube. FMCIB used a 50-mm cube at 1 mm, and CT-FM a 64-mm cube at 1 mm in raw HU. The segmentation network used a 64^{3} grid at 0.7 mm centered on the same point (linear interpolation).

Alignment check (Amendment 1). Both members were resampled to the common 0.7-mm grid. A pair was analyzed only if the second series contained the nodule location, the normalized cross-correlation of the two members was at least 0.80, and the best integer shift within ±3 voxels was 0 in every axis. The check used images only, before any score or label was joined. In the primary cohort, {{n_nocov}} nodules failed the coverage rule and {{n_qc}} nodules in {{n_qc_series}} series failed the alignment rule.

Pipeline checks. The CNN, FMCIB and CT-FM inputs of all re-processed annotated members equaled the arrays used to set the thresholds. The re-scored probabilities of the annotated members matched the frozen scores (largest absolute difference below 0.001 for all models).

@TABLE S1

# Methods S3. Models and comparators
CNN. The primary model was a three-dimensional residual network with three convolutional stages (16, 32 and 64 channels), global average pooling and 0.21 million parameters, developed in-house before this study. It was trained from random initialization on the LUNA25 training set in five participant-level folds, with three seeds per fold, using class-weighted cross-entropy, the AdamW optimizer, a cosine learning-rate schedule and flip, rotation, translation and intensity augmentation. An inner validation set (15% of training participants) selected the epoch. For the NLST cohorts, the mean probability of all 15 models was the score. For the LUNA25 pair cohort, each nodule was scored by the three seed models of the fold that held out its participant.

Foundation-model probes. FMCIB [@fmcib] and CT-FM [@ctfm] features were extracted with frozen weights (4096 and 512 dimensions) and classified with L2-regularized logistic regression trained on LUNA25 (five fold probes, mean probability). These probes were secondary models.

Brock model. The full Brock model with spiculation [@brock] was computed for nodules linked to the NLST radiologist record of a non-calcified nodule ≥ 4 mm in the same screening round. The record supplied attenuation, spiculation, lobe, nodule count and emphysema; age and sex came from the participant table. Family history is not in the public NLST data and was set to absent. For each member, the automatic long-axis diameter replaced the recorded size, so only the size term differed between members. Its threshold ({{thr_brock}}) was set by the 95%-sensitivity rule on the annotated members before any second member was scored.

Size comparator. The segmentation network was a three-dimensional U-shaped encoder–decoder with four resolution levels, developed in-house before this study and trained only on LIDC-IDRI with outlines of individual readers. The largest connected component near the block center was kept. On the axial slice with the largest mask area, the long axis was the largest distance between two mask points, and the short axis was the largest extent perpendicular to it. The mean diameter was the mean of the two axes, rounded to 0.1 mm as in Lung-RADS v2022. The binary size decision was positive at ≥ 6 mm; the size categories were < 6 mm (category 2), 6 to < 8 mm (3), 8 to < 15 mm (4A) and ≥ 15 mm (4B). Attenuation-specific rules of Lung-RADS were not applied.

Thresholds. Each threshold was the 5th percentile of the scores of the {{thr_nmal}} malignant nodules among {{thr_n}} independent NLST nodules (annotated reconstructions), that is, a fixed 95% sensitivity. The same rule had been fixed before this study for another analysis; it was applied here unchanged.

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

@TABLE S8

# References

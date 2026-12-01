@TITLE Stability of AI rule-out decisions for lung nodules across paired CT reconstruction kernels

@ABSTRACT
**Objectives** Nodule malignancy models are often proposed to rule out benign nodules at a fixed threshold. It is unknown how often the CT reconstruction kernel alone changes such decisions. We compared these decision flips with flips of the size-based Lung-RADS decision.

**Materials and methods** This retrospective study used paired soft- and sharp-kernel reconstructions of the same National Lung Screening Trial (NLST) acquisitions. A frozen convolutional neural network (CNN) trained on LUNA25 was applied at a prespecified 95%-sensitivity threshold. The comparator was an automatic mean diameter ≥ 6 mm. The primary endpoint was the difference (D) between flip proportions (non-inferiority margin, +2 percentage points [pp]). Secondary cohorts were out-of-fold LUNA25 pairs and slice-thickness pairs. Three prespecified fixes were tested.

**Results** The primary cohort had 1318 nodules (404 malignant) in 330 participants. The CNN decision flipped in 4.0% and the size decision in 3.0% (D, +0.99 pp; 95% CI: −0.39, 2.41; *p* = 0.20); non-inferiority was not shown. In 3633 LUNA25 pairs, flips were 6.3% versus 3.3% (D, +3.03 pp; 95% CI: 1.99, 4.07; *p* < 0.001), all in benign nodules, similar to four-category size flips (6.5%). Across slice thicknesses, flips were 12.5% versus 6.1%. [[FIX_ABS]]

**Conclusion** The kernel alone changed the rule-out decision of a frozen CNN for 4.0% to 6.3% of nodules. Compared with the size decision, the primary result was inconclusive, and the CNN flipped more often in the secondary cohort. Most flips were in benign nodules near the threshold.

@KEYPOINTS
**Question** Can the choice of CT reconstruction kernel alone change whether a nodule malignancy algorithm rules out a screen-detected lung nodule?

**Findings** On paired reconstructions, the algorithm decision changed for 4.0% to 6.3% of nodules and the 6-mm size decision for 3.0% to 3.3%.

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

The NLST enrolled 53,454 adults at high risk between 2002 and 2004 and offered three annual screens [@nlst; @nlsttcia]. CT series were retrieved from the National Cancer Institute Imaging Data Commons (IDC; release v25) in November 2026 [@idc]. Nodules came from three expert annotation collections. NLST-Sybil and NLSTSeg mark screen-detected cancers, and LIDC-annot-NLST501 marks nodules read with the LIDC protocol [@sybilds; @nlstseg; @lidcnlst]. A nodule was malignant if it matched an annotated cancer and benign if it was an LIDC-protocol nodule in a participant never diagnosed with lung cancer during the trial. Participants included in LUNA25 were excluded, because LUNA25 was used for model training. This left 2617 independent nodules (745 malignant), of which 2613 lay inside the scanned volume and could be paired.

## Paired reconstructions
For each annotated series, we searched the same examination for another axial series from the same scanner. It had to have the same slice thickness, tube voltage and tube current, but a different kernel. Kernels were grouped before the analysis as soft (for example, B30f, STANDARD, C and FC10) or sharp (B50f, BONE, LUNG, D and FC51). Every pair had one soft and one sharp member (ESM Table S1). A pair was found for 1452 nodules in 360 participants (Fig. 1).

Both members were processed in the same way. The annotation point in scanner coordinates is shared by the two reconstructions. A block of 64 × 128 × 128 voxels was cut around this point from each member, and all model inputs were derived from these blocks. Before any score was computed, an image-only check was applied (Amendment 1). The second series had to contain the nodule. The normalized cross-correlation between the two members had to be at least 0.80, with a best integer shift of 0 voxels (ESM Methods S2).

## Index model, comparators and operating points
The primary index model was a three-dimensional residual CNN with 0.21 million parameters, previously developed in-house. It was trained on the public LUNA25 training set (6163 nodule annotations in 2120 NLST participants) [@luna25img; @luna25ann; @luna25ch] in five participant-level folds with three seeds. The mean probability of the 15 models was the score. Secondary models were logistic probes on frozen features of two foundation models, FMCIB and CT-FM [@fmcib; @ctfm; @lighter], trained on LUNA25. The Brock model [@brock] was computed with the NLST radiologist record and the automatic long-axis diameter of each member, for nodules linked to that record (ESM Methods S3).

The size comparator was a three-dimensional U-shaped segmentation network, previously developed in-house and trained only on LIDC-IDRI [@lidc]. It was applied to each member on a 0.7-mm grid. The mean diameter (the mean of the long and short axes on the axial slice of largest area) was computed as in Lung-RADS v2022 [@lungrads]. The binary size decision was positive at ≥ 6 mm. The four size categories were < 6, 6 to < 8, 8 to < 15 and ≥ 15 mm.

Each rule-out threshold was the 5th percentile of the scores of malignant nodules (95% sensitivity) on the annotated reconstructions of 2617 independent NLST nodules (745 malignant). It was 0.069 for the CNN, 0.077 for FMCIB, 0.193 for CT-FM and 0.021 for the Brock model. A score at or above the threshold meant "not ruled out". Models, thresholds and processing were frozen, with file checksums, before any second reconstruction was scored.

## Endpoints
A flip was a decision that differed between the two members of a pair. The primary endpoint was D = F_{CNN} − F_{size}, the difference between the flip proportions of the CNN and of the binary size decision. The CNN was non-inferior if the upper 95% confidence bound of D was below +2 percentage points (pp). It was less reproducible if the lower bound was above 0. A confidence interval including 0 was not called equivalence unless it lay within ±2 pp. The margin was set below the 5.2% category change reported for kernel pairs [@soliman]; it allows one extra changed decision per 50 nodules.

Prespecified secondary endpoints compared the flips of FMCIB, CT-FM and the Brock model with those of the size decision, and the CNN with four-category size flips. Agreement of logit scores used Bland–Altman limits of agreement (LoA) and the intraclass correlation coefficient ICC(2,1) [@blandaltman; @koo]. We also report AUC and sensitivity by kernel family, and flips by vendor, kernel pair, size, label and distance from the threshold. We also derived kernel-specific (Mondrian) conformal rule-out thresholds at a 5% miss level [@vovk; @angelopoulos] (ESM Methods S4).

Two secondary cohorts used the same pair rule and alignment check. In LUNA25 kernel pairs, each nodule was scored only by the fold models that had not been trained on its participant. In thickness pairs, the members had the same kernel but a different slice thickness; this substudy was descriptive.

## Fix arm
Amendment 2 defined three fixes, all starting from the 15 frozen CNN checkpoints and trained on LUNA25 only. Arm A1 averaged predictions over four views of the input: the original, two Gaussian blurs and an unsharp mask [@tta]. Arm A2 fine-tuned each model for 20 epochs with random blurring, sharpening and noise that imitate a kernel change. Arm A3 added the second-kernel member of LUNA25 pairs from training participants, with a loss term that penalized different outputs for the two members. Checkpoints were selected on inner validation participants, and each arm received a threshold by the same 95%-sensitivity rule (ESM Methods S5). The fix endpoint (E1) was the change in flip proportion against the frozen CNN on the primary pairs. Fewer flips required an upper 95% confidence bound below 0 and a Holm-adjusted *p* < 0.05. The safety endpoint (E2) was non-inferior AUC (margin 0.01) on the 2613 independent NLST nodules and on out-of-fold LUNA25 predictions. A fix succeeded only if E1 and both E2 tests were met.

## Statistical analysis
All 95% confidence intervals came from participant-level bootstrap with 2000 resamples, because a participant could have several nodules [@efron]. Flip proportions were compared with the exact McNemar test on discordant nodules. The secondary models were Holm-adjusted. Sensitivity analyses excluded the 109 nodules of the pilot study and used one random nodule per participant. Analyses used Python 3.12 with PyTorch, scikit-learn and SimpleITK. An AI assistant (Claude; Anthropic) helped write analysis code and draft the manuscript; the authors checked all analyses and text.

# Results
## Cohorts
The primary cohort included 1318 nodules (404 malignant, 914 benign) in 330 participants (mean age, 62.9 ± 5.3 years; 201 men). Of 1452 nodules with a pair, 36 were excluded because the second series did not contain the nodule, and 98 failed the alignment check (Fig. 1; Table 1). Scanners were from GE (594 nodules), Siemens (572), Philips (109) and Toshiba (43). The annotated member was the sharp one for 1053 nodules (80%). Re-scored annotated members reproduced the frozen scores (largest probability difference < 0.001).

@FIGURE 1

@TABLE 1

## Primary endpoint
The CNN decision flipped for 53 of 1318 (4.0%); 95% CI: 2.9, 5.2. The size decision flipped for 40 of 1318 (3.0%); 95% CI: 2.1, 4.2. The difference was +0.99 percentage points (pp); 95% CI: −0.39, 2.41. The discordant nodules numbered 51 (CNN only) and 38 (size only; *p* = 0.20). Non-inferiority was not shown, because the upper bound exceeded +2 pp. No significant difference was shown either (Fig. 2). The result was similar without the pilot nodules (D, +0.83 pp; 95% CI: −0.65, 2.28; *p* = 0.32) and with one nodule per participant (D, +0.91 pp; *p* = 0.65; ESM Table S2).

@FIGURE 2

## Secondary models and agreement
Table 2 shows all models. FMCIB flipped for 62 of 1318 (4.7%) (D, +1.67 pp; 95% CI: 0.08, 3.32; Holm-adjusted *p* = 0.08). CT-FM flipped for 41 of 1318 (3.1%) (D, +0.08 pp; 95% CI: −1.36, 1.50), within the margin. The Brock model flipped for 3 of 303 (1.0%) linked nodules. Four-category size flips occurred for 65 of 1318 (4.9%); the CNN did not differ from them (D, −0.91 pp; 95% CI: −2.56, 0.67).

@TABLE 2

The CNN logits agreed closely between kernels (ICC, 0.988). The sharp member scored higher on average (mean difference, +0.13; LoA, −0.53 to 0.79). The AUC was 0.925 on soft and 0.927 on sharp reconstructions (difference, 0.001; 95% CI: −0.004, 0.006). Sensitivity at the threshold was 93.6% and 94.3% (ESM Table S3).

## Where flips occurred
Of the 53 CNN flips, 96% occurred in nodules whose logit lay within 1 of the threshold. Only 2 of 914 (0.2%) nodules farther from the threshold flipped. A nodule was ruled out on the soft member only in 42 flips and on the sharp member only in 11. Flips involved 7 of 404 (1.7%) malignant and 46 of 914 (5.0%) benign nodules (Fig. 3). By vendor, CNN flips were 9 of 109 (8.3%) for Philips, against 3 of 109 (2.8%) for size (D, +5.50 pp; 95% CI: 1.15, 9.68). They were 19 of 594 (3.2%) for GE and 25 of 572 (4.4%) for Siemens (vendor test, *p* = 0.049; ESM Table S4). With the frozen threshold, the miss rate of malignant nodules was 6.4% on soft and 5.7% on sharp reconstructions; kernel-specific conformal thresholds gave 4.7% and 5.2% (ESM Table S5).

@FIGURE 3

## Secondary cohorts
The LUNA25 cohort included 3633 pairs (269 malignant) in 1268 participants (Table 3). The CNN flipped for 229 of 3633 (6.3%) and the size decision for 119 of 3633 (3.3%) (D, +3.03 pp; 95% CI: 1.99, 4.07; *p* < 0.001). Here the CNN was less reproducible than the binary size decision. All CNN flips were in benign nodules; no malignant nodule flipped (0 of 269). Four-category size flips occurred for 235 of 3633 (6.5%); the difference from the CNN was −0.17 pp; 95% CI: −1.36, 1.01, within ±2 pp. The AUC was 0.887 on soft and 0.876 on sharp members (difference, −0.011; 95% CI: −0.019, −0.004; ESM Table S6).

The thickness cohort included 279 pairs (74 malignant) in 70 participants, mostly 2-mm versus 5-mm sections. The CNN flipped for 35 of 279 (12.5%) and the size decision for 17 of 279 (6.1%) (D, +6.45 pp; 95% CI: 1.07, 12.19). No malignant nodule flipped (0 of 74; ESM Table S7).

@TABLE 3

## Fix arm
Table 4 and ESM Table S8 show the fix arm. Against the frozen CNN (4.0% flips), flips were [[FIX_A1_F]] with test-time augmentation (change, [[FIX_A1_DF]]), [[FIX_A2_F]] with kernel-augmentation fine-tuning (change, [[FIX_A2_DF]]) and [[FIX_A3_F]] with paired-consistency fine-tuning (change, [[FIX_A3_DF]]). [[FIX_RES]]

@TABLE 4

# Discussion
On NLST reconstructions that differed only in kernel, a frozen CNN changed its rule-out decision for 4.0% of nodules and the 6-mm size decision for 3.0%. The primary result was inconclusive: the data neither showed non-inferiority within 2 pp nor a difference. In the larger LUNA25 cohort, the CNN flipped about twice as often as the binary size decision, and as often as the four-category size result. A change in slice thickness caused more flips than a change in kernel. Almost all flips occurred near the threshold, and most were in benign nodules.

These results add a decision-level view to earlier work. Sybil kept its AUC across NLST kernel pairs [@simon], and our CNN also had almost the same AUC on soft and sharp members. Yet the same model changed 53 rule-out decisions. A stable AUC therefore does not mean stable decisions for individual nodules. Mao et al found that the kernel changed the nodule type assigned by commercial software [@mao]. Soliman reported Fleischner category changes in 5.2% of kernel pairs from a nodule detector [@soliman]; our four-category size flips (4.9% and 6.5%) were of the same order. Radiomic features also vary with the kernel [@berenguer], and image conversion can reduce this variation [@choe; @du; @lee]. Most CNN flips lay within one logit of the threshold. Flagging nodules near the threshold, as proposed for uncertainty estimation [@peeters], could therefore capture most of them. The mean score shift toward sharp kernels also suggests that a threshold should be validated for each kernel family. [[FIX_DISC]]

This study has limitations. First, benign nodules came mostly from one annotation collection and malignant nodules from two others. This can bias the AUCs, but not the flip proportions, which are within-nodule comparisons. Second, the thresholds were set on the annotated reconstructions of the same NLST population, which keeps sensitivity near 95% on those members by design. Third, the size comparator was an automatic measurement. Radiologist measurements vary more [@revel; @park], so size flips in practice may be more frequent. Fourth, NLST scanners date from 2002 to 2007 and used filtered back-projection; current iterative and deep learning reconstructions were not studied. Fifth, a flip shows instability, not which decision is correct. Sixth, the primary model was a single in-house CNN; the foundation-model probes gave similar results, but other models may behave differently. Finally, the LUNA25 cohort came from the same trial, and its result was not prespecified as confirmatory.

# Conclusion
In paired CT reconstructions of the same acquisitions, the kernel alone changed the rule-out decision of a frozen nodule malignancy CNN in 4.0% to 6.3% of nodules. The primary comparison with the 6-mm size decision was inconclusive, and the secondary LUNA25 cohort showed more flips for the CNN. Flips occurred near the threshold and mostly in benign nodules. [[FIX_CONC]] Rule-out algorithms should be validated on each kernel that a site sends to them, and their decisions near the threshold should be treated as uncertain. Future work should test current reconstructions and reader decisions.

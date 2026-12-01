@TITLE Stability of AI rule-out decisions for lung nodules across paired CT reconstruction kernels

@ABSTRACT
**Purpose** Nodule malignancy models are proposed to rule out benign nodules at a fixed threshold. We asked how often the CT reconstruction kernel alone changes such decisions, compared with an automatic 6-mm size decision.

**Methods** This retrospective study used paired soft- and sharp-kernel reconstructions of the same National Lung Screening Trial (NLST) acquisitions. A frozen convolutional neural network (CNN) trained on LUNA25 was applied at a prespecified 95%-sensitivity threshold. The comparator was an automatic mean diameter ≥ 6 mm. The primary endpoint was the difference (D) between flip proportions (non-inferiority margin, +2 percentage points [pp]). Supportive cohorts were LUNA25 and slice-thickness pairs. Three fixes, defined after the primary result and before training, were tested.

**Results** The primary cohort had 1318 nodules (404 malignant) in 330 participants. The CNN decision flipped in 4.0% and the size decision in 3.0% (D, +0.99 pp; 95% CI: −0.39, 2.41; *p* = 0.20); non-inferiority was not shown. A public challenge model, added post hoc, flipped in 6.7% (D, +3.64 pp; 95% CI: 2.07, 5.23). Against size cut-offs matched to each model's positive rate, no model flipped significantly more often (public model, +1.14 pp; 95% CI: −0.80, 2.97). In 3633 LUNA25 pairs, flips were 6.3% versus 3.3% (D, +3.03 pp; 95% CI: 1.99, 4.07; all benign). No prespecified fix met the success criteria.

**Conclusion** The kernel alone changed 4.0% of rule-out decisions of a frozen CNN, mostly in benign nodules near the threshold. Whether this exceeds the size decision was inconclusive. Flip rates depended mainly on the operating point.

@HIGHLIGHTS
The CT kernel alone changed 4.0% of a nodule CNN's rule-out decisions.
An automatic 6-mm size decision changed in 3.0%; the comparison was inconclusive.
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

The NLST enrolled 53,454 adults at high risk between 2002 and 2004 [@nlst; @nlsttcia]. CT series were retrieved from the National Cancer Institute Imaging Data Commons (IDC; release v25) in November 2026 [@idc]. Nodules came from three expert annotation collections. NLST-Sybil and NLSTSeg mark screen-detected cancers, and LIDC-annot-NLST501 marks nodules read with the LIDC protocol [@sybilds; @nlstseg; @lidcnlst]. A nodule was malignant if it matched an annotated cancer (one annotation kept per cancer) and benign if it was an LIDC-protocol nodule in a participant never diagnosed with lung cancer during the trial. Participants included in LUNA25 were excluded, because LUNA25 was used for model training. This left 2617 independent nodules (745 malignant), of which 2613 lay inside the scanned volume.

## Paired reconstructions
For each annotated series, we searched the same examination for another axial series from the same scanner. It had to have the same slice thickness, tube voltage and tube current, but a different kernel. Kernels were grouped before the analysis as soft (for example, B30f, STANDARD, C and FC10) or sharp (B50f, BONE, LUNG, D and FC51). Every primary pair had one soft and one sharp member (Table S1).

A block of 64 × 128 × 128 voxels was cut around the shared annotation point from each member. Before any score was computed, an image-only check was applied (Amendment 1). The second series had to contain the nodule. The normalized cross-correlation between the members had to be at least 0.80, with a best integer shift of 0 voxels (Methods S2).

## Index model, comparators and operating points
The primary index model was a three-dimensional residual CNN with 0.21 million parameters, previously developed in-house. It was trained on the public LUNA25 training set (6163 nodule annotations in 2120 NLST participants) [@luna25img; @luna25ann; @luna25ch] in five participant-level folds with three seeds. The mean probability of the 15 models was the score. Secondary models were logistic probes on frozen features of two foundation models, FMCIB and CT-FM [@fmcib; @ctfm; @lighter], and the Brock model [@brock] for nodules linked to the NLST radiologist record (Methods S3). Post hoc, we added the official LUNA25 challenge baseline, a public three-dimensional network whose weights the organizers released under the Apache 2.0 license [@luna25ch]. It was trained on LUNA25 and never saw a primary-cohort participant. We applied it unchanged, with the challenge's own patch extraction (Methods S7).

The size comparator was a three-dimensional U-shaped segmentation network, previously developed in-house and trained only on LIDC-IDRI [@lidc]. The mean diameter (mean of the long and short axes on the axial slice of largest area) was computed as in Lung-RADS v2022 [@lungrads]. The binary size decision was positive at ≥ 6 mm. The four size categories were < 6, 6 to < 8, 8 to < 15 and ≥ 15 mm.

Each rule-out threshold was the 5th percentile of the scores of malignant nodules (95% sensitivity) on the annotated reconstructions of the 2617 independent NLST nodules. It was 0.069 for the CNN, 0.077 for FMCIB, 0.193 for CT-FM, 0.021 for the Brock model and 0.0073 for the public model. Models, thresholds and processing were frozen, with file checksums, before any second reconstruction was scored.

## Endpoints
A flip was a decision that differed between the two members of a pair. The primary endpoint was D = F_{CNN} − F_{size}, the difference between the flip proportions of the CNN and of the binary size decision. The CNN was non-inferior if the upper 95% confidence bound of D was below +2 percentage points (pp), and less reproducible if the lower bound was above 0. A margin of 2 pp allows 20 extra changed decisions per 1000 nodules. It was set below the 5.2% category change reported for kernel pairs [@soliman]. The sample was fixed by the available pairs; no sample size was calculated.

Secondary endpoints compared FMCIB, CT-FM and the Brock model with the size decision, and the CNN with four-category size flips. Agreement of logit scores used Bland–Altman limits of agreement (LoA) and the intraclass correlation coefficient ICC(2,1) [@blandaltman; @koo]. We also report AUC and sensitivity by kernel family, flips by vendor, size, label and distance from the threshold, and kernel-specific conformal thresholds [@vovk; @angelopoulos] (Methods S4).

Two supportive cohorts used the same pair rule and alignment check. In LUNA25 kernel pairs, each nodule was scored only by the three fold models (one per seed) not trained on its participant. In thickness pairs, the members had the same kernel but a different slice thickness; this substudy was descriptive.

## Fix arm
Amendment 2 defined three fixes, all starting from the 15 frozen CNN models and trained on LUNA25 only. Arm A1 averaged predictions over four views: the original, two Gaussian blurs and an unsharp mask [@tta]. Arm A2 fine-tuned each model with random blurring, sharpening and noise. Arm A3 added the second-kernel member of LUNA25 pairs from training participants, with a loss that penalized different outputs for the two members. Each arm received its own threshold by the same rule (Methods S5). Fewer flips (E1) required an upper 95% confidence bound of the change below 0 and a Holm-adjusted *p* < 0.05. Safety (E2) required non-inferior AUC (margin 0.01) on the 2613 independent NLST nodules and on out-of-fold LUNA25 predictions. A fix succeeded only if E1 and both E2 tests were met.

## Statistical analysis
All 95% confidence intervals came from participant-level bootstrap with 2000 resamples [@efron]. Flip proportions were compared with the exact McNemar test. For the primary endpoint, a participant-level bootstrap test was added because nodules cluster within participants. P values of the secondary models were Holm-adjusted; their confidence intervals were not adjusted. Prespecified sensitivity analyses excluded the 109 pilot nodules and used one random nodule per participant. Exploratory analyses were added before submission (Methods S6). They covered nodules ≥ 6 mm, operating points matched to the size rule, and thresholds set on LUNA25 or cross-fitted across participant folds. They also covered single models and discrimination within size categories. A post hoc sweep varied the threshold of each model and of the diameter. Positive rates on the annotated members ran from 5% to 95%, and flip rates received bootstrap bands. Analyses used Python 3.12.3, PyTorch 2.11.0, scikit-learn 1.9.0 and SimpleITK 2.3.1. An AI assistant (Claude; Anthropic) helped write analysis code; the authors checked all analyses.

# Results
## Cohorts
The primary cohort included 1318 nodules (404 malignant, 914 benign) in 330 participants (mean age, 62.9 ± 5.3 years; 201 men). Of 1452 nodules with a pair, 36 were excluded because the second series did not contain the nodule, and 98 failed the alignment check (Fig. 1; Table 1). Scanners were from GE (594 nodules), Siemens (572), Philips (109) and Toshiba (43). The annotated member was the sharp one for 1053 nodules (80%).

@FIGURE 1

@TABLE 1

## Primary endpoint
The CNN decision flipped for 53 of 1318 (4.0%); 95% CI: 2.9, 5.2. The size decision flipped for 40 of 1318 (3.0%); 95% CI: 2.1, 4.2. The difference was +0.99 percentage points (pp); 95% CI: −0.39, 2.41 (McNemar *p* = 0.20; bootstrap *p* = 0.19). Non-inferiority was not shown, because the upper bound exceeded +2 pp. No significant difference was shown either (Fig. 2). The result was similar without the pilot nodules (D, +0.83 pp; 95% CI: −0.65, 2.28; *p* = 0.32) and with one nodule per participant (D, +0.91 pp; *p* = 0.65; Table S2).

@FIGURE 2

## Secondary models and agreement
FMCIB flipped for 62 of 1318 (4.7%) (D, +1.67 pp; 95% CI: 0.08, 3.32; Holm-adjusted *p* = 0.08). Its confidence interval excluded 0, but the adjusted test was not significant. CT-FM flipped for 41 of 1318 (3.1%) (D, +0.08 pp; 95% CI: −1.36, 1.50), but its specificity was low (Table S3). The Brock model flipped for 3 of 303 (1.0%) linked nodules; its flips reflect only its size term. Four-category size flips occurred for 65 of 1318 (4.9%) (CNN minus size, −0.91 pp; 95% CI: −2.56, 0.67; Table 2).

@TABLE 2

The CNN logits agreed closely between kernels (ICC, 0.988). The sharp member scored higher on average (mean difference, +0.13; LoA, −0.53 to 0.79). The AUC was 0.925 on soft and 0.927 on sharp reconstructions (difference, 0.001; 95% CI: −0.004, 0.006).

## Public challenge model (post hoc)
The public LUNA25 baseline had an AUC of 0.875 on the threshold set. On the primary pairs, its decision flipped for 88 of 1318 (6.7%); 95% CI: 5.4, 8.1. This exceeded the size decision (D, +3.64 pp; 95% CI: 2.07, 5.23; *p* < 0.001) and the CNN (difference, +2.66 pp; 95% CI: 0.91, 4.32; *p* = 0.003). Its logit ICC was 0.977 (Table 2). Flips involved 15 of 404 (3.7%) malignant and 73 of 914 (8.0%) benign nodules; 78% lay within 1 logit of the threshold. Its positive rate on the annotated members was 67.5%, against 43.6% for the 6-mm rule. A size cut-off with the same positive rate (4.5 mm) flipped in 5.5% (D, +1.14 pp; 95% CI: −0.80, 2.97; *p* = 0.26). The 2D version flipped for 198 of 1318 (15.0%) (Table S11).

## Where flips occurred
Of the 53 CNN flips, 96% occurred in nodules whose logit lay within 1 of the threshold; 2 of 914 (0.2%) nodules farther away flipped. A nodule was ruled out on the soft member only in 42 flips and on the sharp member only in 11. Flips involved 7 of 404 (1.7%) malignant and 46 of 914 (5.0%) benign nodules (Fig. 3). There were 7 malignant flips (17 per 1000 cancers); 5 were ruled out on the soft member. By size, 3 were < 6 mm (one without a segmented diameter), 3 were 6 to < 8 mm and 1 was 8 to < 15 mm. The size decision flipped in none of them (Table S9c). In the 574 nodules ≥ 6 mm, flips were 18 of 574 (3.1%) for the CNN and 12 of 574 (2.1%) for size (D, +1.05 pp; 95% CI: −0.68, 2.73).

@FIGURE 3

## Operating point and single models
When the CNN threshold was matched to the positive rate of the 6-mm rule, both flipped in about 3% (2.9% vs 3.0%). At stricter matched points, the CNN flipped more (10 mm: 2.9% vs 1.1%; Table S9a). A threshold set on out-of-fold LUNA25 scores (0.170) gave 88.6% sensitivity on NLST and 30 of 1318 (2.3%) flips (D, −0.76 pp; 95% CI: −2.16, 0.48). Thresholds cross-fitted across five participant folds of the independent NLST set gave 93.3% sensitivity and 4.4% flips (D, +1.37 pp; 95% CI: −0.23, 2.79). Across the full sweep (Fig. 4), flip rates of every rule depended on the positive rate. At positive rates of 35% or less, size flipped in 0.6% to 2.0% and the four models in 0.9% to 4.6%. Between 50% and 80%, all rules flipped in 3.1% to 7.4%. Between positive rates of 30% and 85%, the public model flipped in 3.9% to 7.4%. Against a size cut-off matched to each model's own positive rate, D was +0.23 pp; 95% CI: −1.02, 1.63 for the CNN, −1.37 pp; 95% CI: −3.48, 0.70 for FMCIB and −2.43 pp; 95% CI: −4.23, −0.62 for CT-FM. At positive rates of 90% or more, size flipped in 2.6% to 4.9% and the models in 0.5% to 5.5%. Per-seed ensembles flipped in 3.6% to 3.8%. Single models, each at its own 95%-sensitivity threshold, flipped in 3.0% to 8.3% (median, 5.3%); 14 of 15 flipped more often than the size decision (Table S10).

@FIGURE 4

## Supportive cohorts
The LUNA25 cohort included 3633 pairs (269 malignant) in 1268 participants (Table 3). The CNN flipped for 229 of 3633 (6.3%) and the size decision for 119 of 3633 (3.3%) (D, +3.03 pp; 95% CI: 1.99, 4.07; *p* < 0.001). No malignant nodule flipped. Sensitivity at the frozen threshold was 98.5%; at the LUNA25-derived threshold (95.9%), flips were 4.9% versus 3.3% (D, +1.62 pp; 95% CI: 0.59, 2.64; *p* < 0.001). The thickness cohort included 279 pairs (74 malignant), mostly 2-mm versus 5-mm sections; flips were 35 of 279 (12.5%) versus 17 of 279 (6.1%).

@TABLE 3

## Fix arm
Against the frozen CNN (4.0%), flips were 3.3% with test-time augmentation, 3.3% with kernel-augmentation fine-tuning and 2.9% with paired-consistency fine-tuning (change, −1.14 pp; 95% CI: −2.16, −0.15; Holm-adjusted *p* = 0.20; Table 4). No arm met the prespecified success criteria. For paired-consistency fine-tuning, the upper confidence bound was below 0, but the McNemar test was not significant (unadjusted *p* = 0.07). AUC was non-inferior for all arms. This arm changed the score scale: its threshold was 0.298 against 0.069. Of the 53 frozen-CNN flips, 37 disappeared, but 22 new flips appeared. With thresholds set on LUNA25, no arm significantly reduced flips (paired-consistency change, −0.38 pp; 95% CI: −1.42, 0.68; Table S9b).

@TABLE 4

# Discussion
On NLST reconstructions that differed only in kernel, a frozen CNN changed its rule-out decision for 4.0% of nodules and the 6-mm size decision for 3.0%. The primary result was inconclusive: the data showed neither non-inferiority within 2 pp nor a difference. Flips occurred near the threshold and mostly in benign nodules. A public challenge model, added post hoc, flipped more often than the 6-mm rule and the CNN. Against size rules with matched positive rates, however, no model flipped significantly more often. Flip rates thus depended mainly on the operating point.

A stable AUC did not mean stable decisions. Sybil kept its AUC across NLST kernel pairs [@simon], and our CNN also had almost the same AUC on both kernels. Yet it changed 53 decisions. Kernel effects on nodule software have been shown for detection, volume and nodule type [@fu; @blazis; @mao]. Soliman reported Fleischner category changes in 5.2% of kernel pairs [@soliman]; our four-category size flips (4.9% and 6.5%) were similar.

The flip rate depended on the operating point, so D compares rules at different positive rates. The sweep showed this for every model and for size (Fig. 4). At strict operating points, size flipped least. At the high positive rates used for rule-out, the foundation-model probes flipped least. No ranking held across all operating points. At a screening prevalence near 1%, the overall flip rate would approach the benign rate (5.0%). The 15-model ensemble was also more stable than most of its single models (median, 5.3%). A site that deploys one model or another threshold may therefore see a different flip rate. Because most flips lay near the threshold, flagging such nodules as uncertain [@peeters] could capture most of them. The score shift toward sharp kernels also suggests validating the threshold for each kernel family.

None of the prespecified fixes met the success criteria. The lower flip rate with paired-consistency fine-tuning (4.0% to 2.9%) is exploratory. This fine-tuning moved the threshold (0.069 to 0.298), created new flips and gave no benefit with LUNA25 thresholds. Most checkpoints came from the first epoch, so paired training deserves a larger test.

The study asked whether decisions are reproducible, not whether the CNN adds value over size. On the annotated members, the CNN did not discriminate better than the diameter overall (AUC, 0.921 vs 0.929), but it did within size categories (0.68 to 0.80 vs 0.56 to 0.65; Methods S6).

This study has limitations. First, the thresholds were set on the same NLST population; a LUNA25-derived threshold gave lower sensitivity and fewer flips, and cross-fitted thresholds gave similar results. Second, the size comparator was automatic. It agreed moderately with the NLST radiologist diameter (ICC, 0.69; Methods S6). NLST holds one reader measurement per nodule, so reader flips could not be measured. Reader measurements vary more [@revel; @park], so size flips in practice may be more frequent. Third, pairs that failed the alignment check were not scored and may be less stable. Fourth, NLST scanners used filtered back-projection; current reconstructions were not studied. Fifth, a flip shows instability, not which decision is correct. Sixth, benign and malignant nodules came from different annotation collections, which can bias AUCs and thresholds but not within-nodule flips. Seventh, the index model was a small in-house CNN; only one public model was tested, post hoc. Finally, the LUNA25 cohort came from the same trial and was supportive only.

# Conclusion
In paired CT reconstructions of the same acquisitions, the kernel alone changed 4.0% of the rule-out decisions of a frozen nodule malignancy CNN. The comparison with the 6-mm size decision was inconclusive. Flips occurred near the threshold and mostly in benign nodules. A public challenge model flipped more often than the 6-mm rule, but not significantly more often than a size rule with the same positive rate. In exploratory analyses, flip rates depended on the operating point and were higher for most single models. None of three prespecified fixes met the success criteria. These results suggest validating rule-out algorithms on each kernel and operating point that a site uses, and treating decisions near the threshold as uncertain.

# Declaration of generative AI and AI-assisted technologies in the writing process
During the preparation of this work the authors used Claude (Anthropic) in order to help write analysis code and draft and edit the manuscript text. After using this tool, the authors reviewed and edited the content as needed and take full responsibility for the content of the publication.

# Data availability
All images and annotations are public (NCI Imaging Data Commons; LUNA25 on Zenodo). The analysis code, aggregate results, protocol and amendment log are in a public repository (link on the title page). Model weights, pair lists of public series identifiers and fold assignments are available from the corresponding author on request.

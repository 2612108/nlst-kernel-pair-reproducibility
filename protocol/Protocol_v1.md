# Protocol v1 — Paired-kernel reproducibility of nodule malignancy AI in NLST (bài 7)

Version 1.0, frozen 2026-11-29, before any alternate-kernel series was downloaded or scored.
Any later change goes in an amendment log at the end of this file, with date and reason.
Design notes: ~/paper6/notes/idea_scan_bai7_20261129.md (topic C′).

## 1. Question and rationale
NLST stores several reconstructions of the same CT acquisition (same photons, same patient position, same dose) with
different kernels (for example GE STANDARD and BONE, Siemens B30f and B50f). This is a paired natural experiment: the only
difference inside a pair is the reconstruction. We ask whether the malignancy decision of frozen, externally trained nodule
AI models changes when only the kernel changes, and whether it changes more or less often than the size-based Lung-RADS decision
measured by an automatic segmenter on the same pair.

Prior work (do not claim as new): Sybil whole-scan risk on matched NLST kernels was robust (Simon et al., Invest Radiol 2025,
doi 10.1097/RLI.0000000000001131); a nodule detector on B30f/B80f (Soliman, arXiv 2606.12824; Fleischner category flipped
in 5.2%); commercial CAD nodule type by reconstruction (Mao et al., Eur Radiol 2025, doi 10.1007/s00330-025-11949-8).
Gap: nodule-level malignancy classifiers, decision flips at a clinical operating point, against a size/Lung-RADS comparator,
at scale, with a fix arm.

Relation to paper 4 (AJR, submitted): paper 4 fixed a 95%-sensitivity rule-out threshold on independent NLST and transferred
it to DLCS Lung-RADS categories. Paper 7 re-uses that threshold rule only as the operating point. It makes no claim about
added value beyond Lung-RADS, about DLCS discrimination or about transfer of the threshold across cohorts.

## 2. Hypotheses
- H1 (primary, non-inferiority of reproducibility): for the primary model (paper-1 CNN ensemble), the proportion of nodules whose
  rule-out decision flips between the two kernels of a pair is not more than 2 percentage points higher than the flip proportion
  of the binary Lung-RADS size decision (mean diameter >= 6 mm) from the paper-2 segmenter on the same pairs.
- H2 (secondary, two-sided): the flip proportions differ (superiority in either direction).
- H3 (secondary): the same comparisons for FMCIB+LR, CT-FM+LR and the official LUNA25 baseline (if run), Holm-adjusted.
- H4 (secondary): flips are more frequent for sharp-to-soft pairs from one vendor than another, and near the threshold (descriptive).
- H5 (fix arm, later, separate amendment before training): kernel-robust training or test-time adaptation reduces flips without
  an AUC loss > 0.01.

## 3. Cohorts
Unit = nodule; clustering = participant. Patient-level bootstrap throughout.

3.1 Primary cohort (kernel pairs, independent NLST). Nodules of the paper-1 external NLST set (~/paper_fm/feats/nlst_meta.csv):
label >= 0, participant not in LUNA25, block centre inside the volume. Pair rule (src/build_pairs.py): the other series of the same
study that is axial ('OPA'), same vendor, same slice thickness, same kVp and mA (same acquisition) and a different kernel. If several
qualify: same reconstruction FOV first, then opposite kernel family (section 4), then lowest SeriesInstanceUID. Offline count
(idc-index v25, results/cohort_counts.json): 1452 nodules (431 malignant, 1021 benign), 360 participants, 521 alternate series
(44.9 GB, streamed). Vendors GE 653, Siemens 608, Philips 147, Toshiba 44.
Known confound: benign nodules come mostly from lidc_annot_nlst501 and malignant from nlst_sybil/nlstseg. Because every comparison
is within a nodule (kernel A vs kernel B), the confound does not bias the flip rates; AUCs per kernel are reported with this caveat.

3.2 Secondary cohort (LUNA25 pairs). LUNA25 nodule-scans (NLST-derived) with a same-thickness different-kernel pair in IDC,
scored only with out-of-fold models (each nodule scored by the fold model that did not train on it). The official LUNA25 baseline
and the FMCIB/CT-FM probes trained on all LUNA25 are excluded here unless out-of-fold versions exist. Prior count about 3905
nodule-scans (290 malignant). Run only after the primary analysis code is frozen.

3.3 Thickness substudy. Same rule but same kernel and different slice thickness: 314 nodules (77 malignant), 76 participants,
mostly 2 -> 5 mm (Siemens) and 1.2 -> 2.5 mm (GE). Descriptive, same endpoints.

3.4 Fix-arm external check (later). DLCS by kernel group (local only, never uploaded; needs LUNG_HDD) and LIDC-IDRI by kernel.
Endpoint: AUC and calibration by kernel group before and after the fix. Not part of the pilot.

3.5 Pilot (internal). 100–150 nodules from 3.1, sampled before any alternate series is seen (section 9). Pilot nodules stay in the
final primary analysis; a sensitivity analysis excludes them.

## 4. Kernel families (prespecified)
soft = STANDARD, B30f, B31f, B, C, FC10, FC11, FC01, FC02; sharp = BONE, LUNG, B50f, B60f, B70f, B80f, D, FC51, FC30, FC53.
Every primary pair is soft vs sharp. Pair direction (which one was annotated) is recorded but the flip endpoint is symmetric.

## 5. Image processing (identical for both members of a pair)
- Native block: 64 x 128 x 128 voxels (z, y, x) at native spacing, centred on the annotation world point (LPS), padded with
  -1024 HU: function cut() of ~/nlst/blocks.py, unchanged. The original member is re-cut from the NIfTI volume written by
  ~/nlst/fetch_ct.py; the alternate member is read from DICOM with the same SimpleITK GDCM reader. The world point is the same for
  both members (same frame of reference). Checks: re-cut original blocks must equal the existing ~/nlst/blocks exactly; alignment
  check = normalized cross-correlation (NCC) of the two members on the common 0.7 mm grid; visual check of at least 6 pairs.
- Model inputs from the native block: exactly ~/paper_fm/nlst_prep.py one() (CNN 1 mm 64^3 [-1000, 400]; FMCIB 1 mm 50^3;
  CT-FM 1 mm 64^3 raw HU). The three helper functions are copied verbatim into src/luna_prep.py; equality with the paper-1 arrays
  (feats/nlst_cnn.npy etc.) is checked on the re-cut originals.
- Segmenter input: 64^3 at 0.7 mm isotropic, axis-aligned LPS grid centred on the same world point, linear interpolation, default
  -1024 (resample() of ~/paper_seg/prep_lidc.py).

## 6. Frozen models and operating points (results/frozen.json, md5 of every file)
- CNN (primary index model): paper-1 LUNA25 ResNet classifier, 3 seeds (cvck, cv_s1, cv_s2) x 5 folds, mean probability
  (~/paper_fm/nlst_eval.py cnn_scores).
- FMCIB frozen features + logistic probe (5 fold probes, paper-1 C values); CT-FM frozen features (l4) + logistic probe.
- Official LUNA25 baseline (DIAGNijmegen luna25-baseline-public, ~/paper4/ext, 3D and 2D), CPU, if it runs on the native blocks;
  secondary, threshold by the same rule on the original members of the primary cohort.
- Comparators: paper-2 segmenter CompactNet w16_s0 (~/paper_seg/weights/w16_s0.pt) -> mean diameter (Lung-RADS v2022 method,
  ~/paper_seg/measure.py) -> size category 2/3/4A/4B (6, 8, 15 mm); binary Lung-RADS-positive = mean diameter >= 6 mm.
  Brock-type model (McWilliams 2013 model 2b, ~/paper_fm/brock.py) with the radiologist covariates of feats/nlst_brock.csv and the
  automatic long-axis diameter of each kernel replacing the size term; nodules without a Brock match are excluded from this comparator.
- Thresholds (95% sensitivity, paper 4 rule): CNN 0.069053, FMCIB 0.077421 (copied from ~/paper4/data/thresholds.json and re-derived
  exactly), CT-FM 0.193151 (same rule, new). For the Brock-type model and the LUNA25 baseline the threshold is set by the same rule on
  the original members of the primary cohort before any alternate member is scored. Decision: score >= threshold = "not ruled out".

## 7. Endpoints
Primary: flip proportion F_m = share of nodules whose decision (score >= threshold) differs between the two kernels, for the CNN, minus
F_LR = share whose binary Lung-RADS size decision (>= 6 mm) differs. Estimate D = F_CNN - F_LR with a patient-level bootstrap 95% CI
(2000 resamples, seed 0) and the paired McNemar test (exact, on the discordant nodules) as a nodule-level check.
- H1 met (reproducibility non-inferior to Lung-RADS size) if the upper bound of the 95% CI of D is < +2.0 percentage points.
- AI less reproducible if the lower bound is > 0; more reproducible if the upper bound is < 0.
- A CI that includes 0 is not called equivalence unless it lies inside (-2, +2) pp.

Margin justification (2 pp): (a) Soliman (arXiv 2606.12824) found a 5.2% Fleischner category change between paired kernels for
detector-measured size, so 2 pp is well below the instability already accepted for size-based management; (b) a 2-pp excess means one extra changed
rule-out decision per 50 nodules, judged small by the authors before data; (c) power: with ~1450 nodules, expected flip rates 3–6% and ~7% discordance, the SE of D is ~0.7 pp
(~0.9 pp with a design effect of 1.5), giving > 80% power to show non-inferiority if the true D = 0.

Secondary:
1. Flip proportions for FMCIB, CT-FM, LUNA25 baseline, Brock-type, 4-category Lung-RADS size flip, and their D vs F_LR (Holm).
2. Agreement of the continuous outputs: median |Δlogit|, Bland–Altman limits of agreement of logits, ICC(2,1) of logits;
   mean diameter difference and its limits of agreement.
3. Discrimination by kernel: AUC of each member, paired ΔAUC (patient bootstrap); sensitivity of each kernel at the frozen threshold;
   calibration intercept/slope by kernel family.
4. Flips by vendor, kernel combination, direction (annotated soft vs sharp), size category, label, distance of the original score
   from the threshold (flips among nodules with |logit - logit(thr)| > 1).
5. Thickness substudy: same endpoints (descriptive).
6. Kernel-conditional (Mondrian) conformal miss rate at alpha = 5% by kernel family (folds idea A into this paper).
7. Fix arm (amendment before training): flips and AUC after each fix.

## 8. Statistics
Patient-level bootstrap (2000, seed 0) for every CI. Exact McNemar on discordant nodules. Holm across the secondary models.
All numbers come from one script per stage (src/analyze_*.py) writing JSON; manuscript numbers are checked against the JSON.
Models, thresholds and processing are frozen (md5) before alternate series are scored. Labels are joined only in the analysis step.

## 9. Pilot and go/no-go rule (prespecified before any alternate series is seen)
Sample: from the primary pair table, original series are shuffled with seed 20261129 separately in two strata (series with >= 1
malignant nodule; series with benign nodules only) and taken in order until the malignant stratum has >= 50 malignant nodules and the
total is >= 120 nodules (cap 150). Only whole series are taken. The kernel combinations, vendors and sizes of the sample are reported.

Pipeline checks (must pass, otherwise fix and re-run, not a no-go):
- P1: >= 95% of the re-cut original native blocks equal the existing ~/nlst/blocks arrays exactly (and CNN inputs equal paper-1 arrays).
- P2: >= 95% of pairs have NCC >= 0.80 between the two 0.7 mm members and a best integer shift of 0 voxels within ±3; visual check.
- P3: re-scored original CNN and FMCIB outputs match feats/nlst_scores.npz (|Δp| < 1e-3).

Go/no-go (signal):
- GO if the CNN or FMCIB decision flip proportion is >= 3% or the CNN or FMCIB median |Δlogit| is > 0.30.
- If not: CONDITIONAL GO only if the binary Lung-RADS size flip proportion is >= 3% (the "AI is more stable than size" message
  remains informative); report to the user for the decision. Otherwise run the same pilot on the thickness pairs (3.3); if that is
  also null, stop C′ and move to topic B.
- The pilot reports flip proportions and |Δlogit| descriptively. The paired test D and its CI are not computed in the pilot.

## 10. Data handling
Public NLST via IDC (idc-index, s5cmd). Alternate DICOM streamed to /media/smart/LUNG_HDD1/paper7/raw and deleted after cropping
(per-series path). Blocks on /media/smart/LUNG_HDD1/paper7/blocks. No images, per-patient tables, ID lists or weights in git.
DLCS stays local. No funding. Ethics: public de-identified data; standard sentence.

## Amendment log
### Amendment 1 — 2026-11-29, after cropping the pilot and BEFORE any alternate member was scored (no score or label seen)
Findings of the pilot crop (129 nodules, 55 original series; data/pilot_checks.csv):
- P1 as written failed narrowly (112/119 = 94.1% exact). The 7 others equal the paper-1 block after a single 1-voxel shift: the
  NIfTI copy stores the geometry in float32, so a world point lying half-way between voxels can round the other way. Change: the
  original member is the paper-1 block itself (~/nlst/blocks); the NIfTI re-cut is kept only as a check (P1 = equal or 1-voxel shift).
  The alternate member is cut from DICOM (float64 geometry), as the paper-1 block was.
- 10 nodules (5 series): the alternate series does not contain the nodule location. Excluded (pair not available).
- P2 as written failed (109/119 = 91.6%). The 10 failures come from 3 series with non-uniform slice positions (SimpleITK spacing
  0.48, 2.01 and 2.93 mm against a nominal 1.8–2.5 mm); one paper-1 original volume (103359, series ...0898699881) is visibly
  scrambled. Change (image-only, label- and score-blind QC): a pair is analysed only if NCC0 >= 0.80 and the best integer shift is 0.
  For the full cohort the crop step also flags non-uniform slice spacing; the QC rule is unchanged.
- Consequence: the pilot is analysed on 109 pairs. The go/no-go signal rule is unchanged. P1 (with shift tolerance) and P3 gate the pipeline.

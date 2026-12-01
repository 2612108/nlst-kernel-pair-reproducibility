# Mock review round 4 – 01/12/2026 (new blind paper-reviewer agent; EJR), after Amendment 3 (public model + sweep)

Inputs: manuscript text with tables, supplement, highlights, Figures 1–4, EJR guide summary. No history.
**Verdict: Major revision.** The reviewer re-checked flow counts, discordant counts, strata sums and fix-arm counts; no numerical error found.

| # | Point | Verified? | Action |
|---|---|---|---|
| M1 | Primary D compares rules at different positive rates (CNN 51%, size 43.6%); at matched rate CNN ≈ size | Correct (Table S9a, Fig. 4) | Matched comparison for every model added (src/analyze_pubbase.py, size cut-off at each model's own positive rate): CNN +0.23 pp (−1.02, 1.63), FMCIB −1.37 (−3.48, 0.70), CT-FM −2.43 (−4.23, −0.62), public +1.14 (−0.80, 2.97). Abstract, highlight 3, Results, Discussion, Conclusion now say flip rates depend mainly on the operating point and no model flipped significantly more than a matched size rule. |
| M2 | Public-model excess over size is an operating-point artifact; post hoc result drove Conclusion/Highlights | Correct (public positive rate 67.5%; matched D +1.14, NS) | Highlight replaced; Conclusion reports both the 6-mm and matched comparisons; still labelled post hoc. LUNA25-derived threshold result (+1.62 pp) already in Results. |
| M3 | Clinical relevance (< 6 mm majority), prevalence reweighting | Partly | ≥ 6 mm stratum and malignant flips already in Results; prevalence sentence in Discussion. Formal reweighting not done. |
| M4 | Comparator is not Lung-RADS as practiced; second size tool | Correct | Abstract/highlights use "automatic 6-mm size decision". Second tool NOT done (needs new segmentation runs). |
| M5 | Small in-house index model; only one post hoc public model | Correct | Limitation states it; public model now run. Prespecified established model would require a new study. |
| M6 | Thresholds from test population | Correct (known) | LUNA25-derived and cross-fitted thresholds already in Results. |
| M7 | Margin justification | Partly | Unchanged (author decision). |
| M8 | Fix arm weak; A3 bootstrap CI vs McNemar | Correct | Discussion shortened; A3 called exploratory. Bootstrap/McNemar discrepancy not explained in text. |
| M9 | Prespecification credibility | Partly | Amendment 3 time stamp added (ff01052, 15:35 UTC, before scoring). |
| M10 | Pretraining data of CT-FM/FMCIB | Correct | Methods S3: FMCIB pretrained on DeepLesion; CT-FM self-supervised on IDC CT, may include NLST series, no labels of this study. |
| n | 21 malignant LIDC-protocol nodules unexplained | Correct (21 LIDC-annot nodules within 10 mm of a Sybil/NLSTSeg cancer; one annotation kept per cancer, LIDC first) | Methods: "one annotation kept per cancer". |
| n | Table S9c reads as 8 rows | Correct | Row now "of which without a segmented diameter" under < 6 mm. |
| n | Missing CIs (one-per-participant, within-category AUC) | Correct | Not added. |
| m | Long sentences; "coincidence" remark; abstract "fixes defined before training" | Correct | Malignant-flip sentence split; Fig. 3 legend remark removed; abstract "defined after the primary result and before training". |
| m | Thickness "descriptive" with p values in Table 3 | Correct | Not changed. |
| m | Word count | Checked | Abstract 248; abstract + text + legends 3,879 (≤ 4,000); 40 references. |

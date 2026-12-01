# Mock review round 5 – 01/12/2026 (new blind paper-reviewer agent; EJR), after CPU follow-ups
(one-nodule CI, within-category AUC CIs, prevalence reweighting, rule-based second size measure, margin rationale, tables kept on one page)

**Verdict: Major revision.** The reviewer re-checked flow counts, kernel-pair sums, strata and D values; no arithmetic error found.

| # | Point | Verified? | Action |
|---|---|---|---|
| 3.1 | Rule-out matters only for benign nodules ≥ 6 mm; CNN specificity below size; most CNN flips < 6 mm | Correct (Table S3; 201 benign ≥ 6 mm) | Added (src/review_extra3.py): benign ≥ 6 mm flips CNN 14/201 (7.0%) vs size 8/201 (4.0%), D +2.99 pp (−1.11, 7.10), in Results. Lung-RADS 2/3/4A management-transition analysis NOT done. |
| 3.2 | Margin justification; no power; arXiv preprint | Partly | Margin now cites reader size disagreement 5.1% (Park, Eur Radiol 2022, Europe PMC abstract) and ±1.7 mm LoA (Revel, Radiology 2004) and states it is a judgement; CI half-width stated in S6. Clinical per-1000-screened framing not added. |
| 3.3 | Highlight 3 contradicted by Table S9a (8 and 10 mm matched points); post hoc results in conclusion | Correct | Highlight 3 now "Flip rates of models and size depended strongly on the threshold (post hoc)"; abstract matched sentence labelled post hoc; abstract conclusion "In post hoc analyses, flip rates depended on the operating point"; Discussion adds that at stricter matched points the CNN flipped more (Table S9a). |
| 3.4 | Size comparator weak; second validated tool | Correct | Rule-based measure added (Table S12c) but not validated; limitation states no validated second tool was run. |
| 3.5 | Index model; single models; weights | Correct | Unchanged (limitation). |
| 3.6 | Thresholds on test population | Known | Unchanged (LUNA25-derived and cross-fitted results in Results). |
| 3.7 | Excluded misaligned pairs; LIDC 21 malignant in limitation | Partly | Limitation now "benign nodules and most malignant nodules came from different collections". Excluded-pair characteristics NOT added. |
| 3.8 | Release pair lists/folds/weights; GRRAS/CLAIM checklists | Author decision | Not changed. |
| m | Table 2 footnote defines AUC | Correct | Removed. |
| m | Long sentences | Correct | Three split. |
| m | Move fix arm / Brock to supplement | Opinion | Not done (protocol endpoint). |
| m | AUC values 0.921/0.925/0.927/0.929 | Explained in Methods S6 | Unchanged. |

Word count after fixes: abstract 248; abstract + text + figure legends 3,577; including table titles/footnotes 3,981 (≤ 4,000).

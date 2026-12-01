# Mock review round 3 – 01/12/2026 (new blind paper-reviewer agent; EJR) – last round allowed by the brief (max 3)

**Verdict: Major revision (borderline reject).** Final verdict did not reach Minor revision.

| # | Point | Verified? | Action |
|---|---|---|---|
| M1 | Primary D confounded by operating point (CNN 95% sensitivity vs size 43.6% positive rate); make operating-point dependence central | Correct; already shown in Table S9a | Discussion now states that D compares rules at different positive rates; Conclusion and highlights say flip rates depend on the operating point. A flip-vs-positive-rate curve with bootstrap bands NOT added (CPU-feasible; next step). |
| M2 | Small in-house CNN does not beat diameter; add established public model; within-category AUC CIs; wording "AI" | Correct | Highlights/abstract now say "a nodule CNN"; per-category n added; CIs for within-category AUC not added. Public model NOT DONE (needs new model runs). |
| M3 | Comparator is not "Lung-RADS decision" | Correct | Abstract and highlights now "automatic 6-mm size decision"; Methods describe it as automatic mean diameter. Second volumetry tool NOT DONE. |
| M4 | Prevalence/spectrum; harmful flips; ≥ 6 mm stratum | Partly | Malignant flips by direction and size in Results (17 per 1000 cancers; size flipped in none); ≥ 6 mm in Results; prevalence sentence (flip rate approaches benign 5.0% at ~1% prevalence). |
| M5 | Margin and power | Partly (round 2) | 20 per 1000 framing, "no sample size calculated", CI half-width 1.4 pp in Methods S6. Clinical margin justification remains weak (author decision). |
| M6 | Thresholds/fix arm on test population; A3 barely trained | Correct | LUNA25-derived and cross-fitted thresholds reported; fix arm labeled; A3 first-epoch stated. Moving fix arm to supplement: not done (protocol endpoint; kept with exploratory caveats). |
| M7 | Prespecification credibility; "rule fixed before for another analysis" overlaps other work | Partly | Time stamps listed in Methods S1; repository on title page. **Needs user decision**: the threshold rule comes from the authors' unpublished paper 4 (AJR, under review); user rule = no mention of other manuscripts – consider declaring it to the editor in the cover letter. OSF/Zenodo snapshot not created. |
| M8 | LUNA25 3-model vs 15-model ensembles; Philips result | Correct | Structural: only the 3 fold models not trained on a participant can score it out-of-fold, so a 15-model LUNA25 ensemble is impossible; stated in Methods. Per-seed NLST ensembles (5-fold) flipped 3.6–3.8%. |
| M9 | Release IDs/weights; hardware/run time | Partly | Weights, pair lists, folds on request (no per-patient IDs in the public repo by policy). |
| m | Fig. 1 labels ("Secondary", "Soft–sharp 3901") | Correct | Now "Supportive"; LUNA25 box "Different-kernel pairs". |
| m | 2613 vs 2617 | Explained in text | No change. |
| m | Logit-scale-dependent LoA across models (Fig. 3c, Table 2) | Correct | Not changed (ICC reported, scale-free). |
| m | Malignant "< 6 mm" includes one without diameter | Correct | Stated in Results. |
| m | Pooled AUC 0.921 below both kernel AUCs | Correct observation | Explained in Methods S6 (mixing kernels with shifted scores). |
| m | Boilerplate abbreviation footnotes | Correct | Not changed. |
| m | Reference years (online vs issue) | Correct | Years now from the journal issue (e.g., Eur Radiol 36 (2026), Invest Radiol 60 (2025)). |
| m | GRRAS, HU undefined | Correct | Defined. |
| m | Conclusion overstatement | Correct | Conclusion now labels exploratory results and says "suggest". |

# Mock review round 2 – 01/12/2026 (new blind paper-reviewer agent; target European Journal of Radiology, EJR guide summary)

**Verdict: Major revision.** The reviewer checked all cited numbers against text, supplement and figures and found no numerical errors.

| # | Point | Verified? | Action |
|---|---|---|---|
| M1 | Comparator is an automatic DL diameter, not reader size; CNN does not beat size; report diameter AUC overall and within categories; add reader size arm | Correct | src/review_extra2.py: AUC CNN 0.921 vs diameter 0.929 overall; within size categories CNN 0.68–0.80 vs diameter 0.56–0.65 (Methods S6, Discussion). Reader size flips impossible: NLST has one reader measurement per nodule (stated as limitation). Discussion states the question is reproducibility, not added value. |
| M2 | Only a small in-house CNN; add an established public model | Correct | NOT DONE – needs running a public model (e.g., LUNA25 baseline) on all pairs; listed as limitation and remaining work. |
| M3 | Thresholds set on test population | Correct | Cross-fitted thresholds (5 participant folds of the independent NLST set): sensitivity 93.3%, flips 4.4%, D +1.37 pp (−0.23, 2.79); LUNA25-derived threshold already reported. Both in Results + limitation. |
| M4 | Abstract/Conclusion/Highlights emphasize one-sided exploratory results; LUNA25 3-model vs 15-model ensemble | Correct | Abstract and Conclusion now say exploratory flip rates depended on threshold and model (both directions given); 8.3% highlight replaced; LUNA25 ensemble size stated in Methods. |
| M5 | McNemar ignores clustering; margin; no power; unadjusted CIs | Correct | Participant-level bootstrap test for D (p = 0.19); "no sample size was calculated"; CIs of secondary models stated as unadjusted; 20 per 1000 margin framing kept. |
| M6 | ≥ 6 mm and malignant flips in main text; per 1000 cancers | Partly already | Malignant flips: 17 per 1000 cancers, size flipped in none (Results); ≥ 6 mm already in Results. |
| M7 | Score alignment-failed pairs | Correct | NOT DONE (needs registration + re-cropping pipeline); limitation stated. |
| M8 | Release weights, IDs, folds, versions; A3 first epoch | Partly | Software versions added (Python 3.12.3, PyTorch 2.11.0, scikit-learn 1.9.0, SimpleITK 2.3.1); weights, pair lists and folds on request (per-patient IDs are not put in the public repository by policy); A3 first-epoch checkpoints discussed. |
| m | Reference style not Elsevier | Correct | Switched to Elsevier numbered style ([n], initials first, Journal Vol (Year) pages). |
| m | Declarations | On the separate title page (not given to reviewer) | No change. |
| m | Blinding via repository | Link only on the title page | No change. |
| m | Internal seed names | Correct | Table S10 uses Seed 1–3, folds 1–5. |
| m | Cite S9a/b/c | Correct | Done. |
| m | Fig. 3b coincidence | Correct | Caption states it. |
| m | Fig. 2 exploratory rows | Correct | Caption: vendor rows exploratory, thickness row descriptive. |
| m | "prespecified" fixes | Correct | Abstract: "defined before their training". |
| m | Figure legends duplicated | Correct | Separate legend list removed (captions under figures). |
| m | Brock flips = size flips | Correct | Stated in Results. |
| m | AUC rounding 0.001 | Rounding of 0.9255/0.9266 | No change. |

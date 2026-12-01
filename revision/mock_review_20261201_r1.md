# Mock review round 1 – 01/12/2026 (blind paper-reviewer agent; target at the time: European Radiology)

Inputs given to the reviewer: manuscript text with tables, supplement, Figures 1–3, journal author-guide summary. No history.
**Verdict: Major revision.**

## Reviewer points (condensed) and verification / action
| # | Point | Verified? | Action |
|---|---|---|---|
| M1 | Size rule as good as CNN; 744/1318 nodules < 6 mm dilute endpoint; analyse ≥ 6 mm; operating-point-matched comparison | Correct (Table S3/S4 numbers) | New exploratory analyses (src/review_extra.py): ≥ 6 mm stratum (CNN 3.1% vs size 2.1%, D +1.05 pp, CI −0.68 to 2.73); operating points matched to 4–10 mm size rules (Table S9a). Reported in Results/Discussion. |
| M2 | Prespecification unverifiable; pilot sequence; 109/119/129 counts | Counts are consistent (129 cropped, 10 no coverage → 119 checked, 10 misaligned → 109); sequence was unclear in text | Methods S1 now explains counts, that the pilot was scored after Amendment 1, and lists commit hashes/time stamps; repository public at submission (title page). |
| M3 | Logit-distance strata 404/914 equal label counts – possible error | Checked independently: > 1 stratum = 368 malignant + 546 benign = 914; coincidence | Stated in Methods S6 with median distances by label. |
| M4 | Abstract/Conclusion lean on LUNA25; LUNA25 sensitivity 98.5%; thickness descriptive with p | Correct | Abstract/Conclusion now built on the primary cohort; LUNA25 called supportive; LUNA25 re-thresholded to 95.9% sensitivity (D +1.62 pp, CI 0.59–2.64); thickness p removed from text. |
| M5 | Thresholds set on test population; FMCIB vs A3 asymmetric | Correct | Thresholds from out-of-fold LUNA25 for all arms (Table S9b): CNN 0.170, NLST sensitivity 88.6%, flips 2.3%; no fix arm better than A0 (A3 −0.38 pp, CI −1.42 to 0.68). FMCIB now described with the same rule (CI excludes 0, adjusted test not significant). Limitation added. |
| M6 | Size comparator not validated; NCC exclusions | Partly addressable | Agreement with NLST radiologist diameter (n = 303; ICC 0.69, median |diff| 1.6 mm, ≥ 6 mm agreement 85.5%) in Methods S6 + limitation. Scoring misaligned pairs after registration NOT done (needs new registration/cropping pipeline) – listed as limitation. |
| M7 | 7 malignant flips not described | Correct | Table S9c: 5 ruled out on soft only, 2 on sharp; 3 < 6 mm, 3 6–<8, 1 8–<15; 1 without segmented diameter; size decision flipped in none. |
| M8 | Per-seed and single-model flips | Correct | 15 fold models re-run on CPU: single models 3.0–8.3% (median 5.3%), 14/15 above the size rate; per-seed 3.6–3.8% (Table S10). Added to abstract, highlights, Discussion. |
| M9 | Margin justification | Partly | Added "20 extra changed decisions per 1000 nodules". |
| M10 | Novelty incremental; FBP vs current reconstructions | Opinion | Limitation kept; EJR kernel/AI papers cited (Fu 2020, Blazis 2021). |
| M11 | No code/data statement; script path in ESM; A3 first-epoch | Correct | Data availability section; repository link on title page; script path removed. |
| m | Table 1 3620 vs 3633 | Correct (13 'other') | Table 1 shows sharp/soft/other. LUNA25 non soft–sharp pairs (17) explained; soft–sharp only D +3.01 pp. |
| m | AUC 0.925 vs 0.927, difference 0.001 | Rounding of 0.9255/0.9266 (Δ 0.0011) – consistent | No change. |
| m | Fig. 2 vendor rows exploratory | Correct | Caption says exploratory, unadjusted. |
| m | Fig. 3b two stratifications | Minor | Not changed. |
| m | Fig. 1 2613 vs 2617 | Text explains (2617, of which 2613 inside the volume) | No change. |
| m | Declarations missing | They were in a separate ER Disclosure file not given to the reviewer | EJR declarations now on the title page; AI declaration section in manuscript. |
| m | ESM footnote template remnants | Minor | Not changed (shared abbreviation footnote). |
| m | CT-FM low specificity | Correct | Text notes low specificity. |
| m | Long sentences | Partly | Text rewritten with shorter sentences during EJR retargeting. |

Journal changed to European Journal of Radiology after this round (user decision); round 2 uses the EJR guide.

# COMPLIANCE – European Journal of Radiology (Elsevier), Research article (checked 01/12/2026)

Target changed on 01/12/2026 by the user from European Radiology to EJR (paper 1 of the group is under review at European Radiology).
**The EJR Guide for Authors could not be opened from this server** (sciencedirect.com and ejradiology.com return HTTP 403 / Cloudflare,
also for the fetch agent). Limits below come from search-engine extracts of the current guide plus standard Elsevier policy.
Items marked ⚠️ must be re-checked in a browser before submission.
Build: `~/paper_fm/venv/bin/python manuscript/make_figures.py && ~/paper_fm/venv/bin/python manuscript/build_docx.py`
(fill_values.py runs inside the build). Rendered with ~/.local/lo (LibreOffice 24.2) and inspected page by page.

| # | Requirement | Status | Where / value |
|---|---|---|---|
| 1 | Word files; pages and lines numbered | ✅ | out/Manuscript.docx (line numbers), Supplementary.docx, Title_page.docx, Highlights.docx, Cover_letter.docx |
| 2 | Research paper ≤ 4,000 words including abstract and legends | ✅ ⚠️ | abstract 232 + main text 2,856 + figure legends 321 = 3,409; with table titles/footnotes 3,860 (build prints both); manuscript renders to 20 pages, supplement 13 |
| 3 | Abstract ≤ 250 words; Purpose / Methods / Results / Conclusion | ✅ ⚠️ | 232 words (heading wording to re-check against the guide) |
| 4 | Highlights: separate file, 3–5 bullets, ≤ 85 characters incl. spaces | ✅ | out/Highlights.docx; 5 bullets, 60–81 characters, numbers filled from results |
| 5 | Keywords | ✅ | 5 MeSH-style keywords |
| 6 | References ≤ 40, numbered [n] in citation order, DOI | ✅ ⚠️ | 40, all DOIs resolved via doi.org (refs_cache.json); style = consistent author–year–title–journal; switch to the EJR/Elsevier numbered style if the guide requires it at submission |
| 7 | ≥ 5 refs from the target journal (user rule), verified | ✅ | 5 EJR: Blazis 2021, Fu 2020, Soo 2019, Gimbel 2025, Mao 2025 (Crossref + PubMed abstracts read); 4 Eur Radiol refs removed to stay at 40 |
| 8 | Peer review model | ⚠️ | not confirmed; manuscript anonymized (no names, repository link only on the title page) so it fits single or double anonymized review |
| 9 | Title page with authors, affiliations, corresponding author | ✅ | out/Title_page.docx with ORCIDs |
| 10 | Declaration of competing interest (Elsevier wording) | ✅ ⚠️ | on title page; the Elsevier declarations tool (.docx) must be generated in the submission system |
| 11 | Funding statement | ✅ | Elsevier standard "did not receive any specific grant" wording (user rule: no funding) |
| 12 | CRediT author statement | ✅ ⚠️ | proposed roles on the title page – **authors to confirm** |
| 13 | Data availability | ✅ | manuscript section + title page (repository github.com/2612108/nlst-kernel-pair-reproducibility – **make public at submission**, user rule) |
| 14 | Ethics statement | ✅ | first sentence of Methods + title page (one standard sentence, user rule) |
| 15 | Generative-AI declaration (Elsevier wording, before references) | ✅ | section "Declaration of generative AI and AI-assisted technologies in the writing process"; code help also stated in Methods |
| 16 | Statistics expertise statement / cohort-overlap statement | n/a | European Radiology items; not requested by EJR → removed |
| 17 | Tables/figures cited in order, self-contained legends | ✅ | 4 tables, 3 figures (figure number limit ⚠️ not confirmed); supplementary Methods S1–S6, Tables S1–S10 |
| 18 | Figure files | ✅ | out/Figure_1–3 .tif (600 dpi, LZW) and .eps; from aggregate JSON only |
| 19 | Reporting guideline | ⚠️ | GRRAS and CLAIM cited; a filled CLAIM 2024 checklist file is not yet made (recommended) |
| 20 | US English, short sentences (advisor) | ✅ | text rewritten 01/12; long sentences split |
| 21 | Numbers match results JSON | ✅ | every number filled by fill_values.py/build_docx.py from results/*.json (full_primary, secondary_*, fix_arm, fix_arm_extra, review_extra); fix-arm values cross-checked against fix_arm.json (script check, 01/12); hard-coded numbers are design facts only |
| 22 | Fix-arm results | ✅ | no [[FIX_*]] left in any docx (text, tables, supplement); Results/Discussion/Conclusion hand-edited: prespecified result negative, A3 estimate exploratory, threshold shift 0.069 → 0.298, no benefit with LUNA25-derived thresholds |
| 23 | Blind mock review (3 rounds, max per brief) | ❌ | r1 (ER guide) Major; r2 (EJR) Major; r3 (EJR) Major (borderline reject). Verdict never reached Minor. Open items needing new model runs or author decisions: established public malignancy model on the same pairs; second size tool; scoring alignment-failed pairs; flip-vs-positive-rate curve with bands; disclosure that the threshold rule came from the authors' other (unpublished) analysis. See revision/mock_review_20261201_r1–r3.md |
| 24 | No citation of the authors' unpublished papers | ✅ | CNN and segmenter described as "previously developed in-house" |
| 25 | Indexing | ⚠️ | SCIE radiology journal; JIF/quartile from third-party site only (≈ 3.3, likely Q2) – check MJL/JCR |

Remaining before submission: re-read the EJR guide in a browser (⚠️ items), confirm CRediT roles, make the repository public, run the Elsevier declarations tool, optional CLAIM checklist.

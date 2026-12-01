# COMPLIANCE – European Radiology, Original Article (checked 01/12/2026)

Sources read: journals.myesr.org/eur-radiol/for-authors/ (article-types → Original Article; general-information; mandatory-files;
optional-files; springer-open-choice) and the Disclosure Paragraph template (Disclosure-Paragraph-template_NEW.docx, 02/2026).
Build: `~/paper_fm/venv/bin/python manuscript/make_figures.py && ~/paper_fm/venv/bin/python manuscript/build_docx.py`
(fill_values.py runs inside the build). Rendered with ~/.local/lo (LibreOffice 24.2) and inspected page by page.

| # | Requirement | Status | Where / value |
|---|---|---|---|
| 1 | Word files only (no LaTeX/PDF); pages numbered; equations in Word tool or text | ✅ | out/*.docx; page numbers + line numbers; no display equations |
| 2 | Title ≤ 15 words, no company names | ✅ | 13 words |
| 3 | Title page: title, all authors, affiliations, email/contact of corresponding author; no running title | ✅ | out/Title_page.docx (postal address, ORCIDs) |
| 4 | Peer review single-blinded | ✅ | Names only on the title page anyway (main document has no names) |
| 5 | Abstract ≤ 250 words, structured Objectives / Materials and methods / Results / Conclusion | ⚠️ | 234 words now; [[FIX_ABS]] adds ~6–16 words → re-check count after the fix arm (build prints it) |
| 6 | Conclusion of abstract derived from results, no elaboration | ✅ | States the flip range, the inconclusive primary result and where flips occur |
| 7 | Key Points: Question 20–25 w, Findings 20–25 w, Clinical relevance ≤ 40 w; no uncommon abbreviations; no hedging | ✅ | 20 / 22 / 35 words; no abbreviations |
| 8 | Keywords 1–5, used in the text | ✅ | Lung neoplasms; Pulmonary nodules; Tomography, X-ray computed; Deep learning; Reproducibility of results |
| 9 | Abbreviation list after the key points; abbreviations defined in abstract and again in text | ✅ | |
| 10 | Main text ≤ 3000 words | ✅ | 2594 (intro–conclusion incl. headings, fix placeholders counted as 1 word each; expect ~2700 when filled) |
| 11 | Introduction ≤ 400 words, short paragraphs, gap + purpose + approach | ✅ | 294 words; novelty sentence at the end |
| 12 | Methods first sentence: IRB + informed consent; retrospective; dates; retrieval; inclusion/exclusion; index test/reference standard; statistics | ✅ | Study design and data |
| 13 | Results first sentence = final cohort; Fig. 1 flowchart; demographics table | ✅ | Fig. 1; Table 1 (age, sex, smoking) |
| 14 | Report all analyses, not only positive ones | ✅ | Inconclusive primary, FMCIB, CT-FM, Brock, LUNA25, thickness, vendor, conformal, sensitivity analyses |
| 15 | Discussion: summary / literature / limitations / conclusion | ✅ | plus separate Conclusion section (advisor preference) |
| 16 | p values: italic p, spaces, leading zero, 2 decimals (3 near 0.05 / small) | ✅ | formatter `pfmt` in fill_values.py |
| 17 | ≤ 5 tables, ≤ 6 figures; tables titled, footnotes define abbreviations, no colour, no vertical lines | ✅ | 4 tables, 3 figures |
| 18 | Figure captions self-contained, panels a/b/c bold, abbreviations defined | ✅ | Fig. 3 panels a–c |
| 19 | Figure files | ✅ | out/Figure_1–3 .tif (600 dpi, LZW) and .eps; from aggregate JSON only |
| 20 | ESM for supplementary material, cited in order | ✅ | Methods S1–S5, Tables S1–S8 cited in order in the main text |
| 21 | References published or with DOI; [n] in order; Springer style | ✅ | 40 refs, all DOIs resolved via doi.org (refs_cache.json); 2 arXiv preprints with DataCite DOIs (CT-FM, Soliman 2026) |
| 22 | ≥ 5 refs from the target journal (user rule) | ✅ | 8 Eur Radiol refs (Peeters 2024, Piskorski 2025, Chetan 2022, Lee 2023, Mao 2025, Du 2022, Park 2021, Jöbstl 2026), abstracts checked |
| 23 | No citation of the authors' unpublished papers | ✅ | CNN and segmenter described as "previously developed in-house"; thresholds rule described without citation |
| 24 | Disclosure Paragraph on the journal template | ✅ | out/Disclosure_paragraph.docx (funding: none; guarantor: Thanh-Nghia Nguyen) |
| 25 | AI use disclosed (Springer policy: Methods) | ✅ | Statistical analysis (last sentence) + Acknowledgements |
| 26 | Funding | ✅ | "The authors state that this work has not received any funding." |
| 27 | Ethics | ✅ | One standard sentence (public de-identified data) |
| 28 | US English, short sentences (advisor) | ✅ | British spellings removed; main-text sentences > 30 words split (one numeric sentence of 33 words left) |
| 29 | Reporting guideline | ⚠️ | GRRAS and CLAIM cited; a filled CLAIM 2024 checklist file is not yet made (recommended, not mandatory) |
| 30 | Graphical abstract | ⏳ | Mandatory only at revision |
| 31 | Cover letter with the current title | ✅ | out/Cover_letter.docx (title read from source) |
| 32 | Numbers match results JSON | ✅ | every number in text/tables comes from fill_values.py/build_docx.py reading results/*.json; hard-coded numbers are design facts only (margin, 53,454 NLST, 6163/2120 LUNA25, 0.21 M parameters) |
| 33 | Fix-arm results | ⏳ | 10 text placeholders + Table 4/S8 cells marked [[FIX_...]] (yellow). Fill automatically when results/fix_arm.json exists: re-run the build. Discussion sentence [[FIX_DISC]] is templated – re-read and edit by hand once results are in |
| 34 | Blind mock review (paper-mock-review skill) | ⏳ | To run after the fix arm is filled, before submission |

Open points for the user: confirm the "Statistics and Biometry" choice in the Disclosure Paragraph (template option "No complex statistical
methods were necessary" copied from paper 3; bootstrap/McNemar/conformal may justify "One of the authors has significant statistical expertise"
only if true); "Study subjects overlap" lists published reports only – the same public cohorts are used in the authors' manuscripts under review
(papers 1–4); decide whether to mention them to the editor.

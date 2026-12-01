# Journal choice – bài 7 (paired-kernel reproducibility of nodule malignancy AI)

**Current decision (01/12/2026, user): European Journal of Radiology (Elsevier, ISSN 0720-048X / 1872-7727), Research article.**
European Radiology was dropped by the user: paper 1 of the same group is under review there, and the user does not want two papers in one journal.
EJR was the documented fallback #1 below.

## EJR verification (01/12/2026)
| Item | Finding | Source / status |
|---|---|---|
| Guide for Authors | sciencedirect.com and ejradiology.com return HTTP 403 (Cloudflare) from this server and from the fetch agent; the guide could not be read directly | **Re-read the guide in a browser before submission** |
| Research paper limits | max 4,000 words including abstract and legends, up to 40 references; abstract ≤ 250 words; highlights 3–5 bullets ≤ 85 characters | Search-engine extracts of the current ScienceDirect guide (two independent searches); not read verbatim |
| Peer review model | Not confirmed (single vs double anonymized) | Manuscript is anonymized and author details/declarations are on a separate title page, which satisfies either model |
| Generative-AI statement | Elsevier standard wording, section before the references | Elsevier publishing policy (standard text) |
| Indexing | SCIE-listed radiology journal (long-standing); third-party JIF 2024 ≈ 3.3 (scijournal.org); quartile not confirmed (likely Q2 in JCR Radiology) | **Check Clarivate MJL / JCR before submission** |
| Publishing model | Hybrid (subscription route without APC available) | Elsevier journal page (not re-read; 403) |
| Sister-paper conflict | No other paper of the group at EJR (paper 3 had considered EJR in 10/2026 but went to Radiology/RYAI) | memory notes |

## EJR references (≥ 5, verified via Crossref + PubMed, abstracts read)
Blazis 2021 (10.1016/j.ejrad.2021.109526), Fu 2020 (10.1016/j.ejrad.2020.108928), Soo 2019 (10.1016/j.ejrad.2019.108646),
Gimbel 2025 (10.1016/j.ejrad.2025.112253), Mao 2025 (10.1016/j.ejrad.2025.112290). Removed to stay at 40 references: Chetan 2022, Lee 2023,
Piskorski 2025, Jöbstl 2026 (all Eur Radiol).

---
## Earlier decision (superseded): European Radiology

Decision (01/12/2026): **European Radiology** (Springer / European Society of Radiology), Original Article,
section *Imaging Informatics and Artificial Intelligence*.

## Verification (checked 01/12/2026)
| Item | Finding | Source |
|---|---|---|
| Indexing / quartile | JCR 2025 JIF 6.0 (up from 4.7), rank 22 in "Radiology, Nuclear Medicine & Medical Imaging", Q1 (JIF implies SCIE) | ESR announcement, 17/06/2026: journals.myesr.org/eur-radiol/news/impact-factor-2025/ |
| Scopus/Scimago | Q1 Radiology, Nuclear Medicine and Imaging (third-party listing; scimagojr.com blocked automated access, not re-read directly) | journalmetrics.org, scijournal.org (search results) |
| Publishing model | Hybrid: subscription by default, Open Choice optional (no fee required) | link.springer.com/journal/330 ("Publishing model: Hybrid"); journals.myesr.org/eur-radiol/for-authors/springer-open-choice |
| Peer review | Single-blinded (reviewers see author names) | journals.myesr.org/eur-radiol/for-authors/general-information |
| Not used by sister papers | Medical Physics (paper CF), Radiology: AI (paper 3), AJR (paper 4), Res Biomed Eng (paper 2), TLCR (paper 6) excluded as instructed | – |

Clarivate Master Journal List itself was not reachable without login; the JCR rank/quartile above comes from the publisher's
announcement of the 2025 JCR release. **Check MJL once before submission.**

## Why European Radiology
- Fit: closest prior work on reconstruction parameters and AI nodule software is in this journal (Mao et al 2025, kernel effect on AI
  nodule type), plus kernel harmonization (Du 2022), radiomics reproducibility (Lee 2023), nodule-risk DL (Peeters 2024, Piskorski 2025),
  Lung-RADS CAD variability (Park 2021) and AI-driven guideline management changes (Jöbstl 2026). A radiology readership that runs screening
  programs is the audience for "validate the kernel you send".
- Accepts negative/inconclusive reproducibility results; requires STARD/CLAIM-type reporting, which matches the prespecified protocol design.
- Subscription route (no APC) per user preference; Q1 SCIE.
- The ESR build tooling already exists: paper 3 had a European Radiology package in ~/paper_fm (October 2026) but went to Radiology and then RYAI. Confirm with the user that paper 3 was never submitted to European Radiology (no conflict either way).

## Candidates considered
| Journal | Why not first choice |
|---|---|
| European Journal of Radiology (Elsevier) | Q1/Q2, hybrid; good fallback (Blazis 2021 kernel/CAD paper there). Lower impact than Eur Radiol. **Fallback #1.** |
| Insights into Imaging | Fully open access (APC) – subscription option not available. |
| Journal of Medical Imaging (SPIE) | Hybrid, but more physics/engineering readership; Q2/Q3 in radiology. Fallback #2. |
| Journal of Imaging Informatics in Medicine (ex-JDI) | Hybrid, Q2; informatics fit but weaker clinical readership. |
| Physics in Medicine & Biology | Hybrid, Q1/Q2, physics focus; reconstruction-physics paper would fit, decision-stability clinical framing less so. |
| Radiology | Top tier; 3000-word limit and the inconclusive primary result make acceptance unlikely; also RSNA family (paper 3 at RYAI). |

## Constraints that shaped the manuscript
Original Article: abstract ≤ 250 words (structured: Objectives / Materials and methods / Results / Conclusion), 3 Key Points
(Question 20–25 words, Findings 20–25, Clinical relevance ≤ 40), 1–5 keywords, main text ≤ 3000 words, introduction ≤ 400 words,
≤ 5 tables, ≤ 6 figures, references must be published or have a DOI, citations as [n], Disclosure Paragraph on the journal template,
graphical abstract mandatory at revision.

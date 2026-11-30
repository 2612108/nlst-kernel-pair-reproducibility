# Pilot go/no-go report (bài 7)
Source of every number: results/pilot_gonogo.json (src/analyze_pilot.py). Protocol: protocol/Protocol_v1.md section 9 + Amendment 1.

- Sample: 129 nodules from 55 whole series (seed 20261129). 10 excluded because the alternate series does not contain the nodule,
  10 excluded by the image-only alignment QC (3 series with non-uniform slice positions). Analysed: 109 pairs, 41 malignant, 44 patients.
- Pipeline: P1 re-cut originals equal or 1-voxel shift 119/119; model inputs equal to paper-1 arrays (P1b = 1.0);
  P3 original scores match paper 1 on GPU (CNN max |Δp| 6e-5, FMCIB 7e-4, CT-FM 2e-4).
- Decision flips at the frozen 95%-sensitivity thresholds: CNN 6/109 (5.5%), FMCIB 8/109 (7.3%), CT-FM 3/109 (2.8%).
  Lung-RADS size (segmenter mean diameter >= 6 mm) 3/109 (2.8%); 4-category size flips 8/109 (7.3%).
- Median |Δlogit|: CNN 0.19, FMCIB 0.14, CT-FM 0.12, Brock-type 0.01 (n = 28 with radiologist covariates).
- CNN flips by vendor: Siemens 5/67, GE 1/27, Toshiba 0/11, Philips 0/4; all 6 when the annotated member was the sharp kernel (6/84 vs 0/25).
- Decision (prespecified rule): GO (CNN and FMCIB flip rate >= 3%). The paired test D was not computed in the pilot.
- User approved the full primary run on 30/11/2026.

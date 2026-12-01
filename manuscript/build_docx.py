"""Build the European Journal of Radiology (Elsevier) submission files from manuscript_src.md / supplement_src.md + results JSON (via fill_values.py) + refs.py:
  out/Manuscript.docx       title, abstract, key points, keywords, abbreviations, main text with figures and tables placed after their
                            first citation, references, figure and table legends (no author names)
  out/Supplementary.docx    Electronic Supplementary Material (Methods S1-S5, Tables S1-S8, own reference list)
  out/Title_page.docx (authors + declarations), out/Highlights.docx, out/Cover_letter.docx
  out/Figure_1..3.{tif,eps} copied from figures/ (run make_figures.py first)
Fix-arm placeholders [[FIX_...]] stay visible (yellow highlight) until results/fix_arm.json exists; then re-run this script.
usage: ~/paper_fm/venv/bin/python manuscript/build_docx.py"""
import os, re, json, shutil, sys
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_LINE_SPACING, WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import fill_values as F
import refs

OUT = f"{H}/out"; FIG = f"{H}/figures"; os.makedirs(OUT, exist_ok=True)
V, FX, FIXV = F.V, F.FX, F.FIXV
pc, f3, f2, pfmt, rate, dshort, m = F.pc, F.f3, F.f2, F.pfmt, F.rate, F.dshort, F.m
FIXPH = lambda k: FIXV.get(k, "[[FIX_pending]]")  # tables: short marker until results/fix_arm.json exists


# ---------------- citations ----------------
def cite_all(src):
    order = []
    def cite(mt):
        keys = [k.strip().lstrip("@") for k in mt.group(1).split(";")]
        for k in keys:
            if k not in refs.DOI: raise KeyError(k)
            if k not in order: order.append(k)
        nums = sorted(order.index(k) + 1 for k in keys); out, i = [], 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1: j += 1
            out.append(f"{nums[i]}–{nums[j]}" if j - i >= 2 else ", ".join(str(n) for n in nums[i:j + 1])); i = j + 1
        return "[" + ", ".join(out) + "]"
    src = re.sub(r"\[(@[^\]]+)\]", cite, src)
    meta = refs.fetch(order)
    return src, [refs.fmt(meta[k], k) for k in order], order


def parse(src):
    blocks, cur = {}, None
    for line in src.splitlines():
        mt = re.match(r"@(TITLE|ABSTRACT|KEYPOINTS|HIGHLIGHTS|KEYWORDS|ABBREV)\s*(.*)", line)
        if mt: cur = mt.group(1); blocks[cur] = [mt.group(2)] if mt.group(2) else []; continue
        if line.startswith("# ") and cur != "BODY": cur = "BODY"; blocks[cur] = []
        blocks.setdefault(cur, []).append(line)
    return blocks


# ---------------- docx helpers ----------------
def new_doc(numbered=True, line_numbers=False):
    d = Document(); st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    pf = st.paragraph_format; pf.line_spacing_rule = WD_LINE_SPACING.DOUBLE; pf.space_after = Pt(0)
    for s in d.sections:
        s.page_height, s.page_width = Cm(29.7), Cm(21.0)
        s.top_margin = s.bottom_margin = s.left_margin = s.right_margin = Cm(2.5)
        if line_numbers:
            ln = OxmlElement("w:lnNumType"); ln.set(qn("w:countBy"), "1"); ln.set(qn("w:restart"), "continuous"); ln.set(qn("w:distance"), "283")
            s._sectPr.find(qn("w:pgMar")).addnext(ln)
        if numbered:
            p = s.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = p.add_run()
            f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = "PAGE"
            f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end"); r._r.extend([f1, it, f2])
    cp = d.core_properties; cp.author = ""; cp.last_modified_by = ""; cp.title = ""; cp.comments = ""
    return d


def runs(p, text, size=None):
    """**bold**, *italic*, _{sub}, ^{sup}; [[FIX_...]] placeholders highlighted."""
    for tok in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|_\{[^}]+\}|\^\{[^}]+\}|\[\[FIX_[A-Za-z0-9_]+\]\])", text):
        if not tok: continue
        if tok.startswith("**"): r = p.add_run(tok[2:-2]); r.bold = True
        elif tok.startswith("*"): r = p.add_run(tok[1:-1]); r.italic = True
        elif tok.startswith("_{"): r = p.add_run(tok[2:-1]); r.font.subscript = True
        elif tok.startswith("^{"): r = p.add_run(tok[2:-1]); r.font.superscript = True
        elif tok.startswith("[[FIX_"): r = p.add_run(tok); r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        else: r = p.add_run(tok)
        if size: r.font.size = Pt(size)
    return p


def para(d, text, bold=False, size=None, align=None, single=False, indent=False, after=None):
    p = d.add_paragraph(); runs(p, f"**{text}**" if bold and text else text, size)
    if align is not None: p.alignment = align
    if single: p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    if indent: p.paragraph_format.first_line_indent = Cm(0.75)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p


def heading(d, text, level):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = True; r.italic = level == 2
    p.paragraph_format.space_before = Pt(12 if level == 1 else 6); p.paragraph_format.keep_with_next = True
    return p


def page_break(d):
    """Page break whose (empty) paragraph carries no line number."""
    d.add_page_break(); pPr = d.paragraphs[-1]._p.get_or_add_pPr()
    from docx.oxml import OxmlElement
    pPr.append(OxmlElement("w:suppressLineNumbers"))


TABLE_LEGEND_WORDS = []
def table(d, header, rows, widths, caption, foot, size=8.5):
    TABLE_LEGEND_WORDS.append(words(re.sub(r"\*\*[^*]+\*\*", "", caption)) + words(foot))
    para(d, caption, single=True, after=4).paragraph_format.keep_with_next = True
    t = d.add_table(rows=1 + len(rows), cols=len(header)); t.autofit = False
    sc = min(1.0, 16.0 / sum(widths)); widths = [w * sc for w in widths]
    for i, row in enumerate([header] + rows):
        hdr_row = i == 0
        for j, v in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j]); c.text = ""
            p = c.paragraphs[0]; p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            v = str(v); sect = v.startswith("§")
            runs(p, f"**{v[1:]}**" if sect else (f"**{v}**" if hdr_row else v), size)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
    pr = t._tbl.tblPr; b = OxmlElement("w:tblBorders")
    for e, v in (("top", "single"), ("left", "nil"), ("bottom", "single"), ("right", "nil"), ("insideH", "nil"), ("insideV", "nil")):
        el = OxmlElement(f"w:{e}"); el.set(qn("w:val"), v); el.set(qn("w:sz"), "6"); el.set(qn("w:color"), "000000"); b.append(el)
    for old in pr.findall(qn("w:tblBorders")): pr.remove(old)
    after = [x for x in (pr.find(qn(f"w:{n}")) for n in ("shd", "tblLayout", "tblCellMar", "tblLook")) if x is not None]
    (after[0].addprevious(b) if after else pr.append(b))
    for c in t.rows[0].cells:
        tcPr = c._tc.get_or_add_tcPr(); bb = OxmlElement("w:tcBorders"); bt = OxmlElement("w:bottom")
        bt.set(qn("w:val"), "single"); bt.set(qn("w:sz"), "6"); bt.set(qn("w:color"), "000000"); bb.append(bt); tcPr.append(bb)
    for w, gc in zip(widths, t._tbl.tblGrid.findall(qn("w:gridCol"))): gc.set(qn("w:w"), str(int(w * 567)))
    for ri, row in enumerate(t.rows):  # keep each table on one page: rows cannot split, every row but the last keeps with the next
        trPr = row._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trPr.append(cs)
        if True:  # last row too, so the footnote stays with the table
            for c in row.cells:
                for pp_ in c.paragraphs: pp_.paragraph_format.keep_with_next = True
    p = para(d, foot, size=8.5, single=True); p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(12)


def words(text): return len(re.findall(r"[A-Za-z0-9\[][A-Za-z0-9.,%–\-−/\]]*", re.sub(r"\*", "", text)))


# ---------------- formatting shortcuts ----------------
FP, SX, TH, LU, DM = F.FP, F.SX, F.TH, F.LU, F.DM
def ci_pc(c): return f"{100 * c[0]:.1f}–{100 * c[1]:.1f}"
def rci(r): return f"{rate(r)} [{ci_pc(r['ci95'])}]"
def dci(r): return f"{F.ppn(r['D'])} ({F.ppn(r['ci95'][0], sign=False)}, {F.ppn(r['ci95'][1], sign=False)})"
def pp(r, key="mcnemar_exact_p"): return pfmt(r[key]).replace("*", "")
def pv(r, key="mcnemar_exact_p"): return pfmt(r[key]).replace("*p* = ", "").replace("*p* ", "")
def iqr(d, f=".1f"): return f"{d['median']:{f}} ({d['q1']:{f}}–{d['q3']:{f}})"
def loa(a, k1="mean_dlogit_sharp_minus_soft", k2="loa"): return f"{m(f'{a[k1]:+.2f}')} ({f3(a[k2][0])[:-1]}, {f3(a[k2][1])[:-1]})"
def nk(n, N): return f"{n} of {N} ({pc(n / N)})" if N else "–"
ABBR_MAIN = ("CI, confidence interval; CNN, convolutional neural network; CT-FM, CT foundation model; D, difference in flip proportion "
             "(model minus size decision); FMCIB, foundation model for cancer imaging biomarkers; ICC, intraclass correlation coefficient; LoA, "
             "95% limits of agreement; NLST, National Lung Screening Trial; pp, percentage points")


# ---------------- main tables ----------------
def table1(d):
    cols = [DM["primary"], DM["luna25"], DM["thickness"]]
    vend = lambda c: " / ".join(str(c["vendor"].get(v, 0)) for v in ("GE", "SE", "PH", "TO"))
    rows = [["Participants"] + [c["participants"] for c in cols],
            ["Age (years), mean ± SD"] + [f"{c['age_mean']:.1f} ± {c['age_sd']:.1f}" for c in cols],
            ["Men / women"] + [f"{c['men']} / {c['women']}" for c in cols],
            ["Current / former smokers"] + [f"{c['current_smokers']} / {c['former_smokers']}" for c in cols],
            ["Participants with a malignant nodule"] + [c["participants_with_malignant_nodule"] for c in cols],
            ["Nodule pairs"] + [c["nodules"] for c in cols],
            ["Malignant, n (%)"] + [f"{c['malignant']} ({pc(c['malignant'] / c['nodules'])})" for c in cols],
            ["Pairs per participant, median (IQR)"] + [iqr(c["nodules_per_participant"], ".0f") for c in cols],
            ["Mean diameter, benign (mm), median (IQR)"] + [iqr(c["diameter_orig_mm_benign"]) for c in cols],
            ["Mean diameter, malignant (mm), median (IQR)"] + [iqr(c["diameter_orig_mm_malignant"]) for c in cols],
            ["Slice thickness (mm), median (IQR)"] + [iqr(c["slice_thickness_mm"]) for c in cols],
            ["Scanner: GE / Siemens / Philips / Toshiba"] + [vend(c) for c in cols],
            ["Annotated member sharp / soft (/ other) kernel"] + [f"{c['annotated_member_family'].get('sharp', 0)} / {c['annotated_member_family'].get('soft', 0)}" + (f" / {c['annotated_member_family']['other']}" if c['annotated_member_family'].get('other') else "") for c in cols[:2]] + ["Same kernel"]]
    table(d, ["Characteristic", "NLST kernel pairs (primary)", "LUNA25 kernel pairs", "NLST thickness pairs"], rows, [6.4, 3.3, 3.3, 3.3],
          "**Table 1** Characteristics of the analyzed paired cohorts",
          "Counts after the alignment check. Age, sex and smoking status are from the NLST participant table. Mean diameter is the automatic "
          "Lung-RADS mean diameter on the annotated member. In LUNA25, a nodule seen at several screening rounds contributes one pair per round. "
          "Other, a kernel outside the prespecified lists (Table S1). The thickness cohort is drawn from the same independent NLST participants as the primary cohort. IQR, interquartile range; NLST, National "
          "Lung Screening Trial; SD, standard deviation")


def table2(d):
    pr, sm, ag, thr = FP["primary"], FP["secondary_models_vs_LR6"], FP["agreement"], FP["thresholds"]
    fl = lambda r: f"{r['n']} ({pc(r['rate'])}) [{ci_pc(r['ci95'])}]"
    rows = [["CNN (primary)", f"{thr['cnn']:.3f}", fl(pr["F_CNN"]), dci(pr), pv(pr), f"{ag['cnn']['icc21_logit']:.3f}", loa(ag["cnn"])]]
    names = dict(fmcib="FMCIB probe", ctfm="CT-FM probe", brock="Brock model")
    for k in ("fmcib", "ctfm", "brock"):
        r = sm[k]; rows.append([names[k] + (f" (N = {r['F']['N']})" if k == "brock" else ""), f"{thr[k]:.3f}", fl(r["F"]), dci(r),
                                pv(r, 'holm_p'), f"{ag[k]['icc21_logit']:.3f}", loa(ag[k])])
    if F.PB:
        p3 = F.PB["primary"]["pub3d"]; a3 = p3["agreement_sharp_minus_soft"]
        rows.append(["LUNA25 baseline, public (post hoc)†", f"{F.PB['thresholds']['pub3d']:.4f}", fl(p3["F"]), dci(p3["vs_size"]), pv(p3["vs_size"]),
                     f"{a3['icc21']:.3f}", loa(a3, "mean_diff_2_minus_1", "loa")])
    sd = ag["seg_mean_diameter_mm"]; md = m(f"{sd['mean_diff_sharp_minus_soft']:+.2f}")
    rows.append(["Size ≥ 6 mm (comparator)", "6 mm", fl(pr["F_LR6"]), "Reference", "–", f"{sd['icc21']:.3f}",
                 f"{md} mm ({f3(sd['loa'][0])[:-1]}, {f3(sd['loa'][1])[:-1]})"])
    r4 = FP["cnn_vs_lr4cat"]
    rows.append(["Four size categories", "6, 8, 15 mm", fl(FP["lungrads_4cat_flip"]), f"{dci(r4)}*", pv(r4), "–", "–"])
    table(d, ["Model", "Cut-off", "Flips, n (%) [95% CI]", "D, pp (95% CI)", "p", "ICC", "Mean difference (LoA)"],
          rows, [3.3, 1.5, 3.2, 3.1, 1.7, 1.2, 3.0],
          f"**Table 2** Decision flips between soft and sharp reconstructions in the primary cohort (N = {V['n']} nodules, {V['n_pt']} participants)",
          "A flip is a rule-out decision that differs between the two members of a pair. D is the flip proportion of the model minus that of the size decision "
          "(≥ 6 mm) on the same nodules; *the four-category row gives the CNN minus four-category size flips. Cut-offs give 95% sensitivity on the annotated "
          "reconstructions of the independent NLST nodules (score ≥ cut-off, not ruled out). The Brock model was computed for nodules linked to the NLST "
          "radiologist record. Confidence intervals from participant-level bootstrap (2000 resamples); p from the exact McNemar test on discordant nodules, "
          "Holm-adjusted for the three secondary models. †Official LUNA25 challenge baseline (three-dimensional, released weights), added post hoc; "
          "unadjusted p. ICC(2,1) and mean difference (sharp minus soft) refer to logit scores; for the size comparator, to the "
          "mean diameter. " + ABBR_MAIN)


def table3(d):
    L, T = LU, TH; la, ta = L["agreement_sharp_minus_soft"]["cnn"], T["agreement_thick_minus_thin"]["cnn"]
    lau, tau = L["auc_soft_vs_sharp"], T["auc_thin_vs_thick"]["cnn"]
    rows = [["Pairs (malignant); participants", f"{L['flow']['analysed']} ({L['flow']['malignant']}); {L['flow']['patients']}",
             f"{T['flow']['analysed']} ({T['flow']['malignant']}); {T['flow']['patients']}"],
            ["CNN flips", rci(L["primary_contrast"]["F_CNN"]), rci(T["primary_contrast"]["F_CNN"])],
            ["Size ≥ 6 mm flips", rci(L["primary_contrast"]["F_LR6"]), rci(T["primary_contrast"]["F_LR6"])],
            ["Four-category size flips", rci(L["lungrads_4cat_flip"]), rci(T["lungrads_4cat_flip"])],
            ["D, CNN minus size ≥ 6 mm, pp (95% CI); p", f"{dci(L['primary_contrast'])}; {pp(L['primary_contrast'])}", f"{dci(T['primary_contrast'])}; {pp(T['primary_contrast'])}"],
            ["D, CNN minus four-category size, pp (95% CI); p", f"{dci(L['cnn_vs_lr4cat'])}; {pp(L['cnn_vs_lr4cat'])}", "–"],
            ["CNN flips, malignant nodules", rate(L["cnn_flip_label"]["malignant"]), rate(T["cnn_flip_label"]["malignant"])],
            ["CNN flips, benign nodules", rate(L["cnn_flip_label"]["benign"]), rate(T["cnn_flip_label"]["benign"])],
            ["CNN logit ICC(2,1)", f"{la['icc21']:.3f}", f"{ta['icc21']:.3f}"],
            ["CNN logit mean difference (LoA)", loa(la, "mean_diff_2_minus_1"), loa(ta, "mean_diff_2_minus_1")],
            ["CNN AUC, soft vs sharp (thin vs thick)", f"{f3(lau['auc_1'])} vs {f3(lau['auc_2'])}", f"{f3(tau['auc_1'])} vs {f3(tau['auc_2'])}"],
            ["Difference in AUC (95% CI)", f"{f3(lau['dauc_2_minus_1'])} ({f3(lau['ci95'][0])}, {f3(lau['ci95'][1])})",
             f"{f3(tau['dauc_2_minus_1'])} ({f3(tau['ci95'][0])}, {f3(tau['ci95'][1])})"]]
    table(d, ["", "LUNA25 kernel pairs (out-of-fold CNN)", "NLST thickness pairs"], rows, [6.2, 5.0, 5.0],
          "**Table 3** Supportive cohorts",
          "LUNA25 pairs were scored only by fold models that had not been trained on the participant. Thickness pairs share the kernel and differ in slice "
          "thickness (mostly 2 mm versus 5 mm); this substudy was descriptive. Differences are sharp minus soft (LUNA25) and thick minus thin (thickness pairs). "
          "Flip counts are n of N (%) [95% CI]. Other abbreviations as in Table 2")


def table4(d):
    names = [("A0", "Frozen CNN (reference)"), ("A1", "Test-time augmentation"), ("A2", "Kernel-augmentation fine-tuning"), ("A3", "Paired-consistency fine-tuning")]
    rows = []
    for a, n in names:
        if a == "A0":
            rows.append([n, f"{FP['thresholds']['cnn']:.3f}", FIXPH("FIX_A0_F"), "Reference", "–", FIXPH("FIX_A0_AUCN"), FIXPH("FIX_A0_AUCL"), "–"])
        else:
            rows.append([n, FIXPH(f"FIX_{a}_THR"), FIXPH(f"FIX_{a}_F"), FIXPH(f"FIX_{a}_DF_TAB"), FIXPH(f"FIX_{a}_HOLM_TAB"),
                         f"{FIXPH(f'FIX_{a}_AUCN')}; {FIXPH(f'FIX_{a}_DAUCN_TAB')}", f"{FIXPH(f'FIX_{a}_AUCL')}; {FIXPH(f'FIX_{a}_DAUCL_TAB')}", FIXPH(f"FIX_{a}_H5")])
    table(d, ["Arm", "Cut-off", f"Flips, primary pairs (n = {V['n']})", "Change in flips vs frozen CNN, pp (95% CI)", "Holm-adjusted p",
              f"AUC, independent NLST (n = {V['cc_indep']}); change (95% CI)", "AUC, LUNA25 out-of-fold; change (95% CI)", "Criteria met"],
          rows, [2.8, 1.7, 1.9, 2.3, 1.6, 2.8, 2.8, 1.5],
          "**Table 4** Prespecified fix arm (protocol Amendment 2)",
          "All arms start from the 15 frozen CNN models and were trained on LUNA25 only. Each arm has its own 95%-sensitivity threshold. Fewer flips required "
          "an upper 95% confidence bound below 0 and a Holm-adjusted p < 0.05; safety required a lower 95% bound of the change in AUC above −0.01 in both test "
          "sets. Abbreviations as in Tables 2 and 3", size=8)


# ---------------- ESM tables ----------------
def ts1(d):
    pc_, lc = FP["flow"]["kernel_combos"], LU["flow"]["kernel_combos"]
    keys = sorted(set(pc_) | set(lc), key=lambda k: -(pc_.get(k, 0) + lc.get(k, 0)))
    sys.path.insert(0, f"{F.P7}/src"); from common import family
    rows = [[k.replace("->", " → "), f"{family(k.split('->')[0])} → {family(k.split('->')[1])}", pc_.get(k, 0), lc.get(k, 0)] for k in keys]
    table(d, ["Annotated → second kernel", "Kernel families", "NLST primary pairs", "LUNA25 pairs"], rows, [5, 4, 3, 3],
          "**Table S1** Kernel combinations of the analyzed pairs",
          "Kernel names as stored in the DICOM headers (GE: STANDARD, BONE, LUNG; Siemens: B30f, B50f, B60f, B80f and others; Philips: B, C, D, A; Toshiba: FC series). "
          "Families were prespecified (Methods S2); 'other' marks a kernel outside the prespecified lists (LUNA25 only).", size=8)


def ts2(d):
    sa = FP["sensitivity_analyses"]; pr = FP["primary"]
    lab = dict(excluding_pilot_nodules="Excluding pilot nodules", excluding_alt_nonuniform_spacing="Excluding second series with non-uniform spacing",
               one_nodule_per_patient_random="One random nodule per participant")
    rows = [["Primary analysis", V["n"], dci(pr), f"{pr['mcnemar_discordant_ai_only']} / {pr['mcnemar_discordant_size_only']}", pp(pr)]]
    for k, n in lab.items():
        r = sa[k]
        if k == "one_nodule_per_patient_random" and F.RX3: r = dict(r, ci95=F.RX3["one_nodule_per_participant"]["ci95"])
        rows.append([n, r["N"], dci(r) if "ci95" in r else f"{F.ppn(r['D'])} (–)", f"{r['mcnemar_discordant_ai_only']} / {r['mcnemar_discordant_size_only']}", pp(r)])
    pk = FP["pipeline_checks"]
    table(d, ["Analysis", "Nodules", "D, pp (95% CI)", "Discordant: CNN only / size only", "p"], rows, [6, 2, 3.5, 3.5, 2],
          "**Table S2** Sensitivity analyses of the primary endpoint",
          f"No analyzed second series had non-uniform slice spacing, so that analysis equals the primary one. The one-nodule CI is a bootstrap over the selected nodules (one per participant). "
          f"Pipeline checks: the model inputs of all re-processed annotated members equaled the threshold-setting arrays (fraction equal, "
          f"{pk['P1b_cnn_equal_frac']:.2f}); the largest absolute probability difference against the frozen scores was {pk['P3_cnn_maxabs']:.1e} (CNN), "
          f"{pk['P3_fmcib_maxabs']:.1e} (FMCIB) and {pk['P3_ctfm_maxabs']:.1e} (CT-FM). " + ABBR_MAIN)


def ts3(d):
    dc = FP["discrimination_by_family"]; rows = []
    for k, n in (("cnn", "CNN"), ("fmcib", "FMCIB probe"), ("ctfm", "CT-FM probe"), ("brock", "Brock model")):
        r = dc[k]; c = r["calibration"]
        rows.append([n, f3(r["auc_soft"]), f3(r["auc_sharp"]), f"{f3(r['dauc_sharp_minus_soft'])} ({f3(r['dauc_ci95'][0])}, {f3(r['dauc_ci95'][1])})",
                     f"{pc(r['sens_soft'])} / {pc(r['sens_sharp'])}", f"{pc(r['spec_soft'])} / {pc(r['spec_sharp'])}",
                     f"{c['soft']['slope']:.2f} / {c['sharp']['slope']:.2f}"])
    l6 = dc["lr6"]; rows.append(["Size ≥ 6 mm", "–", "–", "–", f"{pc(l6['sens_soft'])} / {pc(l6['sens_sharp'])}", f"{pc(l6['spec_soft'])} / {pc(l6['spec_sharp'])}", "–"])
    table(d, ["Model", "AUC soft", "AUC sharp", "Difference (95% CI)", "Sensitivity soft / sharp", "Specificity soft / sharp", "Calibration slope soft / sharp"],
          rows, [2.8, 1.6, 1.6, 3.2, 2.6, 2.6, 2.4],
          f"**Table S3** Discrimination and operating point by kernel family, primary cohort ({V['n']} nodules; Brock model {V['brock_N']})",
          "Benign nodules came mostly from the LIDC-protocol collection and malignant nodules from two cancer collections, so absolute AUCs may be biased; "
          "the within-nodule differences are not affected. Calibration slope from logistic recalibration of the logit. AUC, area under the receiver operating "
          "characteristic curve; " + ABBR_MAIN, size=8)


def ts4(d):
    fb = FP["flips_by"]; rows = []
    lab = dict(vendor="Scanner vendor", kernel_combo=None, annotated_member_family="Kernel family of the annotated member", label="Reference label",
               size_category_original="Size category of the annotated member", cnn_logit_distance_from_threshold="CNN logit distance from threshold",
               source="Annotation collection")
    ren = {"GE": "GE", "SE": "Siemens", "PH": "Philips", "TO": "Toshiba", "<=1": "≤ 1", ">1": "> 1", "nlst_sybil": "NLST-Sybil", "nlstseg": "NLSTSeg",
           "lidc_annot_nlst501": "LIDC-annot-NLST501", "2 (<6 mm)": "< 6 mm", "3 (6-<8)": "6 to < 8 mm", "4A (8-<15)": "8 to < 15 mm", "4B (>=15)": "≥ 15 mm"}
    for k, title in lab.items():
        if not title: continue
        rows.append([f"§{title}", "", "", "", "", "", ""])
        for s, r in fb[k].items():
            rows.append([f"  {ren.get(s, s)}", r["N"]] + [nk(r[x], r["N"]) for x in ("cnn", "fmcib", "ctfm", "lr6", "lr4cat")])
    rows.append(["§Kernel pair (pairs with N ≥ 30)", "", "", "", "", "", ""])
    for k, r in SX["flip_by_kernel_pair_n>=30"].items():
        rows.append([f"  {k}", r["cnn"]["N"], rate(r["cnn"]), "–", "–", rate(r["lr6"]), "–"])
    table(d, ["Stratum", "N", "CNN", "FMCIB", "CT-FM", "Size ≥ 6 mm", "Four size categories"], rows, [4.2, 1.2, 2.4, 2.4, 2.4, 2.4, 2.4],
          "**Table S4** Decision flips by stratum, primary cohort",
          f"Descriptive. Chi-square test of CNN flip proportions across vendors with ≥ 100 nodules: {pfmt(SX['cnn_flip_vendor_chi2_p']).replace('*', '')} (unadjusted). "
          "Per-vendor D (CNN minus size ≥ 6 mm, pp, 95% CI): " + "; ".join(
              f"{ren[v]} {dci(SX['flip_by_vendor'][v]['D_cnn_minus_lr6'])}" for v in ("GE", "SE", "PH")) + ". " + ABBR_MAIN, size=7.5)


def ts5(d):
    cf = SX["mondrian_conformal_alpha_0.05"]; rows = []
    sch = dict(frozen_global="Frozen global threshold", pooled_conformal="Pooled conformal", mondrian_by_family="Kernel-specific (Mondrian) conformal")
    for k, n in (("cnn", "CNN"), ("fmcib", "FMCIB probe"), ("ctfm", "CT-FM probe")):
        for s, sn in sch.items():
            r = cf[k][s]
            rows.append([n if s == "frozen_global" else "", sn, f"{pc(r['soft']['miss_rate']['rate'])} [{ci_pc(r['soft']['miss_rate']['ci95'])}]",
                         f"{pc(r['sharp']['miss_rate']['rate'])} [{ci_pc(r['sharp']['miss_rate']['ci95'])}]",
                         f"{pc(r['soft']['spec']['rate'])} / {pc(r['sharp']['spec']['rate'])}", pc(r["flip"]["rate"])])
    table(d, ["Model", "Threshold", "Miss rate, soft [95% CI]", "Miss rate, sharp [95% CI]", "Specificity soft / sharp", "Flips"], rows,
          [2.4, 4.2, 3.0, 3.0, 2.6, 1.4], "**Table S5** Kernel-specific (Mondrian) conformal rule-out thresholds at a 5% miss level, primary cohort",
          "Exploratory, five-fold participant-level cross-fit within the primary cohort (Methods S4). Miss rate = malignant nodules ruled out; specificity = benign "
          "nodules ruled out. " + ABBR_MAIN, size=8)


def ts6(d):
    rows = [["§By vendor", "", "", ""]]
    ren = {"GE": "GE", "SE": "Siemens", "PH": "Philips", "TO": "Toshiba"}
    for v in ("GE", "SE", "PH", "TO"):
        r = LU["flip_by_vendor"][v]; rows.append([f"  {ren[v]}", r["cnn"]["N"], rci(r["cnn"]), rci(r["lr6"])])
    rows.append(["§By CNN seed (mean of the fold models of one seed)", "", "", ""])
    for s, r in LU["flip_per_seed"].items(): rows.append([f"  Seed {['cvck', 'cv_s1', 'cv_s2'].index(s) + 1}", r["N"], rci(r), "–"])
    rows.append(["§By distance from threshold", "", "", ""])
    r = LU["cnn_flip_far_from_threshold"]; rows.append(["  CNN logit > 1 from threshold", r["N"], rci(r), "–"])
    table(d, ["Stratum", "N", "CNN flips [95% CI]", "Size ≥ 6 mm flips [95% CI]"], rows, [6, 1.6, 4.4, 4.4],
          f"**Table S6** LUNA25 kernel pairs: flips by vendor, seed and distance from the threshold ({V['l_n']} pairs)",
          f"Out-of-fold CNN scores. Sensitivity at the frozen threshold was {pc(LU['auc_soft_vs_sharp']['sens_soft'])} on soft and "
          f"{pc(LU['auc_soft_vs_sharp']['sens_sharp'])} on sharp members. " + ABBR_MAIN, size=8)


def ts7(d):
    T = TH; rows = [["CNN", rci(T["primary_contrast"]["F_CNN"]), f"{dci(T['primary_contrast'])}; {pp(T['primary_contrast'])}"]]
    for k, n in (("fmcib", "FMCIB probe"), ("ctfm", "CT-FM probe")):
        r = T["models_vs_LR6"][k]; rows.append([n, rci(r["F"]), f"{dci(r)}; {pp(r)}"])
    rows.append(["Size ≥ 6 mm", rci(T["primary_contrast"]["F_LR6"]), "Reference"]); rows.append(["Four size categories", rci(T["lungrads_4cat_flip"]), "–"])
    ag = T["agreement_thick_minus_thin"]; au = T["auc_thin_vs_thick"]
    rows2 = [[n, f"{ag[k]['icc21']:.3f}", loa(ag[k], "mean_diff_2_minus_1"), f"{f3(au[k]['auc_1'])} / {f3(au[k]['auc_2'])}",
              f"{f3(au[k]['dauc_2_minus_1'])} ({f3(au[k]['ci95'][0])}, {f3(au[k]['ci95'][1])})", f"{pc(au[k]['sens_thin'])} / {pc(au[k]['sens_thick'])}"]
             for k, n in (("cnn", "CNN"), ("fmcib", "FMCIB probe"), ("ctfm", "CT-FM probe"))]
    sd = T["seg_mean_diameter_thick_minus_thin"]
    rows2.append(["Mean diameter (mm)", f"{sd['icc21']:.3f}", loa(sd, "mean_diff_2_minus_1"), "–", "–", "–"])
    table(d, ["Model", "Flips [95% CI]", "D vs size ≥ 6 mm, pp (95% CI); p"], rows, [4, 6, 6],
          f"**Table S7a** Thickness pairs: decision flips ({V['t_n']} pairs, {V['t_mal']} malignant, {V['t_pt']} participants)", "Descriptive substudy. " + ABBR_MAIN, size=8)
    table(d, ["Model", "ICC(2,1)", "Mean difference (LoA)", "AUC thin / thick", "Difference (95% CI)", "Sensitivity thin / thick"], rows2, [3, 1.6, 3.2, 2.6, 3.2, 2.6],
          "**Table S7b** Thickness pairs: agreement and discrimination (thick minus thin)", "AUC, area under the receiver operating characteristic curve; " + ABBR_MAIN, size=8)


def ts8(d):
    rows = []
    for a, n in (("A0", "Frozen CNN"), ("A1", "Test-time augmentation"), ("A2", "Kernel-augmentation fine-tuning"), ("A3", "Paired-consistency fine-tuning")):
        extra = [FIXPH(f"FIX_{a}_SENS"), FIXPH(f"FIX_{a}_SPEC"), FIXPH(f"FIX_{a}_ICC")]
        if a == "A0": rows.append([n, FIXPH("FIX_A0_F_T2"), "Reference", F.dshort(FP["primary"])] + extra)
        else: rows.append([n, FIXPH(f"FIX_{a}_F_T2"), FIXPH(f"FIX_{a}_DF_T2"), FIXPH(f"FIX_{a}_D_LR6")] + extra)
    table(d, ["Arm", "Flips, LUNA25 out-of-fold pairs", "Change vs A0, pp (95% CI)", "D vs size ≥ 6 mm on primary pairs, pp (95% CI)",
              "Sensitivity, soft and sharp", "Specificity, soft and sharp", "Logit ICC(2,1), primary pairs"], rows, [3.2, 2.6, 2.8, 2.8, 2.2, 2.2, 1.6],
          "**Table S8** Fix arm: secondary, descriptive endpoints", "Protocol Amendment 2. Sensitivity and specificity are on the primary pairs at each arm's own threshold. " + ABBR_MAIN, size=8)


def ts9(d):
    RX = F.RX; mm = lambda x: f"{x:.0f}"
    rows = [[f"{o['size_mm']} mm", pc(o["positive_rate"]), f3(o["cnn_threshold"]), f"{pc(o['sens_size'])} / {pc(o['sens_cnn'])}",
             rate(o["size"]), rate(o["cnn"]), f"{dci(o['D'])}; {pv(o['D'])}"] for o in RX["operating_point_matched"]]
    table(d, ["Size cut-off", "Positive rate", "Matched CNN threshold", "Sensitivity, size / CNN", "Size flips", "CNN flips", "D, pp (95% CI); p"], rows,
          [1.8, 1.8, 2.0, 2.6, 2.6, 2.6, 3.4], f"**Table S9a** Operating points matched to the size rule (primary pairs, n = {V['n']}; exploratory)",
          "The CNN threshold gives the same positive rate on the annotated members as the size cut-off. Sensitivity on the annotated members. " + ABBR_MAIN, size=8)
    names = {"A0": "Frozen CNN", "A1": "Test-time augmentation", "A2": "Kernel-augmentation fine-tuning", "A3": "Paired-consistency fine-tuning"}
    rows = []
    for a, v in RX["luna25_threshold"].items():
        rows.append([names[a], f3(v["threshold"]), pc(v["sens_nlst"]), rate(v["flips"]), "Reference" if a == "A0" else f"{dci(v['dF_vs_A0'])}; {pv(v['dF_vs_A0'])}",
                     f"{dci(v['D_vs_size'])}; {pv(v['D_vs_size'])}"])
    table(d, ["Arm", "Threshold (LUNA25)", "Sensitivity, NLST", "Flips, primary pairs", "Change vs frozen CNN, pp (95% CI); p", "D vs size ≥ 6 mm, pp (95% CI); p"], rows,
          [3.4, 1.8, 1.8, 2.6, 3.4, 3.4], "**Table S9b** Thresholds set on out-of-fold LUNA25 scores (5th percentile of malignant scores; exploratory)",
          "Sensitivity of the annotated members of the primary pairs. " + ABBR_MAIN, size=8)
    mf = RX["malignant_flips"]; sc = mf["size_category"]
    rows = [["Ruled out on the soft member only", mf["ruled_out_on_soft_only"]], ["Ruled out on the sharp member only", mf["ruled_out_on_sharp_only"]],
            ["Mean diameter < 6 mm", sc.get("<6", 0)], ["  of which without a segmented diameter", sum(1 for x in mf["mean_diameter_mm"] if x == 0)], ["Mean diameter 6 to < 8 mm", sc.get("6-<8", 0)], ["Mean diameter 8 to < 15 mm", sc.get("8-<15", 0)],
            ["Mean diameter ≥ 15 mm", sc.get(">=15", 0)],
            ["Siemens / GE / Philips / Toshiba", " / ".join(str(mf["vendor"].get(v, 0)) for v in ("SE", "GE", "PH", "TO"))],
            ["Size decision also flipped", mf["size_decision_also_flipped"]]]
    table(d, ["Malignant nodules with a CNN flip", f"n (of {mf['n']})"], rows, [8, 3], "**Table S9c** Malignant nodules whose CNN decision flipped (primary pairs)",
          "Mean diameter on the annotated member. " + ABBR_MAIN, size=8)


SEEDNAME = {"cvck": 1, "cv_s1": 2, "cv_s2": 3}
def ts10(d):
    RX = F.RX; rows = []
    for tag, v in RX["per_seed"].items():
        rows.append([f"Seed {SEEDNAME[tag]} ensemble (5 folds)", f3(v["threshold"]), rate(v["flips"]), f"{dci(v['D_vs_size'])}; {pv(v['D_vs_size'])}"])
    for mdl in RX["single_model"]["models"]:
        rows.append([f"Single model, seed {SEEDNAME[mdl['seed']]}, fold {mdl['fold'] + 1}", f3(mdl["threshold"]), f"{mdl['flips']} of {RX['single_model']['N']} ({pc(mdl['rate'])})", "–"])
    table(d, ["Model", "Threshold", "Flips, primary pairs", "D vs size ≥ 6 mm, pp (95% CI); p"], rows, [5.5, 2, 4, 4.5],
          "**Table S10** Flips of per-seed ensembles and single models (exploratory)",
          f"Each model has its own 95%-sensitivity threshold on the {V['cc_indep']} in-volume independent NLST nodules. Size flips: {V['F_lr6']}. " + ABBR_MAIN, size=8)


def ts11(d):
    PB = F.PB; P = PB["primary"]; rows = []
    for k, n in (("pub3d", "3D (index public model)"), ("pub2d", "2D")):
        r = P[k]; a = r["agreement_sharp_minus_soft"]
        rows.append([n, f"{PB['thresholds'][k]:.2g}", f3(PB["auc_original_members_independent_nlst"][k]), f"{f3(r['auc']['auc_1'])} / {f3(r['auc']['auc_2'])}",
                     f"{pc(r['sens_soft'])} / {pc(r['sens_sharp'])}", f"{pc(r['spec_soft'])} / {pc(r['spec_sharp'])}", rate(r["F"]),
                     f"{dci(r['vs_size'])}; {pv(r['vs_size'])}", f"{dci(r['vs_cnn'])}; {pv(r['vs_cnn'])}", f"{a['icc21']:.3f}"])
    table(d, ["Model", "Threshold", "AUC, threshold set", "AUC soft / sharp", "Sensitivity soft / sharp", "Specificity soft / sharp", "Flips",
              "D vs size, pp (95% CI); p", "vs CNN, pp (95% CI); p", "ICC"], rows, [1.9, 1.3, 1.3, 1.7, 1.8, 1.8, 2.0, 2.6, 2.6, 1.0],
          f"**Table S11** Official LUNA25 challenge baseline on the primary pairs (n = {V['n']}; post hoc, protocol Amendment 3)",
          f"Released weights and the challenge's own patch extraction, unchanged. Threshold set by the same 95%-sensitivity rule on the {V['thr_n']} independent NLST "
          f"nodules ({V['thr_nmal']} malignant), before any second member was scored. LUNA25 pairs, descriptive only because the model may have been trained on the "
          f"annotated members (in-sample): 3D flips {V['pubL_F']}, size {V['pubL_size']}; malignant flips {V['pubL_mal']}; 2D flips {V['pubL_2d']}. "
          "AUC, area under the receiver operating characteristic curve; " + ABBR_MAIN, size=7.5)


def ts12(d):
    X = F.RX3; rows = []; nm = dict(cnn="CNN", fmcib="FMCIB probe", ctfm="CT-FM probe", pub3d="LUNA25 baseline (public)", size="Size ≥ 6 mm")
    rows.append(["§a Flips reweighted to a malignancy prevalence of 1% / 2% / 4%", "", "", ""])
    for k in ("cnn", "fmcib", "ctfm", "pub3d", "size"):
        r = [X["prevalence_reweighted"][p][k] for p in ("0.01", "0.02", "0.04")]
        dd = r[0]
        rows.append([f"  {nm[k]}", " / ".join(pc(v["rate"]) for v in r), f"{pc(r[0]['rate'])} ({ci_pc(r[0]['ci95'])})",
                     "Reference" if k == "size" else f"{F.ppn(dd['D_vs_size'])} ({F.ppn(dd['D_ci95'][0], sign=False)}, {F.ppn(dd['D_ci95'][1], sign=False)})"])
    rows.append(["§b AUC within size categories (annotated member)", "CNN (95% CI)", "Mean diameter (95% CI)", "Difference (95% CI)"])
    for c, v in X["auc_within_category"].items():
        lab = {"<6": "< 6 mm", "6-<8": "6 to < 8 mm", "8-<15": "8 to < 15 mm", ">=15": "≥ 15 mm"}[c]
        rows.append([f"  {lab} (n = {v['n']}; {v['malignant']} malignant)", f"{f2(v['cnn'])} ({f2(v['cnn_ci95'][0])}, {f2(v['cnn_ci95'][1])})",
                     f"{f2(v['diameter'])} ({f2(v['diameter_ci95'][0])}, {f2(v['diameter_ci95'][1])})", F.m(f"{v['diff']:+.2f}") + f" ({f2(v['diff_ci95'][0])}, {f2(v['diff_ci95'][1])})"])
    q = X["second_size_measure"]
    rows.append(["§c Second, rule-based size measure", "Flips", "D, CNN minus measure, pp (95% CI)", ""])
    rows.append(["  Cut-off 6 mm", rate(q["flip_6mm"]), dci(q["D_cnn_vs_6mm"]), ""])
    rows.append([f"  Cut-off {q['cut_matched_mm']:.1f} mm (positive rate of the 6-mm rule)", rate(q["flip_matched"]), dci(q["D_cnn_vs_matched"]), ""])
    table(d, ["Analysis", "1% / 2% / 4%", "At 1% (95% CI)", "D vs size at 1%, pp (95% CI)"], rows, [5.6, 3.6, 3.4, 3.6],
          f"**Table S12** Sensitivity analyses: prevalence reweighting, within-category discrimination and a second size measure (primary pairs, n = {V['n']}; exploratory)",
          "a: flip rate = prevalence × flip rate in malignant nodules + (1 − prevalence) × flip rate in benign nodules, each model at its frozen threshold. "
          "b: frozen CNN and segmenter mean diameter. c: diameter of the largest sphere inside the region above −400 HU at the block center (Euclidean distance "
          f"transform on the 1-mm grid; no learning). It agreed poorly with the segmenter (Spearman {q['spearman_vs_segmenter']:.2f}; AUC {f2(q['auc_annotated'])} vs "
          f"{f2(q['auc_segmenter_diameter'])}), and its values are coarse (1-mm grid), which lowers flips. Participant-level bootstrap 95% CIs (2000 resamples). " + ABBR_MAIN, size=7.5)


def ts13(d):
    X = F.RX4; M = X["matrix_soft_rows_sharp_cols"]; c = M["categories"]
    rows = [[f"Soft member, category {c[i]}"] + [str(v) for v in M["counts"][i]] + [str(sum(M["counts"][i]))] for i in range(4)]
    rows.append(["Total"] + [str(sum(M["counts"][i][j] for i in range(4))) for j in range(4)] + [str(V["n"])])
    b = X
    table(d, ["", "Sharp: 2", "Sharp: 3", "Sharp: 4A", "Sharp: 4B", "Total"], rows, [5.0, 2.2, 2.2, 2.2, 2.2, 2.2],
          f"**Table S13** Lung-RADS size category of the soft and the sharp member (primary pairs, n = {V['n']}; descriptive)",
          f"Categories from the automatic mean diameter: 2, < 6 mm; 3, 6 to < 8 mm; 4A, 8 to < 15 mm; 4B, ≥ 15 mm (attenuation rules not applied). "
          f"Changes across the 6-mm boundary (2 vs 3 or higher): {rate(b['boundary_2_vs_3plus'])}; across 8 mm: {rate(b['boundary_3_vs_4Aplus'])}; across 15 mm: "
          f"{rate(b['boundary_4A_vs_4B'])}. Changes in malignant nodules: {rate(b['any_change_malignant'])}; in benign nodules: {rate(b['any_change_benign'])}. "
          f"CNN flips that coincided with a category change: {b['cnn_flip_and_category_change']} of {b['cnn_flip_total']}", size=8)


def ts14(d):
    E = F.RX4["exclusion_characteristics"]; cols = [("analysed", "Analyzed"), ("excluded_misaligned", "Excluded: misaligned"), ("excluded_no_coverage", "Excluded: nodule not in second series")]
    g = lambda k: E[k]; iq = lambda v, q: f"{v:.1f} ({q[0]:.1f}–{q[1]:.1f})"
    rows = [["Nodules / participants / series"] + [f"{g(k)['nodules']} / {g(k)['participants']} / {g(k)['series']}" for k, _ in cols],
            ["Malignant, n (%)"] + [f"{g(k)['malignant']} ({pc(g(k)['malignant_pct'])})" for k, _ in cols],
            ["Scanner: GE / Siemens / Philips / Toshiba"] + [" / ".join(str(g(k)["vendor"].get(v, 0)) for v in ("GE", "SE", "PH", "TO")) for k, _ in cols],
            ["Slice thickness (mm), median (IQR)"] + [iq(g(k)["slice_thickness_median"], g(k)["slice_thickness_iqr"]) for k, _ in cols],
            ["Annotation diameter (mm), median (IQR)"] + [iq(g(k)["annotation_diameter_median"], g(k)["annotation_diameter_iqr"]) for k, _ in cols],
            ["Annotated member sharp, n"] + [str(g(k)["annotated_sharp"]) for k, _ in cols],
            ["Second series with non-uniform slice spacing, n"] + [str(g(k)["alt_nonuniform_spacing"]) for k, _ in cols],
            ["Normalized cross-correlation, median"] + [f"{g(k)['ncc0_median']:.2f}" if g(k)["ncc0_median"] == g(k)["ncc0_median"] else "–" for k, _ in cols]]
    table(d, ["Characteristic"] + [n for _, n in cols], rows, [6.0, 3.4, 3.4, 3.4],
          "**Table S14** Primary-cohort pairs analyzed and excluded before scoring (image-only checks, Amendment 1)",
          "Annotation diameter from the annotation collection. Excluded pairs were not scored. IQR, interquartile range", size=8)


TABLES = {"S13": ts13, "S14": ts14, "S12": ts12, "S11": ts11, "1": table1, "2": table2, "3": table3, "4": table4, "S1": ts1, "S2": ts2, "S3": ts3, "S4": ts4, "S5": ts5, "S6": ts6, "S7": ts7, "S8": ts8, "S9": ts9, "S10": ts10}
CAPTIONS = {
    1: "**Fig. 1** Study flowchart. Primary cohort: National Lung Screening Trial (NLST) nodules of participants not in LUNA25 with a second "
       "reconstruction of the same acquisition and a different kernel. Supportive cohorts: LUNA25 kernel pairs (scored out-of-fold) and NLST pairs with the "
       "same kernel but a different slice thickness. Pairs were excluded before scoring when the second series missed the nodule or was misaligned.",
    2: "**Fig. 2** Difference in flip proportion (D) between each model and the size decision (mean diameter ≥ 6 mm), in percentage points (pp), with "
       "participant-level bootstrap 95% confidence intervals. Diamond, primary endpoint; dashed line, non-inferiority margin (+2 pp). Values above 0 mean "
       "more flips than size. The public-model row is post hoc, vendor rows are exploratory and the thickness row is descriptive. CNN, convolutional neural "
       "network; CT-FM, CT foundation model; FMCIB, foundation model for cancer imaging biomarkers",
    3: "**Fig. 3** Where flips occurred (primary cohort). **a** By size category of the annotated member. **b** By distance of the CNN logit from the "
       "threshold (left) and by label (right). **c** Logit agreement between members: mean difference and 95% limits of agreement. Abbreviations as in Fig. 2",
    4: "**Fig. 4** Flip proportion against the positive rate on the annotated member, with the threshold varied (primary cohort; post hoc): **a** CNN, "
       "**b** FMCIB, **c** CT-FM, **d** public LUNA25 baseline, each with the mean diameter (orange). Bands, bootstrap 95% confidence intervals; dots, "
       "95%-sensitivity thresholds; squares, the 6-mm rule. Abbreviations as in Fig. 2",
}


def inline_figure(d, n):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.add_run().add_picture(f"{FIG}/Figure_{n}.png", width=Cm(15.5))
    para(d, CAPTIONS[n], size=10, single=True, after=12)


def body_to_doc(d, lines, main=True):
    nw = 0; tail = False
    for l in lines:
        if l.startswith("# ") and (l.startswith("# Declaration") or l.startswith("# Data availability")): tail = True
        if tail: main = False
        if l.startswith("# "): heading(d, l[2:], 1); nw += words(l[2:]) if main and l[2:] not in ("References",) else 0
        elif l.startswith("## "): heading(d, l[3:], 2); nw += words(l[3:]) if main else 0
        elif l.startswith("@TABLE "): TABLES[l.split()[1]](d)
        elif l.startswith("@FIGURE "): inline_figure(d, int(l.split()[1]))
        elif l.strip(): para(d, l, indent=True); nw += words(l)
    return nw


def references(d, R):
    heading(d, "References", 1)
    for i, r in enumerate(R, 1):
        p = para(d, f"[{i}] {r}", size=11, single=False); p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.9)


if __name__ == "__main__":
    os.system(f"python3 {H}/fill_values.py")
    src, REFS, order = cite_all(open(f"{H}/manuscript_filled.md").read())
    B = parse(src)
    d = new_doc(line_numbers=True)
    para(d, B["TITLE"][0], bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    heading(d, "Abstract", 1)
    abs_lines = [l for l in B["ABSTRACT"] if l.strip()]
    for l in abs_lines: para(d, l)
    kp = [l.strip() for l in B["HIGHLIGHTS"] if l.strip()]
    heading(d, "Keywords", 1); para(d, B["KEYWORDS"][0].strip())
    heading(d, "Abbreviations", 1); para(d, B["ABBREV"][0].strip())
    page_break(d)
    main_words = body_to_doc(d, B["BODY"])
    page_break(d); references(d, REFS)
    d.save(f"{OUT}/Manuscript.docx"); main_table_words = sum(TABLE_LEGEND_WORDS)

    # ---------------- ESM ----------------
    ssrc, SREFS, _ = cite_all(open(f"{H}/supplement_filled.md").read())
    S = parse(ssrc); e = new_doc()
    para(e, S["TITLE"][0], bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    sb = S["BODY"]; t0 = [l for l in S.get("TITLE", [])[1:] if l.strip()]
    for l in t0: para(e, l, align=WD_ALIGN_PARAGRAPH.CENTER)
    body_to_doc(e, [l for l in sb if l.strip() != "# References"], main=False)
    references(e, SREFS)
    e.save(f"{OUT}/Supplementary.docx")

    # ---------------- title page ----------------
    tp = new_doc(numbered=False)
    para(tp, B["TITLE"][0], bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER); para(tp, "")
    p = tp.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Quang-Tuyen Lai"); r = p.add_run("1"); r.font.superscript = True
    p.add_run(", Thanh-Nghia Nguyen"); r = p.add_run("1,*"); r.font.superscript = True
    para(tp, "")
    p = tp.add_paragraph(); r = p.add_run("1"); r.font.superscript = True
    p.add_run(" Faculty of Electrical and Electronics Engineering, Ho Chi Minh City University of Technology and Engineering (HCMUTE), "
              "1 Vo Van Ngan Street, Thu Duc, Ho Chi Minh City 700000, Vietnam")
    para(tp, "")
    para(tp, "**Corresponding author:** Thanh-Nghia Nguyen, Faculty of Electrical and Electronics Engineering, Ho Chi Minh City University of "
             "Technology and Engineering, 1 Vo Van Ngan Street, Thu Duc, Ho Chi Minh City 700000, Vietnam. Email: nghiant@hcmute.edu.vn. ORCID: 0000-0001-7366-2257")
    para(tp, "**Quang-Tuyen Lai:** Email: 2612108@student.hcmute.edu.vn. ORCID: 0009-0003-9898-9696"); para(tp, "")

    # ---------------- declarations (Elsevier; on the title page so that the manuscript stays anonymized) ----------------
    for t in ["**CRediT authorship contribution statement**",
              "**Quang-Tuyen Lai:** Conceptualization, Methodology, Software, Formal analysis, Data curation, Visualization, Writing – original draft. "
              "**Thanh-Nghia Nguyen:** Conceptualization, Supervision, Validation, Writing – review & editing.",
              "**Declaration of competing interest**",
              "The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence "
              "the work reported in this paper.",
              "**Funding**",
              "This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.",
              "**Acknowledgements**",
              "The authors thank the National Cancer Institute for access to NCI's data collected by the National Lung Screening Trial (NLST). The statements "
              "contained herein are solely those of the authors and do not represent or imply concurrence or endorsement by NCI. The authors thank the organizers "
              "of the LUNA25 challenge, the creators of the NLST-Sybil, NLSTSeg and LIDC-annot-NLST501 annotation collections, and the NCI Imaging Data Commons "
              "for making these data publicly available.",
              "**Ethics statement**",
              "Institutional review board approval and informed consent were not required, because the study used only publicly available, de-identified data "
              "under their public data-use terms; NLST participants gave written informed consent at enrollment.",
              "**Data and code availability**",
              "Images and annotations: NCI Imaging Data Commons and Zenodo (LUNA25). Code, aggregate results, protocol and amendment log: "
              "https://github.com/2612108/nlst-kernel-pair-reproducibility"]:
        para(tp, t, after=4)
    tp.save(f"{OUT}/Title_page.docx")

    # ---------------- highlights (separate file; 3-5 bullets, <= 85 characters each incl. spaces) ----------------
    hl = new_doc(numbered=False); para(hl, "**Highlights**")
    for l in kp: para(hl, "• " + l, after=2)
    hl.save(f"{OUT}/Highlights.docx")

    # ---------------- cover letter ----------------
    cl = new_doc(numbered=False)
    for t in ["Dear Editor-in-Chief,",
              f"We submit the manuscript entitled “{B['TITLE'][0].strip()}” for consideration as a Research Article in the European Journal of Radiology.",
              "Nodule malignancy algorithms are increasingly proposed to rule out benign screen-detected nodules at a fixed threshold. Such algorithms are "
              "usually validated on one reconstruction, but the same CT acquisition is often reconstructed with both a soft and a sharp kernel. We used paired "
              "reconstructions of the same National Lung Screening Trial acquisitions as a natural experiment, in which only the kernel differs. We compared "
              "how often the decision of a frozen algorithm changed with how often an automatic 6-mm size decision changed. The protocol, the margin and the "
              "thresholds were fixed before any second reconstruction was scored.",
              f"In {V['n']} paired nodules, the algorithm decision changed for {V['F_cnn_pc']} and the size decision for {V['F_lr6_pc']}; the prespecified "
              f"comparison was inconclusive. Single models of the ensemble changed {V['single_min']} to {V['single_max']} of decisions. The area under the curve "
              f"was almost the same on both kernels ({V['auc_soft']} and {V['auc_sharp']}), yet decisions changed. A public challenge model, added post hoc, "
              f"changed {V['pub_F_pc']} of decisions, and flip rates of all models and of size depended on the operating point. Flips occurred near the threshold and mostly "
              "in benign nodules. Three prespecified fixes did not meet their success criteria. We report these inconclusive and negative results as they are, "
              "because they concern every site that sends a different reconstruction to such software.",
              "The study used only public, de-identified data. The manuscript has not been published and is not under consideration elsewhere. All authors "
              "approved the submission and declare no competing interests and no funding. The use of an AI assistant is declared in the manuscript.",
              "Sincerely,", "Thanh-Nghia Nguyen (corresponding author), on behalf of the authors",
              "Faculty of Electrical and Electronics Engineering, Ho Chi Minh City University of Technology and Engineering (HCMUTE), "
              "1 Vo Van Ngan Street, Thu Duc, Ho Chi Minh City 700000, Vietnam. Email: nghiant@hcmute.edu.vn"]:
        para(cl, t, after=8)
    cl.save(f"{OUT}/Cover_letter.docx")

    for n in (1, 2, 3, 4):
        for ext in ("tif", "eps"): shutil.copy(f"{FIG}/Figure_{n}.{ext}", f"{OUT}/Figure_{n}.{ext}")

    # ---------------- counts ----------------
    intro = []; on = False
    for l in B["BODY"]:
        if l.startswith("# Introduction"): on = True; continue
        if l.startswith("# ") and on: break
        if on and l.strip(): intro.append(l)
    print("references", len(REFS), "| Eur J Radiol refs", sum(refs.DOI[k].startswith("10.1016/j.ejrad") for k in order))
    print("abstract words", words(" ".join(re.sub(r"\*\*[^*]+\*\* ", "", l) for l in abs_lines)))
    print("main text words (intro-conclusion, incl. headings)", main_words, "| introduction", words(" ".join(intro)))
    for l in kp: print("highlight chars", len(l), l)
    aw = words(" ".join(re.sub(r"\*\*[^*]+\*\* ", "", l) for l in abs_lines)); lw = sum(words(re.sub(r"\*\*[^*]+\*\*", "", c)) for c in CAPTIONS.values())
    print(f"EJR count: abstract {aw} + main {main_words} + figure legends {lw} = {aw + main_words + lw} (limit 4000 incl. abstract and legends); with table titles/footnotes {main_table_words}: {aw + main_words + lw + main_table_words}")
    print("title words", words(B["TITLE"][0]))
    left = sorted(set(re.findall(r"\[\[(FIX_[A-Za-z0-9_]+)\]\]", src)))
    print("fix placeholders left in manuscript text:", len(left))
    json.dump(dict(order=order, refs=REFS), open(f"{H}/references.json", "w"), indent=1)

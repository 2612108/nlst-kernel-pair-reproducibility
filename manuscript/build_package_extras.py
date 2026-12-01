"""Submission extras for EJR (no numbers here; locations only): CLAIM 2024 checklist, GRRAS checklist, Vietnamese submission guide.
Writes out/CLAIM_2024_checklist.docx, out/GRRAS_checklist.docx, out/Huong_dan_nop_Bai7_EJR.docx.
usage: ~/paper_fm/venv/bin/python manuscript/build_package_extras.py"""
import os
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

H = os.path.dirname(os.path.abspath(__file__)); OUT = f"{H}/out"
TITLE = open(f"{H}/manuscript_src.md").read().split("\n")[0].replace("@TITLE", "").strip()


def doc():
    d = Document(); st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(10.5)
    for s in d.sections: s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(2)
    return d


def tab(d, header, rows, widths):
    t = d.add_table(rows=1 + len(rows), cols=len(header)); t.style = "Table Grid"
    for i, row in enumerate([header] + rows):
        for j, v in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j]); c.text = ""
            r = c.paragraphs[0].add_run(str(v)); r.font.size = Pt(9); r.bold = i == 0 or str(v).startswith("§")
            if str(v).startswith("§"): r.text = str(v)[1:]
    return t


# ---------------- CLAIM 2024 (item texts abbreviated from Tejani et al., Radiol Artif Intell 2024) ----------------
CLAIM = [
    ("§Title / Abstract", "", ""),
    (1, "Identify as AI study; name the AI technique", "Title; Abstract (Methods)"),
    (2, "Structured summary of design, methods, results, conclusions", "Abstract (Purpose/Methods/Results/Conclusion)"),
    ("§Introduction", "", ""),
    (3, "Scientific and clinical background; intended role of the AI approach", "Introduction, paragraphs 1–2"),
    (4, "Study aims, objectives and a priori hypotheses", "Introduction, last paragraph; Methods: Endpoints (non-inferiority margin)"),
    ("§Methods: study design", "", ""),
    (5, "Prospective or retrospective", "Methods: Study design and data (retrospective)"),
    (6, "Study goal and intended use of the AI model", "Introduction (rule-out use); Methods: Index model, comparators and operating points"),
    ("§Methods: data", "", ""),
    (7, "Data sources, public datasets and links", "Methods: Study design and data (NLST, IDC v25, NLST-Sybil, NLSTSeg, LIDC-annot-NLST501, LUNA25); Data availability"),
    (8, "Inclusion/exclusion criteria and case selection", "Methods: Study design and data; Paired reconstructions; Fig. 1; Methods S2"),
    (9, "Preprocessing steps, software and settings", "Methods: Paired reconstructions; Methods S2 (block cutting, resampling, windowing)"),
    (10, "Selection of data subsets during preprocessing", "Methods: Paired reconstructions (alignment check); Methods S1–S2; Table S14"),
    (11, "De-identification and regulatory compliance", "Methods: Study design and data (public de-identified data; ethics sentence); Title page"),
    (12, "Handling of missing data", "Methods: Paired reconstructions (pairs without coverage excluded); Methods S3 (Brock model only for linked nodules); Fig. 1"),
    (13, "Image acquisition protocol", "Methods: Paired reconstructions (same acquisition, slice thickness, kVp, mA); Table 1; Table S1"),
    ("§Methods: reference standard", "", ""),
    (14, "Methods to obtain the reference standard", "Methods: Study design and data (annotated cancers; LIDC-protocol nodules in participants without cancer)"),
    (15, "Rationale for the reference standard and its limitations", "Discussion: limitations (annotation collections differ for benign and malignant nodules)"),
    (16, "Source, number and qualifications of annotators", "Methods: Study design and data (expert annotation collections, refs 25–27)"),
    (17, "Annotation steps for the test set", "Methods: Study design and data (public annotations used as published; no new annotation)"),
    (18, "Inter- and intrarater variability", "Not applicable for labels (public collections); size comparator agreement with radiologist: Methods S6"),
    ("§Methods: data partitions", "", ""),
    (19, "Assignment to training, tuning and testing partitions", "Methods: Index model (LUNA25 participant folds); Study design and data (LUNA25 participants excluded); Methods S3, S5"),
    (20, "Level of disjointness", "Participant level (Methods: Study design and data; Supportive cohorts out-of-fold; Methods S5)"),
    (21, "Intended test sample size and how determined", "Methods: Endpoints (sample fixed by available pairs; no sample size calculated); Methods S6 (CI half-width)"),
    ("§Methods: model", "", ""),
    (22, "Detailed model description", "Methods: Index model, comparators and operating points; Methods S3; Methods S7 (public model)"),
    (23, "Software libraries, frameworks, versions", "Methods: Statistical analysis (Python, PyTorch, scikit-learn, SimpleITK versions)"),
    (24, "Initialization of model parameters", "Methods S3 (random initialization; frozen foundation-model features); Methods S5 (fix arm starts from frozen checkpoints)"),
    ("§Methods: training", "", ""),
    (25, "Training approach, augmentation, hyperparameters", "Methods S3; Methods S5"),
    (26, "Selection of the final model", "Methods S3 (inner validation set); Methods S5 (best inner-validation AUC)"),
    (27, "Ensembling", "Methods: Index model (mean of 15 models); Table S10 (per-seed and single models)"),
    ("§Methods: evaluation", "", ""),
    (28, "Performance metrics; comparison with published models", "Methods: Endpoints; public LUNA25 challenge model (post hoc), Brock model, foundation-model probes; Table 2; Table S11"),
    (29, "Statistical uncertainty and significance", "Methods: Statistical analysis (participant bootstrap, McNemar, Holm)"),
    (30, "Robustness or sensitivity analysis", "Results: Primary endpoint (pilot excluded, one nodule per participant); Table S2; Fig. 4; Table S12"),
    (31, "Explainability or interpretability", "Not performed; flips by distance from threshold and size reported (Fig. 3)"),
    (32, "Evaluation on internal data", "Supportive LUNA25 cohort scored out-of-fold (Results: Supportive cohorts; Table 3)"),
    (33, "Testing on external data", "Primary NLST cohort is external to LUNA25 training (Methods: Study design and data)"),
    (34, "Clinical trial registration", "Not applicable (retrospective reliability study); protocol and amendments time-stamped (Methods S1)"),
    ("§Results", "", ""),
    (35, "Numbers included and excluded", "Results: Cohorts; Fig. 1; Table S14"),
    (36, "Demographic and clinical characteristics", "Table 1"),
    (37, "Performance with uncertainty across partitions and subgroups", "Table 2; Table 3; Table 4; Tables S3–S4"),
    (38, "Diagnostic performance estimates and precision", "Table S3 (AUC, sensitivity, specificity by kernel); Table S11"),
    (39, "Failure analysis", "Results: Where flips occurred; Fig. 3; Table S9c (malignant flips)"),
    ("§Discussion", "", ""),
    (40, "Limitations", "Discussion: limitations paragraph"),
    (41, "Implications for practice", "Discussion; Conclusion"),
    ("§Other information", "", ""),
    (42, "Full protocol / technical details", "Methods S1–S8; protocol and amendment log in the public repository (title page)"),
    (43, "Availability of software, model and data", "Data availability section; title page"),
    (44, "Funding and role of funders", "Title page (no specific funding)"),
]

d = doc(); p = d.add_paragraph(); r = p.add_run("CLAIM 2024 checklist"); r.bold = True; r.font.size = Pt(13)
d.add_paragraph(f"Manuscript: {TITLE}")
d.add_paragraph("Checklist for Artificial Intelligence in Medical Imaging (CLAIM), 2024 update (Tejani et al., Radiol Artif Intell 2024;6:e240300). "
                "Item wording is abbreviated; locations refer to sections, tables and figures of the manuscript and the supplementary material.")
tab(d, ["Item", "Checklist item (abbreviated)", "Where reported"], [[str(a), b, c] if not str(a).startswith("§") else [a, "", ""] for a, b, c in CLAIM], [1.3, 6.5, 9.2])
d.save(f"{OUT}/CLAIM_2024_checklist.docx")

# ---------------- GRRAS (Kottner et al., J Clin Epidemiol 2011) ----------------
GRRAS = [
    (1, "Title/abstract: identify that interrater/intrarater reliability or agreement was investigated", "Title (stability across paired reconstructions); Abstract"),
    (2, "Name and describe the diagnostic or measurement device", "Methods: Index model, comparators and operating points; Methods S3, S7"),
    (3, "Specify the subject population of interest", "Methods: Study design and data (screen-detected and LIDC-protocol nodules in NLST)"),
    (4, "Specify the rater population of interest", "The 'raters' are two reconstructions (soft and sharp kernel) of one acquisition; Methods: Paired reconstructions"),
    (5, "Describe what is already known about reliability and agreement", "Introduction, paragraph 2"),
    (6, "Explain how the sample size was chosen", "Methods: Endpoints (fixed by available pairs; no sample size calculated)"),
    (7, "Describe the sampling method", "Methods: Paired reconstructions; Methods S2 (pair rule); Fig. 1"),
    (8, "Describe the measurement/rating process", "Methods: Paired reconstructions; Methods S2"),
    (9, "State whether measurements were conducted independently", "Methods: Index model (frozen models; each member scored separately with identical code)"),
    (10, "Describe the statistical analysis", "Methods: Endpoints; Statistical analysis (flip proportions, ICC(2,1), Bland–Altman limits of agreement)"),
    (11, "State the actual number of raters and subjects/objects", "Results: Cohorts; Fig. 1; Table 1"),
    (12, "Describe the sample characteristics", "Table 1; Table S1; Table S14"),
    (13, "Report estimates of reliability and agreement with measures of precision", "Table 2; Table 3; Fig. 2; Fig. 3c"),
    (14, "Discuss the practical relevance of the results", "Discussion; Conclusion"),
    (15, "Provide detailed results if possible", "Supplementary Tables S2–S14"),
]
d = doc(); p = d.add_paragraph(); r = p.add_run("GRRAS checklist"); r.bold = True; r.font.size = Pt(13)
d.add_paragraph(f"Manuscript: {TITLE}")
d.add_paragraph("Guidelines for Reporting Reliability and Agreement Studies (Kottner et al., J Clin Epidemiol 2011;64:96–106). Item wording is abbreviated.")
tab(d, ["Item", "Guideline item (abbreviated)", "Where reported"], [[str(a), b, c] for a, b, c in GRRAS], [1.3, 7.2, 8.5])
d.save(f"{OUT}/GRRAS_checklist.docx")

# ---------------- Vietnamese submission guide ----------------
d = doc()
def h(t, lvl=1):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = True; r.font.size = Pt(13 if lvl == 1 else 11.5)
def b(t): d.add_paragraph(t, style="List Bullet")
def n(t): d.add_paragraph(t, style="List Number")
h("Hướng dẫn nộp Bài 7 cho European Journal of Radiology (Elsevier)")
d.add_paragraph(f"Tên bài: {TITLE}")
d.add_paragraph("Loại bài: Research Paper (Original research). Tạp chí: European Journal of Radiology (EJR), Elsevier. "
                "Giới hạn: ≤ 4.000 từ gồm tóm tắt và chú thích hình; tóm tắt ≤ 250 từ; ≤ 40 tài liệu tham khảo; Highlights 3–5 ý, mỗi ý ≤ 85 ký tự.")
h("1. Trước khi nộp (tác giả phải kiểm tra/điền)", 2)
b("Mở trang Guide for Authors của EJR trên ScienceDirect bằng trình duyệt và đối chiếu lại các mục chưa xác nhận được từ máy chủ: hình thức phản biện (single/double anonymized), số hình/bảng tối đa, cách tính số từ (bảng có tính hay không). Hiện tại: 3.991 từ nếu tính cả tiêu đề/chú thích bảng, 3.587 từ nếu không tính.")
b("Xác nhận vai trò CRediT của từng tác giả trên Title_page.docx (đang là đề xuất).")
b("Kiểm tra ORCID, email, địa chỉ, tác giả liên hệ (thầy Nguyễn Thanh Nghĩa).")
b("Chuyển kho mã GitHub nlst-kernel-pair-reproducibility sang công khai (public) đúng ngày nộp; kho không chứa ảnh, danh sách ID bệnh nhân hay trọng số mô hình.")
b("Nếu hệ thống yêu cầu đề xuất phản biện (suggested reviewers): chuẩn bị 3–5 chuyên gia độc lập (không cùng đơn vị, không đồng tác giả gần đây), có email cơ quan.")
b("Chuẩn bị file khai báo xung đột lợi ích bằng Elsevier Declaration Tool (xem bước 3).")
h("2. Danh sách file trong thư mục manuscript/out", 2)
for f in ["Cover_letter.docx – thư gửi Tổng biên tập", "Title_page.docx – trang tiêu đề có tên tác giả, CRediT, khai báo, tài trợ, đạo đức, dữ liệu",
          "Manuscript.docx – bản thảo ẩn danh (không tên tác giả), có đánh số dòng; hình nằm trong bài để phản biện dễ đọc",
          "Highlights.docx – 5 ý chính", "Figure_1.tif … Figure_4.tif (600 dpi, nén LZW) và Figure_1.eps … Figure_4.eps",
          "Supplementary.docx – tài liệu bổ sung (Methods S1–S8, Tables S1–S14)",
          "CLAIM_2024_checklist.docx và GRRAS_checklist.docx – bảng kiểm báo cáo",
          "Manuscript.pdf – chỉ để tự kiểm tra bố cục, KHÔNG tải lên"]:
    b(f)
h("3. Các bước trên hệ thống nộp bài của Elsevier (Editorial Manager)", 2)
for s in [
    "Vào trang EJR trên ScienceDirect → Guide for Authors → nút “Submit your article”; đăng nhập bằng tài khoản Elsevier (dùng email của tác giả liên hệ hoặc tác giả nộp).",
    "Chọn “Submit New Manuscript”. Article type: Research Paper.",
    "Nhập tiêu đề (đúng như trên), tóm tắt có cấu trúc (Purpose/Methods/Results/Conclusion; dán từ Manuscript.docx), từ khóa (5 từ khóa trong bài).",
    "Nhập tác giả theo thứ tự: Quang-Tuyen Lai; Thanh-Nghia Nguyen (corresponding author). Điền đơn vị, email, ORCID.",
    "Chọn phân loại (classification) phù hợp: Chest/Thoracic imaging; Artificial intelligence/Computer applications (chọn mục gần nhất mà hệ thống có).",
    "Funding: chọn “No funding” (đúng câu chuẩn Elsevier đã ghi trên Title_page).",
    "Competing interests: tạo file khai báo bằng Elsevier Declaration of Interest tool (đường link nằm trong Guide for Authors), chọn “The authors declare that they have no known competing financial interests…”, tải file .docx do công cụ tạo ra và upload với loại “Declaration of Interest Statement”.",
    "Generative AI: phần “Declaration of generative AI and AI-assisted technologies in the manuscript preparation process” đã có trong Manuscript.docx (trước tài liệu tham khảo) với câu chuẩn Elsevier; nếu hệ thống hỏi thêm, trả lời có sử dụng và dán lại câu này.",
    "Upload file theo thứ tự: Cover letter → Title page (with author details) → Manuscript (anonymized) → Highlights → Figure 1–4 (TIF; nếu hệ thống chỉ nhận một định dạng thì dùng TIF) → Supplementary material → Declaration of Interest Statement → Checklists (CLAIM 2024, GRRAS; loại “Supplementary material” hoặc “Other”).",
    "Data statement / Research data: chọn chia sẻ dữ liệu qua kho công khai; dán đường dẫn GitHub (đã public) và ghi dữ liệu ảnh là dữ liệu công khai NCI IDC và LUNA25 (Zenodo).",
    "Ethics: trả lời nghiên cứu dùng dữ liệu công khai đã khử định danh; không cần phê duyệt hội đồng đạo đức (đúng câu trong bài).",
    "Suggested reviewers (nếu bắt buộc): nhập danh sách đã chuẩn bị. Opposed reviewers: để trống nếu không có.",
    "Hệ thống tạo file PDF tổng hợp: mở và kiểm tra từng trang (hình, bảng, ký hiệu ≥, −, ±, chỉ số dưới F_CNN) trước khi bấm “Approve Submission”.",
    "Lưu email xác nhận và mã bản thảo (EJR-D-26-xxxxx) và báo lại để cập nhật hồ sơ.",
]:
    n(s)
h("4. Lưu ý", 2)
b("Thư gửi biên tập và bản thảo không nhắc tới bản thảo nào khác của nhóm.")
b("Không tải file Manuscript.pdf, không tải dữ liệu bệnh nhân hay trọng số mô hình.")
b("Nếu EJR yêu cầu bản thảo không ẩn danh: dùng Manuscript.docx và thêm trang tiêu đề ở đầu (nội dung Title_page.docx).")
b("Sau khi nộp: chuyển kho GitHub sang public (nếu chưa), và cập nhật tình trạng nộp.")
d.save(f"{OUT}/Huong_dan_nop_Bai7_EJR.docx")
print("written: CLAIM_2024_checklist.docx, GRRAS_checklist.docx, Huong_dan_nop_Bai7_EJR.docx")

"""Build the Project Nexus BCA project report in the prescribed Seshadripuram format.

Source of content: AI_Content_Code_Analyzer_Project_Report_Final.docx
Format rules: Seshadripuram Project format (1) (1).doc
Reference layout: CampusReport (1).pdf
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(r"E:\Projectmark43\project nexus")
SOURCE = ROOT / "AI_Content_Code_Analyzer_Project_Report_Final.docx"
SHOTS = ROOT / "report_screenshots" / "final"
OUT_DOCX = ROOT / "Project_Nexus_Project_Report.docx"

TITLE = "AI CONTENT & CODE ANALYZER"
SUBTITLE = "Transformation and Knowledge Verification System"
STUDENT = "DHANUSH S"
USN = "U18GH24S0005"
GUIDE = "Miss. SINCHANA"
DEPT = "Department of Computer Science, Seshadripuram College, Bengaluru-20"

# --------------------------------------------------------------------------
# Content selection from the existing report (block indices)
# --------------------------------------------------------------------------
MAIN_START, MAIN_END = 52, 565          # Chapters 1 to 9
APPENDIX_START, APPENDIX_END = 625, 717  # Appendix A and Appendix B
FIGURE_SHOTS = [
    "fig_1.png",  # landing
    "fig_2.png",  # authentication
    "fig_3.png",  # dashboard
    "fig_4.png",  # text analysis
    "fig_5.png",  # code analysis
    "fig_6.png",  # knowledge rewriter
    "fig_7.png",  # verification
    "fig_8.png",  # bug finder
    "fig_9.png",  # admin
    "fig_10.png",  # profile
    "fig_11.png",  # upload / history
]
FIGURE_URLS = [
    "http://127.0.0.1:5173/?tab=landing",
    "http://127.0.0.1:5173/?tab=auth",
    "http://127.0.0.1:5173/?tab=dashboard",
    "http://127.0.0.1:5173/?tab=text-analysis",
    "http://127.0.0.1:5173/?tab=code-analysis",
    "http://127.0.0.1:5173/?tab=rewriter",
    "http://127.0.0.1:5173/?tab=verification",
    "http://127.0.0.1:5173/?tab=bug-finder",
    "http://127.0.0.1:5173/?tab=admin",
    "http://127.0.0.1:5173/?tab=profile",
    "http://127.0.0.1:5173/?tab=pdf-upload",
]

# Concise formal captions for the report's tables. The source paragraphs are
# descriptive prose rather than captions, so they are normalised here.
TABLE_TITLES = {
    "Table 2.1": "Comparative Analysis of Existing and Proposed Systems",
    "Table 5.2": "Use Case Specification: Source Code AST Analysis",
    "Table 5.3": "Use Case Specification: Knowledge Verification Quiz",
    "Table 6.1": "RESTful API Endpoint Specifications",
    "Table 7.1": "Test Environment and Automation Setup",
}

MOJIBAKE = {
    "â€“": "–", "â€”": "—", "â€˜": "‘", "â€™": "’",
    "â€œ": "“", "â€\x9d": "”", "â€¦": "…", "Â": "",
    "ï¿½": "", "\x07": "", "\ufeff": "", "ï¿½": "",
}


def clean(text: str) -> str:
    for bad, good in MOJIBAKE.items():
        text = text.replace(bad, good)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def set_font(run, size=12, bold=False, italic=False, name="Times New Roman",
             color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), name)


def style_paragraph(p, *, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12,
                    bold=False, italic=False, spacing=1.5, before=0, after=3,
                    keep_next=False, keep_together=False, name="Times New Roman"):
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = spacing
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.keep_with_next = keep_next
    pf.keep_together = keep_together
    for r in p.runs:
        set_font(r, size=size, bold=bold, italic=italic, name=name)
    return p


def add_text(doc, text, **kwargs):
    p = doc.add_paragraph()
    p.add_run(text)
    return style_paragraph(p, **kwargs)


def add_page_field(p, size=9):
    """Insert a right aligned PAGE field (top-right page numbering)."""
    r = p.add_run()
    set_font(r, size=size)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r._r.addnext(fld)
    inner = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "18")
    rpr.append(sz)
    inner.append(rpr)
    t = OxmlElement("w:t")
    t.text = "1"
    inner.append(t)
    fld.append(inner)


def set_restart(section, start=1):
    sect_pr = section._sectPr
    pg = sect_pr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sect_pr.append(pg)
    pg.set(qn("w:start"), str(start))


def shade_cell(cell, fill="EDF1F7"):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=20, start=90, bottom=20, end=90):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    mar = tc_pr.first_child_found_in("w:tcMar")
    if mar is None:
        mar = OxmlElement("w:tcMar")
        tc_pr.append(mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = mar.find(qn("w:" + m))
        if node is None:
            node = OxmlElement("w:" + m)
            mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_fixed_widths(table, widths):
    """Force a fixed table layout so long captions do not compress columns."""
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for col, width in zip(table.columns, widths):
        col.width = Inches(width)
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            cell.width = Inches(width)


def add_paragraph_border(paragraph, edge="bottom", size=6, color="000000", space=2):
    """Add a thin horizontal rule above/below a header or footer paragraph."""
    p_pr = paragraph._p.get_or_add_pPr()
    borders = p_pr.first_child_found_in("w:pBdr")
    if borders is None:
        borders = OxmlElement("w:pBdr")
        p_pr.append(borders)
    line = OxmlElement(f"w:{edge}")
    line.set(qn("w:val"), "single")
    line.set(qn("w:sz"), str(size))
    line.set(qn("w:space"), str(space))
    line.set(qn("w:color"), color)
    borders.append(line)


def configure_document(doc):
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
    sec.left_margin, sec.right_margin = Inches(1.25), Inches(1.0)
    sec.top_margin, sec.bottom_margin = Inches(1.0), Inches(1.0)
    sec.header_distance, sec.footer_distance = Inches(0.5), Inches(0.5)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.space_after = Pt(3)


def add_vertical_space(doc, points=24):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(" ")
    set_font(r, size=points / 2)


def page_break(doc):
    p = doc.add_paragraph()
    p.add_run().add_break(WD_BREAK.PAGE)
    p.paragraph_format.space_after = Pt(0)


def classify(text: str) -> str:
    t = text.strip()
    if re.fullmatch(r"CHAPTER\s+\d+", t, re.I):
        return "chapter"
    if re.fullmatch(r"APPENDIX\s+[A-Z]", t, re.I):
        return "appendix"
    # Only treat numbered uppercase lines as headings; numbered prose such as
    # "3.1 (Lexical Tokenization ...)" is ordinary body text.
    if re.match(r"^\d+\.\d+\.\d+\s+[A-Z]", t):
        return "h3"
    if re.match(r"^\d+\.\d+\s+[A-Z]", t):
        return "h2"
    if re.match(r"^Figure\s+\d+\.\d+\s*[:.]", t, re.I):
        return "figcap"
    if re.match(r"^Table\s+\d+\.\d+", t, re.I):
        return "tabcap" if (":" in t[:20] or len(t) < 90) else "tableprose"
    if re.match(r"^Listing\s+\d+\.\d+\s*[:.]", t, re.I):
        return "listing"
    if re.match(r"^[A-Z][A-Z &/,()\-\d]{8,}$", t):
        return "upper"
    if t.startswith("Technical Commentary"):
        return "commentary"
    return "body"


def copy_table(doc, table, page_no: dict):
    nrows, ncols = len(table.rows), len(table.columns)
    is_code = nrows == 1 and ncols == 1 and len(table.cell(0, 0).text) > 200
    new = doc.add_table(rows=nrows, cols=ncols)
    new.alignment = WD_TABLE_ALIGNMENT.CENTER
    new.style = "Table Grid"
    new.autofit = True

    for i, row in enumerate(table.rows):
        for j, cell in enumerate(row.cells):
            dst = new.cell(i, j)
            dst.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(dst)
            if is_code:
                shade_cell(dst, "F1F5FA")
            elif i == 0:
                shade_cell(dst, "E3E8F0")
            lines = clean(cell.text).split("\n")
            dst.text = ""
            for k, line in enumerate(lines):
                p = dst.paragraphs[0] if k == 0 else dst.add_paragraph()
                p.add_run(line)
                style_paragraph(
                    p,
                    align=WD_ALIGN_PARAGRAPH.LEFT,
                    size=9 if is_code else 8.5,
                    bold=(i == 0 and not is_code),
                    spacing=1.0 if is_code else 1.15,
                    after=0,
                    name="Consolas" if is_code else "Times New Roman",
                )
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.line_spacing = 1.0
    set_font(spacer.add_run(" "), size=1)
    return is_code


def pre_scan(blocks):
    """Collect headings, figure captions and table captions for the front matter."""
    headings, figures, tables = [], [], []
    pending_chapter = None
    for idx in list(range(MAIN_START, MAIN_END)) + list(range(APPENDIX_START, APPENDIX_END)):
        b = blocks[idx]
        if not hasattr(b, "text"):
            continue
        txt = clean(b.text)
        if not txt:
            continue
        kind = classify(txt)
        if kind == "chapter":
            pending_chapter = txt
        elif kind == "appendix":
            pending_chapter = txt
        elif pending_chapter and re.fullmatch(r"[A-Z][A-Z &/,()\-\d]{3,}", txt):
            headings.append((0, f"{pending_chapter}: {txt}"))
            pending_chapter = None
        elif kind in ("h2", "h3"):
            headings.append((1 if kind == "h2" else 2, txt))
        elif kind == "figcap":
            figures.append(txt)
        elif kind in ("tabcap", "tableprose"):
            key = re.match(r"(Table\s+\d+\.\d+)", txt).group(1)
            title = TABLE_TITLES.get(key)
            if not title:
                title = txt.split(":", 1)[-1].strip() if ":" in txt[:20] else txt[len(key):].strip(" ,.-")
                title = title[:80]
            tables.append(f"{key}: {title}")
    return headings, figures, tables


def front_matter(doc, page_no=None):
    """Title pages, certificate, declaration, acknowledgement, abstract and lists."""
    page_no = page_no or {}

    # Outer title page
    add_vertical_space(doc, 42)
    for line, sz in ((TITLE, 20), (SUBTITLE, 15)):
        add_text(doc, line, align=WD_ALIGN_PARAGRAPH.CENTER, size=sz,
                 bold=True, spacing=1.0, after=10)
    add_vertical_space(doc, 24)
    for line in ("A project report submitted in partial fulfillment of the",
                 "requirements for the award of degree of",
                 "BACHELOR OF COMPUTER APPLICATIONS", "of",
                 "Dr. Manmohan Singh Bengaluru City University"):
        add_text(doc, line, align=WD_ALIGN_PARAGRAPH.CENTER,
                 size=13 if "BACHELOR" in line else 12,
                 bold="BACHELOR" in line, spacing=1.0, after=6)
    add_vertical_space(doc, 36)
    for line in ("By", STUDENT, f"(USN: {USN})"):
        add_text(doc, line, align=WD_ALIGN_PARAGRAPH.CENTER, size=13,
                 bold=True, spacing=1.0, after=6)
    add_vertical_space(doc, 24)
    for line in ("Under the Guidance of", GUIDE, "Assistant Professor"):
        add_text(doc, line, align=WD_ALIGN_PARAGRAPH.CENTER, size=12,
                 bold=True, spacing=1.0, after=6)
    add_vertical_space(doc, 36)
    for line in ("SESHADRIPURAM COLLEGE", "27, Nagappa Street, Seshadripuram,",
                 "Bengaluru-560 020", "Affiliated to Dr. Manmohan Singh Bengaluru City University",
                 "ISO 9001:2015 Certified | NAAC Grade: A++",
                 "Website: www.spmcollege.ac.in", "2026-27"):
        add_text(doc, line, align=WD_ALIGN_PARAGRAPH.CENTER, size=11,
                 bold=line in ("SESHADRIPURAM COLLEGE", "2026-27"),
                 spacing=1.0, after=4)

    # Inner title page
    page_break(doc)
    add_vertical_space(doc, 36)
    for line, sz in ((TITLE, 19), (SUBTITLE, 14)):
        add_text(doc, line, align=WD_ALIGN_PARAGRAPH.CENTER, size=sz,
                 bold=True, spacing=1.0, after=10)
    add_vertical_space(doc, 24)
    add_text(doc, "A project report submitted in partial fulfillment of the requirements\n"
                  "for the award of degree of\nBACHELOR OF COMPUTER APPLICATIONS\nof\n"
                  "Dr. Manmohan Singh Bengaluru City University",
             align=WD_ALIGN_PARAGRAPH.CENTER, size=12, spacing=1.0, after=10)
    add_vertical_space(doc, 30)
    add_text(doc, f"By\n{STUDENT}\n(USN: {USN})", align=WD_ALIGN_PARAGRAPH.CENTER,
             size=13, bold=True, spacing=1.0, after=10)
    add_text(doc, f"Under the Guidance of\n{GUIDE}\nAssistant Professor",
             align=WD_ALIGN_PARAGRAPH.CENTER, size=12, bold=True, spacing=1.0, after=10)
    add_vertical_space(doc, 30)
    add_text(doc, "SESHADRIPURAM COLLEGE\n27, Nagappa Street, Seshadripuram, Bengaluru-560 020\n"
                  "Affiliated to Dr. Manmohan Singh Bengaluru City University\n"
                  "ISO 9001:2015 Certified | NAAC Grade: A++\nWebsite: www.spmcollege.ac.in\n2026-27",
             align=WD_ALIGN_PARAGRAPH.CENTER, size=11, spacing=1.0, after=4)

    # Certificate
    page_break(doc)
    add_text(doc, "SESHADRIPURAM COLLEGE\n27, Nagappa Street, Seshadripuram, Bengaluru-560 020\n"
                  "Affiliated to Dr. Manmohan Singh Bengaluru City University\n"
                  "ISO 9001:2015 Certified | NAAC Grade: A++\nWebsite: www.spmcollege.ac.in",
             align=WD_ALIGN_PARAGRAPH.CENTER, size=11, bold=True, spacing=1.0, after=6)
    add_vertical_space(doc, 24)
    add_text(doc, "CERTIFICATE", align=WD_ALIGN_PARAGRAPH.CENTER, size=16,
             bold=True, spacing=1.0, after=18)
    add_text(doc, f"This is to certify that {STUDENT} bearing USN: {USN} has successfully "
                  f"completed his final semester BCA project work entitled "
                  f"“{TITLE}: {SUBTITLE}” in partial fulfillment of the requirements for "
                  "the award of Bachelor of Computer Applications degree by Dr. Manmohan "
                  "Singh Bengaluru City University during the academic year 2026-27. "
                  "It is certified that all corrections and suggestions indicated during "
                  "internal assessments have been incorporated into this report under "
                  "our supervision.",
             spacing=1.5, after=24)
    add_text(doc, "Signature of Internal Guide\t\t\t\tSignature of HOD\n"
                  f"{GUIDE}\t\t\t\tProf. Rajeswari V\n"
                  "Assistant Professor\t\t\t\tHead of Department",
             align=WD_ALIGN_PARAGRAPH.LEFT, size=11, spacing=1.0, after=24)
    add_text(doc, "External Examiner: ....................................\t\t"
                  "Internal Examiner: ....................................",
             align=WD_ALIGN_PARAGRAPH.LEFT, size=11, spacing=1.0)

    # Declaration
    page_break(doc)
    add_text(doc, "DECLARATION", align=WD_ALIGN_PARAGRAPH.CENTER, size=16,
             bold=True, spacing=1.0, after=24)
    add_text(doc, f"I, {STUDENT}, student of 6th semester BCA, Seshadripuram College, "
                  f"bearing USN {USN}, hereby declare that the project entitled "
                  f"“{TITLE}: {SUBTITLE}” has been carried out by me under the "
                  f"guidance and supervision of {GUIDE}, Assistant Professor, Department "
                  "of Computer Science, Seshadripuram College. This project report is "
                  "submitted in partial fulfillment of the requirements for the award "
                  "of Bachelor of Computer Applications (BCA) degree by Dr. Manmohan "
                  "Singh Bengaluru City University during the academic year 2026-27. "
                  "I further declare that this report has not been submitted previously "
                  "to any other university, institute, or board for the award of any "
                  "degree, diploma, fellowship, or certificate.")
    add_vertical_space(doc, 30)
    add_text(doc, f"Date: ........................\t\tPlace: Bengaluru\n\n"
                  f"Name: {STUDENT}\nUSN: {USN}\nSignature: ....................................",
             align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.2)

    # Acknowledgement
    page_break(doc)
    add_text(doc, "ACKNOWLEDGEMENT", align=WD_ALIGN_PARAGRAPH.CENTER, size=16,
             bold=True, spacing=1.0, after=24)
    for para in (
        "I take this humble opportunity to first express my heartfelt gratitude to the "
        "Almighty God for bestowing upon me the strength, wisdom, good health and "
        "perseverance to successfully conceptualize, design, implement and document "
        "this major BCA project work.",
        "I wish to express my deepest and most sincere gratitude to my beloved parents "
        "and family members for their constant emotional support, unconditional love, "
        "moral encouragement and selfless sacrifices throughout my academic career.",
        "I express my sincere gratitude to Maj Dr. Anandappa I, Principal, "
        "Seshadripuram College, Bengaluru, for providing state-of-the-art infrastructural "
        "facilities, modern computing laboratories and an inspiring educational environment.",
        "I express my profound gratitude to Prof. Rajeswari V, Head of the Department of "
        "Computer Science, for her benevolent support, visionary administrative "
        "leadership, insightful suggestions and continuous encouragement.",
        "I place on record my heartfelt gratitude and sincere respect to my project "
        f"guide, {GUIDE}, Assistant Professor, Department of Computer Science, for her "
        "expert guidance, technical suggestions, meticulous scrutiny and constructive "
        "criticism throughout the design, development and report compilation phases.",
        "Lastly, I extend my warm thanks to all teaching faculty members and non-teaching "
        "staff of the Department of Computer Science, and to my friends and classmates, "
        "for their generous assistance, healthy discussions and timely cooperation.",
    ):
        add_text(doc, para)
    add_vertical_space(doc, 18)
    add_text(doc, f"{STUDENT}\n(USN: {USN})\n6th Semester BCA\nSeshadripuram College, Bengaluru",
             align=WD_ALIGN_PARAGRAPH.RIGHT, spacing=1.0)

    # Abstract (150-350 words, 12 point)
    page_break(doc)
    add_vertical_space(doc, 50)
    add_text(doc, "ABSTRACT", align=WD_ALIGN_PARAGRAPH.CENTER, size=12,
             bold=True, spacing=1.0, after=24)
    abstract = (
        "The rapid adoption of generative artificial intelligence has made it possible "
        "for students and developers to produce essays, reports and source code within "
        "seconds. This convenience creates a serious verification problem: submitted "
        "material may look polished while the author has little understanding of the "
        "ideas, algorithms or security implications it contains. Existing tools address "
        "only part of the problem. Text platforms check grammar or similarity, while "
        "static code linters report style and defect warnings; neither verifies whether "
        "the user understands the submitted artefact. Project Nexus is an integrated "
        "web platform that closes this gap by combining content analysis, source-code "
        "analysis, transformation, re-analysis, comparison and knowledge verification "
        "in one workflow. The front end is a React 18 single-page application built with "
        "Vite and Tailwind CSS; the back end is an asynchronous Python/FastAPI service "
        "with Pydantic validation, JWT authentication, Bcrypt hashing and role-based "
        "access control; and MongoDB Atlas persists users, analyses, transformations, "
        "quizzes, attempts, reports and audit logs. The text engine measures readability, "
        "sentence variation, repetition and lexical diversity, while the code engine "
        "parses abstract syntax trees to compute cyclomatic complexity, structural "
        "metrics and static bug patterns. An AI-assisted transformation stage rewrites "
        "content and refactors code, and a verification engine generates questions and "
        "coding challenges from the user's own submission. Experimental AI-likelihood "
        "scores are presented as indicators, never as proof of authorship. The result "
        "is a practical academic tool that encourages responsible AI use and measures "
        "genuine understanding."
    )
    add_text(doc, abstract, size=12, spacing=1.5)
    add_vertical_space(doc, 40)

    # Table of contents
    page_break(doc)
    add_text(doc, "TABLE OF CONTENTS", align=WD_ALIGN_PARAGRAPH.CENTER, size=14,
             bold=True, spacing=1.0, after=18)
    toc_table = doc.add_table(rows=1, cols=3)
    toc_table.style = "Table Grid"
    set_fixed_widths(toc_table, (0.55, 4.67, 0.80))
    hdr = toc_table.rows[0]
    for cell, label in zip(hdr.cells, ("Sl. No.", "Title", "Page No.")):
        cell.text = label
        shade_cell(cell, "E3E8F0")
        for p in cell.paragraphs:
            style_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, size=10,
                            bold=True, spacing=1.0, after=0)
    entries = [e for e in globals().get("TOC_ENTRIES", []) if e[0] <= 1]
    for idx, (level, title) in enumerate(entries, 1):
        row = toc_table.add_row()
        row.height = Pt(12)
        row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        cells = row.cells
        short = title if len(title) <= 72 else title[:71].rstrip() + "…"
        cells[0].text = str(idx)
        cells[1].text = short
        cells[2].text = str(page_no.get(title, ""))
        for j, cell in enumerate(cells):
            set_cell_margins(cell, top=0, start=50, bottom=0, end=50)
            for p in cell.paragraphs:
                style_paragraph(
                    p,
                    align=WD_ALIGN_PARAGRAPH.CENTER if j != 1 else WD_ALIGN_PARAGRAPH.LEFT,
                    size=8.5,
                    bold=(level == 0),
                    spacing=1.0,
                    after=0,
                )
    set_fixed_widths(toc_table, (0.55, 4.67, 0.80))

    # List of figures
    page_break(doc)
    add_text(doc, "LIST OF FIGURES", align=WD_ALIGN_PARAGRAPH.CENTER, size=14,
             bold=True, spacing=1.0, after=18)
    _caption_table(doc, "Figure No.", globals().get("FIG_ENTRIES", []), page_no)

    # List of tables
    page_break(doc)
    add_text(doc, "LIST OF TABLES", align=WD_ALIGN_PARAGRAPH.CENTER, size=14,
             bold=True, spacing=1.0, after=18)
    _caption_table(doc, "Table No.", globals().get("TAB_ENTRIES", []), page_no)
    page_break(doc)


def _caption_table(doc, first_header, entries, page_no):
    tbl = doc.add_table(rows=1, cols=3)
    tbl.style = "Table Grid"
    set_fixed_widths(tbl, (0.95, 4.37, 0.70))
    for cell, label in zip(tbl.rows[0].cells, (first_header, "Title", "Page No.")):
        cell.text = label
        shade_cell(cell, "E3E8F0")
        for p in cell.paragraphs:
            style_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, size=10,
                            bold=True, spacing=1.0, after=0)
    for caption in entries:
        key = caption.split(":")[0].strip()
        row = tbl.add_row()
        row.height = Pt(12)
        row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        cells = row.cells
        title = caption.split(":", 1)[-1].strip()
        cells[0].text = key.replace("Figure ", "Fig. ").replace("Table ", "")
        cells[1].text = title if len(title) <= 68 else title[:67].rstrip() + "…"
        cells[2].text = str(page_no.get(key, ""))
        for j, cell in enumerate(cells):
            set_cell_margins(cell, top=0, start=50, bottom=0, end=50)
            for p in cell.paragraphs:
                style_paragraph(p,
                                align=WD_ALIGN_PARAGRAPH.CENTER if j != 1 else WD_ALIGN_PARAGRAPH.LEFT,
                                size=9, spacing=1.0, after=0)
    set_fixed_widths(tbl, (0.95, 4.37, 0.70))


def build(page_no=None):
    page_no = page_no or {}
    src = Document(SOURCE)
    blocks = list(src.iter_inner_content())
    headings, figures, tables = pre_scan(blocks)
    globals()["TOC_ENTRIES"] = headings
    globals()["FIG_ENTRIES"] = figures
    globals()["TAB_ENTRIES"] = tables

    doc = Document()
    configure_document(doc)
    front_matter(doc, page_no)

    # Main body section - page numbering restarts at 1
    main = doc.add_section(WD_SECTION.NEW_PAGE)
    main.page_width, main.page_height = Inches(8.27), Inches(11.69)
    main.left_margin, main.right_margin = Inches(1.25), Inches(1.0)
    main.top_margin, main.bottom_margin = Inches(1.0), Inches(1.0)
    main.header_distance, main.footer_distance = Inches(0.5), Inches(0.5)
    set_restart(main, 1)
    main.header.is_linked_to_previous = False
    hp = main.header.paragraphs[0]
    # The built-in Header style carries a centred tab stop; use Normal so the
    # explicit right-aligned tab stop below is the first one Word honours.
    hp.style = doc.styles["Normal"]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hp.paragraph_format.space_after = Pt(0)
    hp.paragraph_format.tab_stops.add_tab_stop(Inches(6.02), WD_TAB_ALIGNMENT.RIGHT)
    r = hp.add_run(TITLE + "\t")
    set_font(r, size=9, bold=True)
    add_page_field(hp, size=9)
    add_paragraph_border(hp, "bottom")

    main.footer.is_linked_to_previous = False
    fp = main.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run(DEPT)
    set_font(r, size=9)
    add_paragraph_border(fp, "top")

    idxs = list(range(MAIN_START, MAIN_END)) + list(range(APPENDIX_START, APPENDIX_END))
    fig_no = 0
    pending_chapter = None
    first_heading_written = False

    for idx in idxs:
        b = blocks[idx]
        # Images in chapter 6 are replaced with fresh dark-mode captures
        if hasattr(b, "text") and b._p.xpath(".//w:drawing"):
            if fig_no < len(FIGURE_SHOTS):
                pic = SHOTS / FIGURE_SHOTS[fig_no]
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.keep_with_next = True
                p.add_run().add_picture(str(pic), width=Inches(5.3))
                url = FIGURE_URLS[fig_no]
                up = doc.add_paragraph()
                up.add_run(f"URL: {url}")
                style_paragraph(up, align=WD_ALIGN_PARAGRAPH.CENTER,
                                size=9, italic=True, spacing=1.0,
                                after=6, keep_next=True)
                fig_no += 1
            continue

        if hasattr(b, "text"):
            txt = clean(b.text)
            kind = classify(txt)
            if not txt:
                continue

            if kind == "chapter":
                if txt.strip().upper() != "CHAPTER 1":
                    page_break(doc)
                p = doc.add_paragraph()
                p.add_run(txt)
                style_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, size=16,
                                bold=True, spacing=1.0, before=0, after=12,
                                keep_next=True)
                pending_chapter = txt
                continue
            if kind == "appendix":
                page_break(doc)
                p = doc.add_paragraph()
                p.add_run(txt)
                style_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, size=16,
                                bold=True, spacing=1.0, before=0, after=12,
                                keep_next=True)
                pending_chapter = txt
                continue
            if pending_chapter and re.fullmatch(r"[A-Z][A-Z &/,()\-\d]{3,}", txt):
                p = doc.add_paragraph()
                p.add_run(txt)
                style_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, size=16,
                                bold=True, spacing=1.0, after=12, keep_next=True)
                pending_chapter = None
                first_heading_written = True
                continue
            if kind == "h2":
                p = doc.add_paragraph()
                p.add_run(txt)
                style_paragraph(p, align=WD_ALIGN_PARAGRAPH.LEFT, size=14,
                                bold=True, spacing=1.0, before=8, after=4,
                                keep_next=True)
                continue
            if kind == "h3":
                p = doc.add_paragraph()
                p.add_run(txt)
                style_paragraph(p, align=WD_ALIGN_PARAGRAPH.LEFT, size=12,
                                bold=True, spacing=1.0, before=8, after=3,
                                keep_next=True)
                continue
            if kind == "figcap":
                p = doc.add_paragraph()
                p.add_run(txt)
                style_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, size=9,
                                bold=True, spacing=1.0, before=0, after=3,
                                keep_next=True)
                continue
            if kind == "tableprose":
                key = re.match(r"(Table\s+\d+\.\d+)", txt).group(1)
                title = TABLE_TITLES.get(key)
                if not title:
                    title = txt[len(key):].strip(" ,.-")[:70]
                p = doc.add_paragraph()
                p.add_run(f"{key}: {title}")
                style_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, size=9,
                                bold=True, spacing=1.0, before=6, after=2,
                                keep_next=True)
                continue
            if kind == "tabcap":
                p = doc.add_paragraph()
                p.add_run(txt)
                style_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, size=9,
                                bold=True, spacing=1.0, before=6, after=2,
                                keep_next=True)
                continue
            if kind == "listing":
                p = doc.add_paragraph()
                p.add_run(txt)
                style_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, size=9,
                                bold=True, spacing=1.0, before=6, after=2,
                                keep_next=True)
                continue
            if kind == "upper":
                p = doc.add_paragraph()
                p.add_run(txt)
                style_paragraph(p, align=WD_ALIGN_PARAGRAPH.LEFT, size=12,
                                bold=True, spacing=1.0, before=6, after=3,
                                keep_next=True)
                continue
            if kind == "commentary":
                add_text(doc, txt, size=11, spacing=1.3, after=4)
                continue
            if b.style.name.startswith("List") or txt.startswith("•"):
                p = doc.add_paragraph(style="List Bullet")
                p.add_run(txt.lstrip("• "))
                style_paragraph(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12,
                                spacing=1.5, after=1)
                continue
            add_text(doc, txt, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12,
                     spacing=1.5, after=1)
        else:
            copy_table(doc, b, page_no)

    doc.save(OUT_DOCX)
    print(f"Saved {OUT_DOCX} | headings={len(headings)} figures={len(figures)} tables={len(tables)} images={fig_no}")


if __name__ == "__main__":
    import json
    import sys
    numbers = {}
    if len(sys.argv) > 1:
        numbers = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    build(numbers)

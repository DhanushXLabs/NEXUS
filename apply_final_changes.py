from docx import Document
from docx.shared import Cm, Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import re, os, shutil

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
backup = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT_backup.docx"
if not os.path.exists(backup):
    shutil.copy2(path, backup)
    print("backup created:", backup)

doc = Document(path)

def is_heading(t):
    return bool(re.match(
        r"^(CHAPTER\s+\d+|APPENDIX\s+[A-Z]\b|ABSTRACT\b|ACKNOWLEDGEMENT\b|DECLARATION\b|CERTIFICATE\b|"
        r"TABLE OF CONTENTS\b|LIST OF FIGURES\b|LIST OF TABLES\b|REFERENCES\b|"
        r"\d+\.\d+(\.\d+)*\s+[A-Z]|[A-Z]\.\d+\s+[A-Z])", t))

# ---------- 1. RIGHT MARGIN = 1.25 cm ----------
for s in doc.sections:
    s.right_margin = Cm(1.25)
print("right margin set to 1.25 cm")

# ---------- 2. REMOVE CHAPTER CONCLUSION SECTIONS ----------
def effective_size(p):
    sizes = [r.font.size.pt for r in p.runs if r.text.strip() and r.font.size]
    if sizes:
        return max(sizes)
    return doc.styles['Normal'].font.size.pt

to_remove = []
paras = list(doc.paragraphs)
for i, p in enumerate(paras):
    t = p.text.strip()
    # Only chapter conclusion sections (e.g., 2.7 CHAPTER CONCLUSION, 7.6 TESTING CONCLUSION)
    if re.match(r"^\d+\.\d+\s+.*CONCLUSION", t, re.I) and len(t) < 160:
        j = i
        while j < len(paras):
            t2 = paras[j].text.strip()
            if j > i and is_heading(t2) and len(t2) < 160:
                break
            to_remove.append(paras[j])
            j += 1
        print(f"removing section: {t} ({j-i} paragraphs incl. content)")

for p in to_remove:
    p._element.getparent().remove(p._element)
print("removed conclusion paragraphs:", len(to_remove))

# ---------- 3. ALL HEADINGS ON ONE LINE ----------
def set_nowrap(p):
    pPr = p._p.get_or_add_pPr()
    el = pPr.find(qn('w:noWrap'))
    if el is None:
        el = OxmlElement('w:noWrap')
        pPr.append(el)

heading_count = 0
shrunk = 0
for p in doc.paragraphs:
    t = p.text.strip()
    if not t or not is_heading(t) or len(t) >= 160:
        continue
    set_nowrap(p)
    pf = p.paragraph_format
    pf.keep_together = True
    pf.keep_with_next = True
    size = effective_size(p)
    # Make long headings fit on one line within the reduced right margin
    if len(t) > 72 and size > 10:
        for r in p.runs:
            if r.text.strip():
                r.font.size = Pt(10)
        shrunk += 1
    elif len(t) > 60 and size > 11:
        for r in p.runs:
            if r.text.strip():
                r.font.size = Pt(11)
        shrunk += 1
    heading_count += 1

print("headings set to single line:", heading_count, "| shrunk long headings:", shrunk)

doc.save(path)
print("saved:", path)

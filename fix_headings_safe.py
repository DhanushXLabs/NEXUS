from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from PIL import ImageFont
import re, os

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
doc = Document(path)

# 1) Remove the invalid noWrap elements that Word rejects
removed = 0
for p in doc.paragraphs:
    pPr = p._p.find(qn('w:pPr'))
    if pPr is not None:
        for el in pPr.findall(qn('w:noWrap')):
            pPr.remove(el)
            removed += 1
print("removed invalid noWrap:", removed)

# 2) Fit headings on one line by sizing font to measured text width
def is_heading(t):
    return bool(re.match(
        r"^(CHAPTER\s+\d+|APPENDIX\s+[A-Z]\b|ABSTRACT\b|ACKNOWLEDGEMENT\b|DECLARATION\b|CERTIFICATE\b|"
        r"TABLE OF CONTENTS\b|LIST OF FIGURES\b|LIST OF TABLES\b|REFERENCES\b|"
        r"\d+\.\d+(\.\d+)*\s+[A-Z]|[A-Z]\.\d+\s+[A-Z])", t))

def load_font(pt):
    for name in ['timesbd.ttf','times.ttf','ARIALBD.TTF']:
        try:
            return ImageFont.truetype(os.path.join('C:/Windows/Fonts', name), int(pt*4))
        except Exception:
            pass
    return None

# usable width in points: page width - left - right margins, minus safety margin
usable_pt = (21.01 - 3.17 - 1.25) / 2.54 * 72 - 12
print("usable width (pt):", round(usable_pt,1))

def text_width_pt(text, pt):
    f = load_font(pt)
    if f is None:
        return len(text) * pt * 0.6
    # font loaded at pt*4 px, measure then divide by 4
    return f.getlength(text) / 4

def current_size(p):
    sizes = [r.font.size.pt for r in p.runs if r.text.strip() and r.font.size]
    if sizes:
        return max(sizes)
    return doc.styles['Normal'].font.size.pt or 12

fixed = 0
for p in doc.paragraphs:
    t = p.text.strip()
    if not t or not is_heading(t) or len(t) >= 160:
        continue
    size = current_size(p)
    # shrink until it fits on one line (min 9 pt)
    while size > 9 and text_width_pt(t, size) > usable_pt:
        size -= 0.5
    if size < current_size(p):
        for r in p.runs:
            if r.text.strip():
                r.font.size = Pt(size)
        fixed += 1
    p.paragraph_format.keep_together = True
    p.paragraph_format.keep_with_next = True

print("headings resized to fit one line:", fixed)
doc.save(path)
print("saved")

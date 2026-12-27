from docx import Document
from docx.shared import Pt
from PIL import ImageFont
import re, os

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
doc = Document(path)

def is_heading(t):
    return bool(re.match(
        r"^(CHAPTER\s+\d+|APPENDIX\s+[A-Z]\b|ABSTRACT\b|ACKNOWLEDGEMENT\b|DECLARATION\b|CERTIFICATE\b|"
        r"TABLE OF CONTENTS\b|LIST OF FIGURES\b|LIST OF TABLES\b|REFERENCES\b|"
        r"\d+\.\d+(\.\d+)*\s+[A-Z]|[A-Z]\.\d+\s+[A-Z])", t))

def load_font(pt):
    for name in ['timesbd.ttf', 'times.ttf']:
        try:
            return ImageFont.truetype(os.path.join('C:/Windows/Fonts', name), int(pt * 4))
        except Exception:
            pass
    return None

usable_pt = (21.01 - 3.17 - 1.25) / 2.54 * 72 - 12

def width(text, pt):
    f = load_font(pt)
    return f.getlength(text) / 4 if f else len(text) * pt * 0.6

changed = 0
kept = 0
for p in doc.paragraphs:
    t = p.text.strip()
    if not t or not is_heading(t) or len(t) >= 160:
        continue
    runs = [r for r in p.runs if r.text.strip()]
    if not runs:
        continue
    sizes = [r.font.size.pt for r in runs if r.font.size]
    cur = max(sizes) if sizes else 12.0
    new = cur + 1
    # keep on one line: do not exceed usable width
    if width(t, new) > usable_pt:
        kept += 1
        continue
    for r in runs:
        r.font.size = Pt(new)
    changed += 1

print('headings increased by 1pt:', changed, '| kept (would wrap):', kept)
doc.save(path)
print('saved')

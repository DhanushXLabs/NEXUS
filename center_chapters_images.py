from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import re

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
doc = Document(path)
pars = list(doc.paragraphs)

# 1) Center chapter number and chapter name lines
chapter_lines = 0
for i, p in enumerate(pars):
    t = p.text.strip()
    if re.match(r'^CHAPTER\s+\d+', t) or re.match(r'^APPENDIX\s+[A-Z]', t):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        chapter_lines += 1
        # following line is the chapter name (short, non-heading-like title)
        if i + 1 < len(pars):
            nxt = pars[i + 1].text.strip()
            if nxt and len(nxt) < 80 and not re.match(r'^\d+\.\d+', nxt) and not re.match(r'^Figure|^Table', nxt):
                pars[i + 1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                chapter_lines += 1
print('centered chapter title lines:', chapter_lines)

# 2) Center all paragraphs containing images
img_count = 0
for p in doc.paragraphs:
    if p._element.xpath('.//pic:pic') or p._element.xpath('.//a:blip'):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        img_count += 1
print('centered image paragraphs:', img_count)

# 3) Center figure/table captions
cap_count = 0
for p in doc.paragraphs:
    t = p.text.strip()
    if re.match(r'^(Figure|Table)\s+\d+\.\d+', t):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_count += 1
print('centered captions:', cap_count)

doc.save(path)
print('saved')

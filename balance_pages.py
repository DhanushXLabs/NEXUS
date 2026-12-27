from docx import Document
from docx.oxml.ns import qn
import re

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
doc = Document(path)

# 1) Ensure every chapter / appendix starts on a new page
chapters = 0
for p in doc.paragraphs:
    t = p.text.strip()
    if re.match(r'^(CHAPTER\s+\d+|APPENDIX\s+[A-Z]\b)', t):
        p.paragraph_format.page_break_before = True
        p.paragraph_format.keep_with_next = True
        chapters += 1
print('chapters/appendices set to start on new page:', chapters)

# 2) Remove empty spacer paragraphs (keep the first two on the title page)
removed = 0
for i, p in enumerate(list(doc.paragraphs)):
    if i < 2:
        continue
    if p.text.strip():
        continue
    if p._element.xpath('.//pic:pic') or p._element.xpath('.//a:blip'):
        continue
    if p._element.xpath('.//w:br[@w:type="page"]'):
        continue
    # keep a few empty lines in the front matter between TOC sections? no - remove for balance
    p._element.getparent().remove(p._element)
    removed += 1
print('removed empty spacer paragraphs:', removed)

# 3) Widow/orphan control on Normal style and all headings to avoid stranded lines
doc.styles['Normal'].paragraph_format.widow_control = True
for p in doc.paragraphs:
    t = p.text.strip()
    if re.match(r'^(\d+\.\d+|[A-Z]\.\d+|CHAPTER|APPENDIX)', t):
        p.paragraph_format.widow_control = True
        p.paragraph_format.keep_with_next = True
print('widow/orphan control enabled')

doc.save(path)
print('saved')

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import re

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
doc = Document(path)
pars = list(doc.paragraphs)

# locate chapter 8 and the next chapter
start = next(i for i, p in enumerate(pars) if re.match(r'^CHAPTER\s+8\b', p.text.strip()))
end = next(i for i in range(start + 1, len(pars)) if re.match(r'^CHAPTER\s+9\b|^APPENDIX', pars[i].text.strip()))

# Title lines to keep: CHAPTER 8 and CONCLUSION
title_idx = []
for i in range(start, end):
    t = pars[i].text.strip()
    if re.match(r'^CHAPTER\s+8\b', t) or t.upper() == 'CONCLUSION':
        title_idx.append(i)

# Content paragraphs to merge (everything else non-empty)
content = []
for i in range(start, end):
    if i in title_idx:
        continue
    t = pars[i].text.strip()
    if t:
        content.append(t)

merged = ' '.join(content)
# collapse accidental double spaces
merged = re.sub(r'\s{2,}', ' ', merged).strip()
print('merging', len(content), 'paragraphs into one; chars =', len(merged))

# Keep the last title paragraph as anchor; remove all content paragraphs
anchor = pars[title_idx[-1]]
to_remove = [pars[i] for i in range(start, end) if i not in title_idx]
for p in to_remove:
    p._element.getparent().remove(p._element)

# Create a single paragraph with all content, inserted after the title
new_p = doc.add_paragraph()
new_p.style = doc.styles['Normal']
new_p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
run = new_p.add_run(merged)
run.font.name = 'Times New Roman'
run.font.size = Pt(12)
anchor._element.addnext(new_p._element)

doc.save(path)
print('saved')

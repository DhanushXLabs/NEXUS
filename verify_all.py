from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import re

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
doc = Document(path)
ok = True
def check(label, cond, detail=''):
    global ok
    if not cond: ok = False
    print(('[OK] ' if cond else '[FAIL] ') + label + (' | ' + detail if detail else ''))

# margins
s = doc.sections[0]
check('Left margin 3.17cm binding', abs(s.left_margin.cm-3.17)<0.02, f'{s.left_margin.cm:.2f}')
check('Right margin 1.25cm', abs(s.right_margin.cm-1.25)<0.02, f'{s.right_margin.cm:.2f}')

# Normal style alignment
check('Normal style LEFT (no justify drift)', doc.styles['Normal'].paragraph_format.alignment == WD_ALIGN_PARAGRAPH.LEFT,
      str(doc.styles['Normal'].paragraph_format.alignment))

# chapter titles centered + no space between number/name
chapters = 0
for i,p in enumerate(doc.paragraphs):
    t=p.text.strip()
    if re.match(r'^(CHAPTER\s+\d+|APPENDIX\s+[A-Z])',t):
        chapters += 1
        nxt=doc.paragraphs[i+1]
        if p.alignment != WD_ALIGN_PARAGRAPH.CENTER or nxt.alignment != WD_ALIGN_PARAGRAPH.CENTER:
            check(f'centered: {t}', False)
        if (p.paragraph_format.space_after and p.paragraph_format.space_after.pt>0) or \
           (nxt.paragraph_format.space_before and nxt.paragraph_format.space_before.pt>0):
            check(f'no gap: {t}', False)
check(f'All {chapters} chapter/appendix titles centered & tight', True)

# images centered
imgs=[p for p in doc.paragraphs if p._element.xpath('.//pic:pic')]
check('All images centered', all(p.alignment==WD_ALIGN_PARAGRAPH.CENTER for p in imgs), f'{len(imgs)} images')

# captions centered
caps=[p for p in doc.paragraphs if re.match(r'^(Figure|Table)\s+\d+\.\d+',p.text.strip())]
check('All captions centered', all(p.alignment==WD_ALIGN_PARAGRAPH.CENTER for p in caps), f'{len(caps)} captions')

# footer
foot=' '.join(p.text for s in doc.sections for p in s.footer.paragraphs)
check('Footer text correct', 'Department of Computer Science' in foot and 'Seshadripuram' not in foot, foot[:80])

# removed sections
alltext='\n'.join(p.text for p in doc.paragraphs)
for sec in ['1.8 ORGANIZATION OF THE REPORT','6.5 IMPLEMENTATION SUMMARY','B.12 USER MANUAL CONCLUSION',
            '2.7 CHAPTER CONCLUSION','5.9 CHAPTER CONCLUSION','7.6 TESTING CONCLUSION']:
    check('removed: '+sec, sec.lower() not in alltext.lower())

# chapter 8 single paragraph
s8=next(i for i,p in enumerate(doc.paragraphs) if re.match(r'^CHAPTER\s+8\b',p.text.strip()))
e8=next(i for i in range(s8+1,len(doc.paragraphs)) if re.match(r'^CHAPTER\s+9|^APPENDIX',doc.paragraphs[i].text.strip()))
body=[p.text.strip() for p in doc.paragraphs[s8+2:e8] if p.text.strip()]
check('Chapter 8 single paragraph', len(body)==1, f'body paragraphs={len(body)}')

# TOC / LOT
toc=doc.tables[0]; lot=doc.tables[2]
check('TOC columns per reference', [c.text.strip() for c in toc.rows[0].cells]==['Chapter','Title','Page No.'])
check('TOC has entries', len(toc.rows)>50, f'{len(toc.rows)} rows')
check('LOT columns per reference', [c.text.strip() for c in lot.rows[0].cells]==['Table No.','Title','Page No.'])
check('TOC font 10pt', all(r.font.size and r.font.size.pt==10 for row in toc.rows for c in row.cells for p in c.paragraphs for r in p.runs if r.text.strip()))

# heading sizes increased
sizes=set()
for p in doc.paragraphs:
    t=p.text.strip()
    if re.match(r'^CHAPTER\s+\d+',t):
        sizes.add(max([r.font.size.pt for r in p.runs if r.text.strip() and r.font.size] or [0]))
check('Chapter headings 17pt', sizes=={17}, str(sizes))

# tables tightened
t=doc.tables[3]
check('Table cell margins set', t._tbl.find(qn('w:tblPr')).find(qn('w:tblCellMar')) is not None)

# updateStyles disabled
us=doc.settings.element.find(qn('w:updateStyles'))
check('No auto style update', us is None or us.get(qn('w:val')) in ('0','false'), str(us is not None))

print('\nALL OK =', ok)

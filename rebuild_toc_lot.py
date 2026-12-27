from docx import Document
from docx.shared import Pt
import fitz, re, sys

DOCX = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
PDF  = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.pdf"

doc = Document(DOCX)
pdf = fitz.open(PDF)

def norm(s):
    return re.sub(r'\s+', ' ', s).strip().lower()

pdf_pages = [norm(p.get_text()) for p in pdf]

def find_page(text, after=4):
    q = norm(text)
    hits = [i + 1 for i, t in enumerate(pdf_pages) if i >= after and q in t]
    return hits[0] if hits else None

ACRONYMS = {'AI','AST','API','JWT','NLP','PDF','DOCX','SQL','LMS','IDE','OCR','BCA','UC','MI','USN',
            'OTP','URL','UI','UX','HTTP','HTTPS','JSON','BSON','LLM','DBMS','OS','CPU','RAM'}
SMALL = {'and','of','the','in','to','for','a','an','on','with','from','by','as','at'}

def title_case(s):
    words = s.strip().lower().split()
    out = []
    for i, w in enumerate(words):
        core = w.strip('(),:;')
        if core.upper() in ACRONYMS:
            out.append(w.replace(core, core.upper()))
        elif w == 'restful':
            out.append('RESTful')
        elif w in SMALL and i > 0:
            out.append(w)
        else:
            out.append(w.capitalize())
    return ' '.join(out)

# ---------- Build entries from current document ----------
pars = doc.paragraphs
toc_entries = []
for i, p in enumerate(pars):
    t = p.text.strip()
    m = re.match(r'^CHAPTER\s+(\d+)\b', t)
    if m:
        name = pars[i+1].text.strip() if i + 1 < len(pars) else ''
        toc_entries.append([f'Chapter {m.group(1)}', title_case(name), find_page(f'CHAPTER {m.group(1)}')])
        continue
    m = re.match(r'^APPENDIX\s+([A-Z])\b', t)
    if m:
        name = pars[i+1].text.strip() if i + 1 < len(pars) else ''
        toc_entries.append([f'Appendix {m.group(1)}', title_case(name), find_page(t)])
        continue
    m = re.match(r'^(\d+\.\d+(?:\.\d+)*)\s+([A-Z].*)$', t)
    if m and len(t) < 160:
        toc_entries.append([m.group(1), title_case(m.group(2)), find_page(t)])

lot_entries = []
for p in pars:
    m = re.match(r'^Table\s+(\d+\.\d+)\s*:\s*(.*)$', p.text.strip())
    if m:
        lot_entries.append([m.group(1), title_case(m.group(2)), find_page(p.text.strip())])

print('TOC entries:', len(toc_entries), '| LOT entries:', len(lot_entries))
print('missing pages:', sum(1 for e in toc_entries + lot_entries if e[2] is None))

def rebuild_table(table, header, entries):
    for row in list(table.rows):
        row._tr.getparent().remove(row._tr)
    rows = [header] + [(a, b, str(c) if c else '') for a, b, c in entries]
    for ri, data in enumerate(rows):
        row = table.add_row()
        for ci, val in enumerate(data):
            cell = row.cells[ci]
            cell.text = val
            for p in cell.paragraphs:
                pf = p.paragraph_format
                pf.space_before = Pt(0); pf.space_after = Pt(0); pf.line_spacing = 1.0
                for r in p.runs:
                    r.font.name = 'Times New Roman'
                    r.font.size = Pt(10)
                    r.bold = (ri == 0)

rebuild_table(doc.tables[0], ('Chapter', 'Title', 'Page No.'), toc_entries)
rebuild_table(doc.tables[2], ('Table No.', 'Title', 'Page No.'), lot_entries)
doc.save(DOCX)
print('saved')

from docx import Document
from docx.oxml.ns import qn
from collections import Counter

doc = Document(r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx")
for ti in [0, 1, 2]:
    t = doc.tables[ti]
    print(f"\n=== TABLE {ti} ({'TOC' if ti==0 else 'LIST OF FIGURES' if ti==1 else 'LIST OF TABLES'}) ===")
    for ri in [0, 1, 2]:
        print(f" row {ri}:")
        for ci, cell in enumerate(t.rows[ri].cells):
            for p in cell.paragraphs:
                pf = p.paragraph_format
                runs = []
                for r in p.runs:
                    if r.text.strip():
                        runs.append((r.text.strip()[:30], r.font.name, r.font.size.pt if r.font.size else None,
                                     r.bold, r.italic, r.font.color.rgb if r.font.color and r.font.color.type else None))
                print(f"   c{ci}: style={p.style.name} align={p.alignment} line={pf.line_spacing} after={pf.space_after.pt if pf.space_after else None} runs={runs}")
    # aggregate fonts
    fonts = Counter()
    sizes = Counter()
    bolds = Counter()
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    if r.text.strip():
                        fonts[r.font.name] += 1
                        sizes[r.font.size.pt if r.font.size else 'inherit'] += 1
                        bolds[r.bold] += 1
    print(" fonts:", fonts, "sizes:", sizes, "bold:", bolds)
    # tblPr / look
    tblPr = t._tbl.find(qn('w:tblPr'))
    print(" tblPr:", tblPr.xml[:600] if tblPr is not None else None)

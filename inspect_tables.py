from docx import Document
from docx.oxml.ns import qn
from collections import Counter

doc = Document(r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx")
print("Tables:", len(doc.tables))
for ti, t in enumerate(doc.tables):
    print(f"\n=== TABLE {ti}: rows={len(t.rows)} cols={len(t.columns)} style={t.style.name if t.style else None} ===")
    # column widths
    widths = [round(c.width.cm, 2) if c.width else None for c in t.columns]
    print("col widths (cm):", widths)
    # row heights
    heights = [(r.height_rule, round(r.height.cm,2) if r.height else None) for r in t.rows]
    print("row heights:", heights[:6], "...")
    # cell margins from tblPr
    tblPr = t._tbl.find(qn('w:tblPr'))
    mar = tblPr.find(qn('w:tblCellMar')) if tblPr is not None else None
    if mar is not None:
        for m in mar:
            print("  cellMar", m.tag.split('}')[-1], m.get(qn('w:w')), m.get(qn('w:type')))
    else:
        print("  cellMar: none (uses default ~0.19cm left/right, 0 top/bottom)")
    # sample cell text
    for ri in range(min(2,len(t.rows))):
        texts = [c.text.strip().replace('\n',' / ')[:40] for c in t.rows[ri].cells]
        print(f"  row{ri}:", texts)
    # spacing in table paragraphs
    sp = Counter()
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                pf=p.paragraph_format
                sp[(str(pf.space_before), str(pf.space_after), str(pf.line_spacing))]+=1
    print("  para spacing (before,after,line):", sp.most_common(5))

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
doc = Document(path)

def set_cell_margins(table, top=20, bottom=20, left=60, right=60):
    tblPr = table._tbl.find(qn('w:tblPr'))
    if tblPr is None:
        tblPr = OxmlElement('w:tblPr')
        table._tbl.insert(0, tblPr)
    mar = tblPr.find(qn('w:tblCellMar'))
    if mar is None:
        mar = OxmlElement('w:tblCellMar')
        tblPr.append(mar)
    for side, val in (('top', top), ('bottom', bottom), ('left', left), ('right', right)):
        el = mar.find(qn('w:' + side))
        if el is None:
            el = OxmlElement('w:' + side)
            mar.append(el)
        el.set(qn('w:w'), str(val))
        el.set(qn('w:type'), 'dxa')

def set_autofit(table):
    tblPr = table._tbl.find(qn('w:tblPr'))
    layout = tblPr.find(qn('w:tblLayout'))
    if layout is None:
        layout = OxmlElement('w:tblLayout')
        tblPr.append(layout)
    layout.set(qn('w:type'), 'autofit')

def clear_row_heights(table):
    for row in table.rows:
        trPr = row._tr.find(qn('w:trPr'))
        if trPr is None:
            continue
        for h in trPr.findall(qn('w:trHeight')):
            trPr.remove(h)

for ti, t in enumerate(doc.tables):
    set_cell_margins(t)
    set_autofit(t)
    clear_row_heights(t)
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                pf = p.paragraph_format
                pf.space_before = Pt(0)
                pf.space_after = Pt(0)
                pf.line_spacing = 1.0
                pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    print(f'table {ti}: tightened')

doc.save(path)
print('saved')

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from collections import Counter
import re, os

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
doc = Document(path)

def fmt_align(a):
    if a is None: return 'Inherited'
    return {WD_ALIGN_PARAGRAPH.LEFT:'Left', WD_ALIGN_PARAGRAPH.CENTER:'Center',
            WD_ALIGN_PARAGRAPH.RIGHT:'Right', WD_ALIGN_PARAGRAPH.JUSTIFY:'Justified'}.get(a, str(a))

def fmt_rule(r):
    if r is None: return 'Inherited'
    return str(r).split(' ')[0]

def size_of(run):
    return round(run.font.size.pt,1) if run.font.size else None

def name_of(run):
    return run.font.name

# ---------- Default style ----------
print("===== DOCUMENT DEFAULT / NORMAL STYLE =====")
normal = doc.styles['Normal']
print("Normal font name:", normal.font.name, "| size:", normal.font.size.pt if normal.font.size else None)

# ---------- Paragraph-level stats ----------
align_counter = Counter()
rule_counter = Counter()
spacing_counter = Counter()
size_counter = Counter()
fontname_counter = Counter()
bold_counter = Counter()
style_counter = Counter()

def collect(p):
    pf=p.paragraph_format
    align_counter[fmt_align(p.alignment)]+=1
    rule_counter[fmt_rule(pf.line_spacing_rule) if pf.line_spacing_rule else ('Multiple '+str(pf.line_spacing) if pf.line_spacing else 'Inherited')]+=1
    sb = pf.space_before.pt if pf.space_before else None
    sa = pf.space_after.pt if pf.space_after else None
    spacing_counter[(str(pf.line_spacing), sb, sa)]+=1
    style_counter[p.style.name if p.style else 'None']+=1
    for run in p.runs:
        if run.text.strip()=='' :
            continue
        size_counter[size_of(run)]+=1
        fontname_counter[name_of(run)]+=1
        bold_counter['Bold' if run.bold else ('Not bold' if run.bold is False else 'Inherited')]+=1

for p in doc.paragraphs:
    collect(p)
for t in doc.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                collect(p)

print("\n===== ALIGNMENT (all paragraphs incl. tables) =====")
for k,v in align_counter.most_common(): print(f"  {k}: {v}")

print("\n===== FONT SIZES (runs with text) =====")
for k,v in sorted(size_counter.items(), key=lambda x: (x[0] is None, x[0])): print(f"  {k} pt: {v}")

print("\n===== FONT NAMES =====")
for k,v in fontname_counter.most_common(): print(f"  {k}: {v}")

print("\n===== BOLD =====")
for k,v in bold_counter.most_common(): print(f"  {k}: {v}")

print("\n===== PARAGRAPH STYLES =====")
for k,v in style_counter.most_common(): print(f"  {k}: {v}")

print("\n===== LINE SPACING RULE =====")
for k,v in rule_counter.most_common(): print(f"  {k}: {v}")

print("\n===== SPACING (line, before, after) top 15 =====")
for k,v in spacing_counter.most_common(15): print(f"  line={k[0]}, before={k[1]}, after={k[2]} : {v}")

# ---------- Heading-specific ----------
print("\n===== HEADING EXAMPLES (font size / bold / alignment) =====")
def is_heading(t):
    return bool(re.match(r"^(CHAPTER\s+\d+|APPENDIX\s+[A-Z]\b|ABSTRACT\b|ACKNOWLEDGEMENT\b|DECLARATION\b|CERTIFICATE\b|TABLE OF CONTENTS\b|LIST OF FIGURES\b|LIST OF TABLES\b|REFERENCES\b|\d+\.\d+(\.\d+)*\s+[A-Z]|[A-Z]\.\d+\s+[A-Z])", t))
shown=0
for i,p in enumerate(doc.paragraphs):
    t=p.text.strip()
    if t and is_heading(t) and len(t)<120:
        sizes=set(size_of(r) for r in p.runs if r.text.strip())
        bolds=set(r.bold for r in p.runs if r.text.strip())
        print(f"  {t[:70]:70s} | size={sizes} bold={bolds} align={fmt_align(p.alignment)}")
        shown+=1
        if shown>=20: break

# ---------- Body sample ----------
print("\n===== BODY PARAGRAPH EXAMPLES =====")
shown=0
for p in doc.paragraphs:
    t=p.text.strip()
    if len(t)>120 and not is_heading(t) and not t.startswith('Figure') and not t.startswith('Table'):
        sizes=set(size_of(r) for r in p.runs if r.text.strip())
        fonts=set(name_of(r) for r in p.runs if r.text.strip())
        pf=p.paragraph_format
        print(f"  size={sizes} font={fonts} align={fmt_align(p.alignment)} line={pf.line_spacing} rule={fmt_rule(pf.line_spacing_rule)} | {t[:60]}")
        shown+=1
        if shown>=5: break

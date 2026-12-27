from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os, re

ROOT = os.path.dirname(__file__)
DOC = os.path.join(ROOT, 'Project_Nexus_Project_Report.docx')
OUT = os.path.join(ROOT, 'Project_Nexus_Project_Report_Fixed.docx')
IMG_DIR = os.path.join(ROOT, 'report_screenshots', 'diagrams')

mapping = {
    '4.1': 'fig4_1_system_perspective.png',
    '4.2': 'fig4_2_context_dfd.png',
    '4.3': 'fig4_3_level1_dfd.png',
    '4.4': 'fig4_4_architecture.png',
    '5.1': 'fig5_1_use_case.png',
    '5.2': 'fig5_2_sequence_analysis.png',
    '5.3': 'fig5_3_sequence_verification.png',
    '5.4': 'fig5_4_collaboration.png',
    '5.5': 'fig5_5_activity.png',
    '5.6': 'fig5_6_state_machine.png',
    '5.7': 'fig5_7_component.png',
    '5.8': 'fig5_8_deployment.png',
    '5.9': 'fig5_9_erd.png',
}

doc = Document(DOC)

def has_picture(paragraph):
    # check runs for drawing/pic
    for run in paragraph.runs:
        if run._element.xpath('.//pic:pic'):
            return True
        if run._element.xpath('.//a:blip'):
            return True
    # also check paragraph level
    if paragraph._element.xpath('.//pic:pic'):
        return True
    return False

def insert_image_before(paragraph, img_path, width_inches=5.8):
    # create a new paragraph element before paragraph
    new_p = doc.add_paragraph()
    new_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = new_p.add_run()
    run.add_picture(img_path, width=Inches(width_inches))
    # move new_p to before paragraph
    paragraph._element.addprevious(new_p._element)
    return new_p

# Remove stray URL lines (leftover from screenshot capture)
removed = 0
for p in list(doc.paragraphs):
    t = p.text.strip()
    if re.match(r'^URL:\s*http://127\.0\.0\.1:5173', t):
        p_el = p._element
        p_el.getparent().remove(p_el)
        removed += 1
print('removed URL lines:', removed)

# Insert images for chapter 4/5 figures
pars = list(doc.paragraphs)
inserted = []
for i, p in enumerate(pars):
    t = p.text.strip()
    m = re.match(r'^(Figure\s+(\d+\.\d+))\s*:', t)
    if not m:
        continue
    fig_num = m.group(2)
    if fig_num not in mapping:
        continue
    # skip if this is a duplicate mention inside body? captions are usually the ones that are just "Figure X.Y: ..." line
    # but our scan showed caption lines; also "Figure 5.9 presents..." didn't match because no colon right after number in same way? it did have ':'? let's see
    # "Figure 5.9 presents..." in text had no "Figure 5.9:" pattern; actual caption was "Figure 5.9: Entity..."
    img_path = os.path.join(IMG_DIR, mapping[fig_num])
    if not os.path.exists(img_path):
        print('MISSING IMAGE', img_path)
        continue
    # check previous non-empty paragraph for picture
    prev_has_pic = False
    for k in range(i-1, max(-1, i-4), -1):
        if has_picture(pars[k]):
            prev_has_pic = True
            break
        # if previous has substantial text, stop
        if pars[k].text.strip() and not pars[k].text.strip().lower().startswith('url:'):
            break
    if prev_has_pic:
        print('skip (already has pic):', fig_num)
        continue
    insert_image_before(p, img_path)
    inserted.append(fig_num)
    print('inserted:', fig_num, '->', mapping[fig_num])

doc.save(OUT)
# also overwrite original
doc.save(DOC)
print('saved:', OUT)
print('inserted count:', len(inserted))

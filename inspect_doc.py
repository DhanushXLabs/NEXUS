from docx import Document
doc = Document('Project_Nexus_Project_Report.docx')
pars = doc.paragraphs
for i,p in enumerate(pars):
    t=p.text.strip()
    if t.startswith('Figure 5.8') or t.startswith('Figure 4.1') or t.startswith('Figure 6.1:'):
        for j in range(max(0,i-2), min(len(pars), i+4)):
            t2=pars[j].text[:140]
            # check if paragraph has run with picture
            has_pic = any('graphic' in r._element.xml for r in pars[j].runs)
            print(j, 'PIC=' + str(has_pic), repr(t2))
        print('====')

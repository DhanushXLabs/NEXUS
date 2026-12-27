from docx import Document
import re

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
doc = Document(path)
paras = list(doc.paragraphs)

targets = [
    "1.8 ORGANIZATION OF THE REPORT",
    "6.5 IMPLEMENTATION SUMMARY",
    "B.12 USER MANUAL CONCLUSION",
]

def is_heading(t):
    return bool(re.match(
        r"^(CHAPTER\s+\d+|APPENDIX\s+[A-Z]\b|ABSTRACT\b|ACKNOWLEDGEMENT\b|DECLARATION\b|CERTIFICATE\b|"
        r"TABLE OF CONTENTS\b|LIST OF FIGURES\b|LIST OF TABLES\b|REFERENCES\b|"
        r"\d+\.\d+(\.\d+)*\s+[A-Z]|[A-Z]\.\d+\s+[A-Z])", t))

to_remove = []
for target in targets:
    idx = None
    for i, p in enumerate(paras):
        if p.text.strip().upper() == target.upper():
            idx = i
            break
    if idx is None:
        print("NOT FOUND:", target)
        continue
    j = idx
    removed = 0
    while j < len(paras):
        t2 = paras[j].text.strip()
        if j > idx and is_heading(t2) and len(t2) < 160:
            break
        to_remove.append(paras[j])
        removed += 1
        j += 1
    print(f"removing '{target}' -> {removed} paragraphs")

for p in to_remove:
    p._element.getparent().remove(p._element)
print("total removed:", len(to_remove))
doc.save(path)
print("saved:", path)

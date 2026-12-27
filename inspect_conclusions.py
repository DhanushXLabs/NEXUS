from docx import Document
import re

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
doc = Document(path)
pars = doc.paragraphs

def is_heading(t):
    return bool(re.match(
        r"^(CHAPTER\s+\d+|APPENDIX\s+[A-Z]\b|ABSTRACT\b|ACKNOWLEDGEMENT\b|DECLARATION\b|CERTIFICATE\b|"
        r"TABLE OF CONTENTS\b|LIST OF FIGURES\b|LIST OF TABLES\b|REFERENCES\b|"
        r"\d+\.\d+(\.\d+)*\s+[A-Z]|[A-Z]\.\d+\s+[A-Z])", t))

# Find conclusion headings
print("===== CONCLUSION HEADINGS FOUND =====")
for i, p in enumerate(pars):
    t = p.text.strip()
    if re.search(r"CONCLUSION", t, re.I) and is_heading(t) and len(t) < 160:
        print(f"i={i} | style={p.style.name} | {t}")

# Show structure around each conclusion (heading + following paras until next heading)
print("\n===== CONCLUSION SECTION CONTENTS =====")
for i, p in enumerate(pars):
    t = p.text.strip()
    if re.search(r"CONCLUSION", t, re.I) and is_heading(t) and len(t) < 160:
        print(f"\n--- {t} (i={i}) ---")
        j = i + 1
        while j < len(pars):
            t2 = pars[j].text.strip()
            if is_heading(t2) and len(t2) < 160:
                print(f"   [NEXT HEADING] i={j} | {t2[:80]}")
                break
            if t2:
                print(f"   i={j} | {t2[:100]}")
            j += 1

# Check for long headings that may wrap
print("\n===== LONG HEADINGS (potential wrapping) =====")
for i, p in enumerate(pars):
    t = p.text.strip()
    if is_heading(t) and len(t) > 55:
        sizes = set(round(r.font.size.pt,1) if r.font.size else None for r in p.runs if r.text.strip())
        print(f"i={i} len={len(t)} size={sizes} | {t}")

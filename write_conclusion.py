from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import re

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
doc = Document(path)
pars = doc.paragraphs

conclusion = (
    "Project Nexus successfully delivers an integrated educational platform that transforms the challenge of "
    "generative artificial intelligence in computing education into an opportunity for deeper, verifiable learning. "
    "By combining natural language processing, compiler-level Abstract Syntax Tree inspection, algorithmic complexity "
    "metrics, static security auditing, AI-assisted refactoring, and dynamic knowledge verification within a unified "
    "React 18 and asynchronous FastAPI full-stack architecture backed by MongoDB Atlas, the system advances beyond "
    "conventional punitive plagiarism detection toward constructive cognitive assessment. All stated objectives were "
    "fulfilled: the platform ingests text, documents, and multi-language source files; computes readability, perplexity, "
    "Cyclomatic Complexity, structural code metrics, and maintainability scores; detects security anti-patterns and "
    "latent defects; produces side-by-side refactoring diffs; and generates personalised quizzes that confirm genuine "
    "comprehension of each submitted artifact. Enterprise-grade authentication, Bcrypt password hashing, stateless JWT "
    "sessions, OTP recovery, and role-based administration ensure the integrity and auditability of every interaction. "
    "Beyond its technical delivery, the project provided comprehensive engineering growth in compiler and language "
    "theory, asynchronous backend design, modern single-page application development, NoSQL schema optimisation, and "
    "secure software practice. Ultimately, Project Nexus demonstrates that artificial intelligence in education need "
    "not be resisted but can be purposefully harnessed to amplify human intellect, cultivate critical thinking, and "
    "uphold academic integrity in computing institutions worldwide."
)

# Find the single merged paragraph under CHAPTER 8 (starts with "8.1 SUMMARY OF DEVELOPED WORK")
s = next(i for i, p in enumerate(pars) if re.match(r'^CHAPTER\s+8\b', p.text.strip()))
target = None
for i in range(s, min(s + 6, len(pars))):
    if pars[i].text.strip().startswith('8.1 SUMMARY OF DEVELOPED WORK'):
        target = pars[i]
        break

if target is None:
    raise SystemExit('target paragraph not found')

# Replace its text with the newly written conclusion, preserving formatting
for r in list(target.runs):
    r._element.getparent().remove(r._element)
run = target.add_run(conclusion)
run.font.name = 'Times New Roman'
run.font.size = Pt(12)
target.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

doc.save(path)
print('replaced chapter 8 text with a single synthesized conclusion paragraph; chars =', len(conclusion))

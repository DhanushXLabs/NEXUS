from docx import Document
from docx.shared import Pt
import re

path = r"C:\Users\hp\Downloads\DHANUSH UPDATED REPORT.docx"
doc = Document(path)
pars = list(doc.paragraphs)

new_conclusion = (
    "Project Nexus began as a response to a growing educational problem: as generative artificial intelligence makes it "
    "trivial to produce fluent prose and plausible code, learners can submit work they cannot explain, while conventional "
    "plagiarism detectors can only police the symptom rather than rebuild understanding. This project set out to replace "
    "that punitive model with a constructive one, and the resulting AI Content & Code Analyzer does exactly that by joining "
    "natural-language analysis, compiler-level source inspection, automated refactoring and dynamic comprehension testing "
    "in a single closed-loop platform. The delivered system pairs a responsive React 18, Vite and Tailwind single-page "
    "frontend with a high-throughput asynchronous Python 3.12 FastAPI service and a cloud-hosted MongoDB Atlas store of "
    "eight indexed collections, giving it the speed and flexibility to analyse submissions in real time. Its analytical "
    "pipeline computes Flesch-Kincaid and Gunning Fog readability, perplexity and burstiness estimates, McCabe cyclomatic "
    "complexity grades, structural code metrics and static vulnerability detections, then presents refactored alternatives "
    "through side-by-side diffs and verifies genuine understanding through quizzes synthesised from the learner's own code. "
    "Every objective fixed at the requirements stage was met: the platform ingests plain text, PDF, DOCX and multi-language "
    "source files; traverses abstract syntax trees with Python's ast module; flags hardcoded credentials, unsafe eval/exec "
    "calls and unhandled exceptions; scores conceptual mastery with granular feedback; and secures access through Bcrypt "
    "password hashing, stateless JWT authentication, OTP recovery and role-based administrative audit logs. Building it "
    "demanded and developed a broad engineering skill set, from lexical tokenisation, grammatical parsing and formal "
    "complexity measurement, through ASGI concurrency and non-blocking database I/O, to React component architecture, "
    "Tailwind theming, MongoDB schema modelling, compound indexing and TTL policies, together with defensive practices "
    "against injection, cross-site scripting and credential theft. The wider significance of the work lies in its stance: "
    "rather than treating artificial intelligence as an adversary to be banned, Project Nexus shows that the same technology "
    "can be redirected to amplify human reasoning, make quality visible and help institutions protect academic integrity "
    "while still teaching the skills that automated tools cannot supply. In achieving this, the project offers a practical "
    "and extensible foundation for honest assessment in computer science education and demonstrates that verification, not "
    "suspicion, is the more productive path forward."
)

start = next(i for i, p in enumerate(pars) if re.match(r'^CHAPTER\s+8\b', p.text.strip()))
target = None
for i in range(start + 1, len(pars)):
    t = pars[i].text.strip()
    if t.upper() == 'CONCLUSION':
        target = i + 1
        break
if target is None:
    raise SystemExit('CONCLUSION heading not found')

p = pars[target]
for r in list(p.runs):
    r._element.getparent().remove(r._element)
run = p.add_run(new_conclusion)
run.font.name = 'Times New Roman'
run.font.size = Pt(12)
print('replaced paragraph at i=', target, 'chars=', len(new_conclusion))
doc.save(path)
print('saved')

from PIL import Image, ImageDraw, ImageFont
import os, math

OUT = os.path.join(os.path.dirname(__file__), 'report_screenshots', 'diagrams')
os.makedirs(OUT, exist_ok=True)

# Fonts
def font(size=16, bold=False):
    for name in ['arialbd.ttf','ARIALBD.TTF','arial.ttf','ARIAL.TTF','segoeui.ttf']:
        try:
            return ImageFont.truetype(os.path.join('C:/Windows/Fonts', name), size)
        except:
            pass
    return ImageFont.load_default()

F = font(15)
FB = font(16, True)
FS = font(13)
FT = font(20, True)

W,H = 1400, 800
BG = (255,255,255)
BOX = (232,242,255)
BOX2 = (255,248,225)
BOX3 = (232,255,238)
BORDER = (40,60,100)
ARROW = (40,60,100)
TEXT = (20,20,20)
ACCENT = (30,80,160)

def new_canvas(w=W,h=H,title=''):
    img = Image.new('RGB',(w,h),BG)
    d = ImageDraw.Draw(img)
    # title bar
    d.rectangle([0,0,w,50], fill=(30,60,110))
    d.text((w//2,25), title, fill='white', font=FT, anchor='mm')
    return img,d

def box(d, x,y,w,h, label, fill=BOX, sub=None):
    d.rectangle([x,y,x+w,y+h], outline=BORDER, width=2, fill=fill)
    d.text((x+w/2, y+h/2 - (8 if sub else 0)), label, fill=TEXT, font=FB, anchor='mm')
    if sub:
        d.text((x+w/2, y+h/2+14), sub, fill=(60,60,60), font=FS, anchor='mm')

def diamond(d, cx,cy, w,h, label):
    pts=[(cx,cy-h),(cx+w,cy),(cx,cy+h),(cx-w,cy)]
    d.polygon(pts, outline=BORDER, fill=(255,245,225))
    d.text((cx,cy), label, fill=TEXT, font=FS, anchor='mm')

def arrow(d, x1,y1,x2,y2, label=None, dashed=False):
    # line
    if dashed:
        steps = int(math.hypot(x2-x1,y2-y1)/10)
        for i in range(0,steps,2):
            t1=i/steps; t2=min((i+1)/steps,1)
            xa,ya=x1+(x2-x1)*t1, y1+(y2-y1)*t1
            xb,yb=x1+(x2-x1)*t2, y1+(y2-y1)*t2
            d.line([xa,ya,xb,yb], fill=ARROW, width=2)
    else:
        d.line([x1,y1,x2,y2], fill=ARROW, width=2)
    # head
    ang = math.atan2(y2-y1,x2-x1)
    ah=10
    for sign in (1,-1):
        a2 = ang + math.pi + sign*0.35
        d.line([x2,y2, x2+ah*math.cos(a2), y2+ah*math.sin(a2)], fill=ARROW, width=2)
    if label:
        mx,my=(x1+x2)/2,(y1+y2)/2
        d.rectangle([mx- len(label)*3.5-4, my-10, mx+len(label)*3.5+4, my+10], fill='white')
        d.text((mx,my), label, fill=(80,30,30), font=FS, anchor='mm')

def label(d, x,y, text, size=14, color=TEXT, anchor='mm'):
    d.text((x,y), text, fill=color, font=font(size), anchor=anchor)

def wrap(d, x,y, text, w, size=13, color=(50,50,50)):
    # simple wrap
    words=text.split()
    line=''; yy=y
    for wd in words:
        test=(line+' '+wd).strip()
        if len(test)*7 > w and line:
            d.text((x,yy), line, fill=color, font=font(size), anchor='lm'); yy+=18; line=wd
        else: line=test
    if line: d.text((x,yy), line, fill=color, font=font(size), anchor='lm')

def save(img, name):
    path=os.path.join(OUT,name)
    img.save(path)
    print('saved', path)

# ---------------- 4.1 System Perspective ----------------
img,d = new_canvas(title='Figure 4.1: System Perspective of AI Content & Code Analyzer')
box(d, 60,120,200,90,'End User / Student', fill=(255,235,235), sub='Browser (React SPA)')
box(d, 60,280,200,90,'Administrator', fill=(255,235,235), sub='Admin Console')
box(d, 420,160,260,180,'Project Nexus Platform', fill=(220,235,255), sub='FastAPI + Analysis Engines')
box(d, 820,100,260,90,'MongoDB Atlas', fill=(225,255,230), sub='8 Collections (Cloud DB)')
box(d, 820,240,260,90,'LLM Services', fill=(225,255,230), sub='Gemini / OpenAI API')
box(d, 820,380,260,90,'Email / OTP Service', fill=(225,255,230), sub='Notifications')
arrow(d,260,165,420,220,'Text/Code, Login')
arrow(d,420,250,260,195,'Reports, Scores, Quiz')
arrow(d,260,325,420,280,'Admin actions')
arrow(d,420,300,260,345,'Analytics, Audit logs')
arrow(d,680,210,820,145,'Store/Query data')
arrow(d,820,175,680,240,'Results')
arrow(d,680,260,820,285,'Rewrite/Quiz prompts')
arrow(d,820,315,680,290,'Generated content')
arrow(d,680,330,820,425,'OTP / alerts')
label(d,700,420,'End-to-end web-based analysis & verification flow',14,(60,60,60))
save(img,'fig4_1_system_perspective.png')

# ---------------- 4.4 High-Level Architecture (placed as 4.4 in report) ----------------
img,d = new_canvas(title='Figure 4.4: High-Level Modular System Architecture')
# tiers
d.rectangle([40,80,430,740], outline=(100,100,100), width=2)
d.rectangle([470,80,930,740], outline=(100,100,100), width=2)
d.rectangle([970,80,1360,740], outline=(100,100,100), width=2)
label(d,235,100,'Presentation Tier (React + Vite)',16,ACCENT)
label(d,700,100,'Application Tier (FastAPI)',16,ACCENT)
label(d,1165,100,'Data & External Tier',16,ACCENT)
# presentation
for i,(t,s) in enumerate([('Auth Context','JWT, user state'),('Code/Text Editor','Syntax highlight'),('Analysis Dashboard','Metrics & charts'),('Diff Viewer','Side-by-side compare'),('Verification Quiz UI','MCQ & scoring'),('Admin Panel','Users & audit logs')]):
    box(d,70,140+i*95,330,65,t,fill=(255,244,230), sub=s)
# application
for i,(t,s) in enumerate([('API Router Layer','auth, analyze, transform, verify'),('Security Middleware','JWT, CORS, rate limit'),('AST Code Analyzer','ast + radon metrics'),('Text NLP Analyzer','readability, perplexity'),('Transform Service','rewrite/refactor + diff'),('Quiz Generator & Grader','question synthesis, scoring')]):
    box(d,500,140+i*95,400,65,t,fill=(230,242,255), sub=s)
# data
for i,(t,s) in enumerate([('MongoDB Atlas','users, analyses, results'),('verification_tests','questions & answers'),('verification_attempts','scores & attempts'),('audit_logs','security events'),('Gemini / OpenAI API','LLM generation'),('SMTP / Email Service','OTP delivery')]):
    box(d,1000,140+i*95,330,65,t,fill=(232,255,238), sub=s)
arrow(d,400,350,500,200,'HTTPS/JSON')
arrow(d,500,360,400,360,'JWT + responses')
arrow(d,900,250,1000,200,'Motor async queries')
arrow(d,900,520,1000,560,'Prompts')
arrow(d,1000,590,900,540,'Responses')
save(img,'fig4_4_architecture.png')
# ---------------- 4.2 Context Diagram (Level 0 DFD) ----------------
img,d = new_canvas(title='Figure 4.2: Context Diagram (Level 0 DFD)')
# central process
d.ellipse([520,260,880,520], outline=BORDER, width=3, fill=(220,235,255))
label(d,700,360,'0.0',18,ACCENT)
label(d,700,390,'AI Content & Code',18,TEXT)
label(d,700,415,'Analyzer System',18,TEXT)
label(d,700,445,'(Project Nexus)',14,(70,70,70))
# entities
box(d,60,200,220,90,'End User / Student', fill=(255,235,235))
box(d,60,470,220,90,'System Administrator', fill=(255,235,235))
box(d,1120,200,220,90,'MongoDB Atlas', fill=(225,255,230), sub='Data Store')
box(d,1120,470,220,90,'LLM API Service', fill=(225,255,230), sub='Gemini / OpenAI')
# flows
arrow(d,280,225,535,330,'Credentials, code/text')
arrow(d,535,360,280,260,'Scores, reports, quiz')
arrow(d,280,495,540,430,'Admin login, actions')
arrow(d,540,460,280,535,'Analytics, audit logs')
arrow(d,865,330,1120,245,'Read/Write records')
arrow(d,1120,275,865,360,'Stored results')
arrow(d,865,430,1120,495,'Rewrite/quiz request')
arrow(d,1120,525,865,460,'Generated output')
save(img,'fig4_2_context_dfd.png')

# ---------------- 4.3 Level 1 DFD ----------------
img,d = new_canvas(title='Figure 4.3: Level 1 Data Flow Diagram (DFD)', h=900)
H=900
# entities left/right
box(d,40,150,170,70,'User / Student', fill=(255,235,235))
box(d,40,620,170,70,'Administrator', fill=(255,235,235))
# processes
procs=[
    (420,110,'1.0','Authenticate &\nAuthorize'),
    (420,240,'2.0','Ingest & Extract\nInput'),
    (420,370,'3.0','Analyze Text &\nSource Code'),
    (420,500,'4.0','Transform &\nRefactor'),
    (420,630,'5.0','Synthesize & Grade\nVerification'),
    (420,760,'6.0','Audit & System\nReporting'),
]
for x,y,num,name in procs:
    d.ellipse([x,y,x+260,y+90], outline=BORDER, width=2, fill=(220,235,255))
    d.text((x+130,y+28), num, fill=ACCENT, font=FB, anchor='mm')
    for i,line in enumerate(name.split('\n')):
        d.text((x+130,y+52+i*18), line, fill=TEXT, font=FS, anchor='mm')
# data stores
stores=[(1000,140,'D1  users'),(1000,260,'D2  analyses'),(1000,360,'D3  analysis_results'),
        (1000,460,'D4  rewritten_contents'),(1000,560,'D5  verification_tests/attempts'),(1000,700,'D6  audit_logs')]
for x,y,name in stores:
    d.line([x,y,x+300,y], fill=BORDER, width=2)
    d.line([x,y+40,x+300,y+40], fill=BORDER, width=2)
    d.line([x,y,x,y+40], fill=BORDER, width=2)
    d.text((x+10,y+20), name, fill=TEXT, font=FS, anchor='lm')
# flows
arrow(d,210,170,420,150,'login/signup')
arrow(d,680,150,1000,160,'user record')
arrow(d,210,185,420,275,'text/code upload')
arrow(d,680,285,1000,280,'analysis record')
arrow(d,550,330,550,370,'')
arrow(d,680,400,1000,380,'metrics')
arrow(d,680,530,1000,480,'diff/result')
arrow(d,680,660,1000,580,'questions/scores')
arrow(d,210,655,420,790,'admin request')
arrow(d,680,800,1000,720,'events')
arrow(d,680,805,210,670,'reports')
save(img,'fig4_3_level1_dfd.png')
# ---------------- 5.1 Use Case Diagram ----------------
img,d = new_canvas(title='Figure 5.1: Use Case Diagram of AI Content & Code Analyzer', h=900)
# system boundary
d.rectangle([350,80,1050,860], outline=BORDER, width=2)
label(d,700,100,'AI Content & Code Analyzer (Project Nexus)',16,ACCENT)
# actors
# stick figure helper
def actor(x,y,name):
    d.ellipse([x-20,y-40,x+20,y], outline=BORDER, width=2)
    d.line([x,y,x,y+50], fill=BORDER, width=2)
    d.line([x-25,y+20,x+25,y+20], fill=BORDER, width=2)
    d.line([x,y+50,x-20,y+90], fill=BORDER, width=2)
    d.line([x,y+50,x+20,y+90], fill=BORDER, width=2)
    d.text((x,y+105), name, fill=TEXT, font=FB, anchor='mm')
actor(150,250,'Student / User')
actor(150,620,'Administrator')
# use cases
ucs=[
    (700,150,'Register / Login'),
    (700,220,'Upload Text / Code'),
    (700,290,'Analyze Content'),
    (700,360,'View Metrics & Reports'),
    (700,430,'Rewrite / Refactor Code'),
    (700,500,'Take Verification Quiz'),
    (700,570,'View History & Download PDF'),
    (700,660,'Manage Users'),
    (700,730,'View Audit Logs & Analytics'),
]
for x,y,name in ucs:
    d.ellipse([x-170,y-28,x+170,y+28], outline=BORDER, width=2, fill=(245,250,255))
    d.text((x,y), name, fill=TEXT, font=F, anchor='mm')
# connections
user_cases=[0,1,2,3,4,5,6]
admin_cases=[0,2,3,6,7,8]
for i in user_cases:
    d.line([180,260,530,ucs[i][1]], fill=(120,120,120), width=1)
for i in admin_cases:
    d.line([180,630,530,ucs[i][1]], fill=(120,120,120), width=1)
# include/extend notes
label(d,980,430,'<<include>>',12,(120,60,60))
d.line([870,430,940,360], fill=(120,120,120), width=1)
label(d,980,360,'Analysis Engine',12,(80,80,80))
save(img,'fig5_1_use_case.png')

# ---------------- 5.2 Sequence Diagram - Analysis ----------------
img,d = new_canvas(title='Figure 5.2: Sequence Diagram for Text & Code Analysis Pipeline', h=850)
participants=['User (Browser)','React UI','FastAPI Router','Auth (JWT)','Analyzer Service','MongoDB Atlas']
xs=[120,340,560,760,980,1220]
top=90
for i,(p,x) in enumerate(zip(participants,xs)):
    box(d,x-80,70,160,50,p,fill=(240,245,255))
    d.line([x,120,x,800], fill=(150,150,150), width=1)
def msg(y,x1,x2,text, dashed=False):
    arrow(d,x1,y,x2,y,text,dashed=dashed)
def sret(y,x1,x2,text):
    arrow(d,x1,y,x2,y,text,dashed=True)
msgs=[
    (160,xs[0],xs[1],'1. Submit text/code'),
    (210,xs[1],xs[2],'2. POST /analyze (JWT)'),
    (260,xs[2],xs[3],'3. validate_token()'),
    (310,xs[3],xs[2],'4. user claims',),
    (360,xs[2],xs[4],'5. run_analysis(input)'),
    (420,xs[4],xs[4]+0,''),
    (430,xs[4],xs[5],'6. save analysis + result'),
    (480,xs[5],xs[4],'7. stored document'),
    (530,xs[4],xs[2],'8. metrics JSON'),
    (580,xs[2],xs[5],'9. write audit_log'),
    (630,xs[2],xs[1],'10. 200 OK + report'),
    (680,xs[1],xs[0],'11. Render metrics UI'),
]
for m in msgs:
    y,x1,x2,t = m
    if t:
        dashed = t.startswith('4.') or t.startswith('7.') or t.startswith('8.') or t.startswith('10.')
        msg(y,x1,x2,t,dashed=dashed)
# self call
d.rectangle([xs[4]+10,390,xs[4]+120,440], outline=ARROW, width=1)
label(d,xs[4]+150,415,'AST/NLP parse',12,(60,60,60),'lm')
save(img,'fig5_2_sequence_analysis.png')

# ---------------- 5.3 Sequence Diagram - Verification ----------------
img,d = new_canvas(title='Figure 5.3: Sequence Diagram for Knowledge Verification Quiz', h=850)
participants=['Student','React Quiz UI','Verify Router','Quiz Generator','MongoDB Atlas']
xs=[140,380,620,880,1160]
for p,x in zip(participants,xs):
    box(d,x-90,70,180,50,p,fill=(240,245,255))
    d.line([x,120,x,800], fill=(150,150,150), width=1)
seq=[
    (170,xs[0],xs[1],'1. Click "Verify Knowledge"'),
    (220,xs[1],xs[2],'2. POST /verify/generate'),
    (270,xs[2],xs[3],'3. generate_questions(analysis)'),
    (320,xs[3],xs[4],'4. store verification_test'),
    (370,xs[4],xs[3],'5. test_id + questions',True),
    (420,xs[3],xs[2],'6. quiz payload',True),
    (470,xs[2],xs[1],'7. questions JSON',True),
    (520,xs[1],xs[0],'8. Display quiz'),
    (590,xs[0],xs[1],'9. Submit answers'),
    (640,xs[1],xs[2],'10. POST /verify/submit'),
    (690,xs[2],xs[3],'11. grade_answers()'),
    (740,xs[3],xs[4],'12. save attempt + score'),
    (780,xs[2],xs[1],'13. score + feedback',True),
]
for row in seq:
    y,a,b,t = row[0],row[1],row[2],row[3]
    dashed = len(row)>4 and row[4]
    arrow(d,a,y,b,y,t,dashed=dashed)
save(img,'fig5_3_sequence_verification.png')
# ---------------- 5.4 Collaboration Diagram ----------------
img,d = new_canvas(title='Figure 5.4: Collaboration Diagram for Analysis & Evaluation')
# objects
objs=[
    (150,300,'User\nBrowser'),
    (450,180,'FastAPI\nGateway'),
    (450,450,'React\nClient'),
    (750,180,'Analysis\nEngine'),
    (750,450,'Auth/JWT\nMiddleware'),
    (1050,300,'MongoDB\nAtlas'),
    (1050,550,'Audit\nLogger'),
]
for x,y,name in objs:
    box(d,x-80,y-40,160,80,name,fill=(235,245,255))
links=[
    (230,280,370,200,'1: submit()'),
    (530,200,670,200,'3: analyze()'),
    (830,200,970,280,'4: save()'),
    (530,220,670,430,'2: verify token'),
    (450,260,450,410,'1.1: render UI'),
    (1050,340,1050,510,'5: log event'),
    (970,320,830,430,'6: result'),
    (670,470,530,470,'7: response',),
    (370,430,230,330,'8: show report'),
]
for a,b,c,dd,t,*rest in links:
    arrow(d,a,b,c,dd,t)
save(img,'fig5_4_collaboration.png')

# ---------------- 5.5 Activity Diagram ----------------
img,d = new_canvas(title='Figure 5.5: Activity Diagram for End-to-End Processing Workflow', h=900)
# start
d.ellipse([680,70,720,110], fill=BORDER)
label(d,700,130,'Start',12)
arrow(d,700,110,700,150)
# activities
acts=[
    (700,170,'User logs in / opens dashboard',260,45),
    (700,250,'Submit text/code or upload file',260,45),
    (700,340,'Validate input & detect type',240,45),
]
for cx,cy,t,w,h in acts:
    d.rounded_rectangle([cx-w/2,cy,cx+w/2,cy+h], radius=15, outline=BORDER, width=2, fill=(235,245,255))
    d.text((cx,cy+h/2), t, fill=TEXT, font=FS, anchor='mm')
    arrow(d,cx,cy+h,cx,cy+70)
# decision
diamond(d,700,430,90,45,'Code or Text?')
arrow(d,700,385,700,385)
arrow(d,610,430,380,430,'Code')
arrow(d,790,430,1020,430,'Text')
# code branch
d.rounded_rectangle([250,450,510,495], radius=15, outline=BORDER, width=2, fill=(232,255,238))
d.text((380,472),'AST parse + complexity + security', fill=TEXT, font=FS, anchor='mm')
# text branch
d.rounded_rectangle([890,450,1150,495], radius=15, outline=BORDER, width=2, fill=(232,255,238))
d.text((1020,472),'Readability + AI-likelihood NLP', fill=TEXT, font=FS, anchor='mm')
arrow(d,380,495,380,560); arrow(d,1020,495,1020,560)
d.line([380,560,1020,560], fill=BORDER, width=2)
arrow(d,700,560,700,590)
# merge
d.rounded_rectangle([560,590,840,635], radius=15, outline=BORDER, width=2, fill=(235,245,255))
d.text((700,612),'Store results & show report', fill=TEXT, font=FS, anchor='mm')
arrow(d,700,635,700,670)
diamond(d,700,715,100,45,'Next action?')
arrow(d,600,715,350,760,'Rewrite')
arrow(d,700,760,700,800,'Quiz')
arrow(d,800,715,1050,760,'Export PDF')
d.rounded_rectangle([240,760,460,805], radius=12, outline=BORDER, width=2, fill=(255,248,225))
d.text((350,782),'Transform + diff view', fill=TEXT, font=FS, anchor='mm')
d.rounded_rectangle([590,800,810,845], radius=12, outline=BORDER, width=2, fill=(255,248,225))
d.text((700,822),'Take quiz & get score', fill=TEXT, font=FS, anchor='mm')
d.rounded_rectangle([940,760,1160,805], radius=12, outline=BORDER, width=2, fill=(255,248,225))
d.text((1050,782),'Generate PDF report', fill=TEXT, font=FS, anchor='mm')
# end
d.ellipse([682,860,718,896], outline=BORDER, width=2)
d.ellipse([688,866,712,890], fill=BORDER)
label(d,700,845,'End',12)
save(img,'fig5_5_activity.png')

# ---------------- 5.6 State Machine ----------------
img,d = new_canvas(title='Figure 5.6: State Machine Diagram for Analysis & Verification Lifecycle')
states=[
    (200,250,'Draft /\nInput Received'),
    (500,250,'Analyzed'),
    (850,250,'Quiz\nGenerated'),
    (1150,250,'In Progress'),
    (1150,520,'Submitted'),
    (850,520,'Evaluated'),
    (500,520,'Completed /\nArchived'),
    (200,520,'Failed /\nError'),
]
for x,y,name in states:
    d.rounded_rectangle([x-110,y-45,x+110,y+45], radius=20, outline=BORDER, width=2, fill=(235,245,255))
    for i,line in enumerate(name.split('\n')):
        d.text((x,y-10+i*20), line, fill=TEXT, font=FS, anchor='mm')
def trans(a,b,label_text,curved=0):
    ax,ay=states[a][0],states[a][1]
    bx,by=states[b][0],states[b][1]
    # simple straight with offset
    if ay==by and bx>ax:
        x1,y1,x2,y2=ax+110,ay,bx-110,by
    elif ay==by and bx<ax:
        x1,y1,x2,y2=ax-110,ay,bx+110,by
    elif ax==bx and by>ay:
        x1,y1,x2,y2=ax,ay+45,bx,by-45
    elif ax==bx and by<ay:
        x1,y1,x2,y2=ax,ay-45,bx,by+45
    elif by>ay:
        x1,y1,x2,y2=ax,ay+45,bx,by-45
    else:
        x1,y1,x2,y2=ax,ay-45,bx,by+45
    arrow(d,x1,y1+curved,x2,y2+curved,label_text)
trans(0,1,'submit')
trans(1,2,'generate quiz')
trans(2,3,'start attempt')
trans(3,4,'submit answers')
trans(4,5,'grade')
trans(5,6,'pass / save')
trans(1,7,'syntax/API error')
trans(5,2,'retake',-30)
trans(6,0,'new submission',30)
# initial
d.ellipse([60,240,80,260], fill=BORDER)
arrow(d,80,250,90,250,'')
save(img,'fig5_6_state_machine.png')
# ---------------- 5.7 Component Diagram ----------------
img,d = new_canvas(title='Figure 5.7: Component Diagram of System Architecture', h=850)
# Frontend
d.rectangle([50,90,450,780], outline=BORDER, width=2, fill=(255,252,245))
label(d,250,115,'Frontend (React + Vite SPA)',16,ACCENT)
for i,(n,s) in enumerate([('Pages / Routes','Dashboard, Analyze, Verify, Admin'),('Auth Context','JWT session state'),('API Service (Axios)','HTTP client + interceptors'),('Editor Components','Code/Text input'),('Visualization','Charts, diff, metric cards'),('Theme/ UI System','Tailwind, dark/light mode')]):
    box(d,80,160+i*95,330,65,n,fill=(255,245,225), sub=s)
# Backend
d.rectangle([520,90,980,780], outline=BORDER, width=2, fill=(245,250,255))
label(d,750,115,'Backend (FastAPI)',16,ACCENT)
for i,(n,s) in enumerate([('Routers','auth, analyze, transform, verify, admin'),('Security Core','JWT, bcrypt, dependencies'),('Code Analyzer','AST, radon, bandit rules'),('Text Analyzer','readability, perplexity'),('Transform/Quiz Service','LLM prompts + grading'),('DB Repository Layer','Motor/Mongo access')]):
    box(d,550,160+i*95,400,65,n,fill=(230,242,255), sub=s)
# External/Data
d.rectangle([1040,90,1360,780], outline=BORDER, width=2, fill=(245,255,247))
label(d,1200,115,'Data & External Services',16,ACCENT)
for i,(n,s) in enumerate([('MongoDB Atlas','Primary document store'),('verification_tests','Quiz storage'),('audit_logs','Event trail'),('Gemini/OpenAI API','Generation service'),('Email/OTP Service','Password reset'),('PDF Generator','Report export')]):
    box(d,1070,160+i*95,260,65,n,fill=(232,255,238), sub=s)
arrow(d,450,350,520,220,'REST/JSON')
arrow(d,980,350,1040,220,'queries')
arrow(d,980,540,1040,445,'API calls')
arrow(d,1040,475,980,560,'responses')
save(img,'fig5_7_component.png')

# ---------------- 5.8 Deployment Diagram ----------------
img,d = new_canvas(title='Figure 5.8: Deployment Diagram on Local & Cloud Infrastructures')
# nodes
d.rectangle([60,120,420,700], outline=BORDER, width=2)
label(d,240,145,'Client Device (Browser)',16,ACCENT)
box(d,100,200,280,90,'Web Browser', fill=(255,245,225), sub='Chrome / Edge / Firefox')
box(d,100,340,280,90,'React SPA Bundle', fill=(255,245,225), sub='Vite build (static)')
box(d,100,500,280,120,'Local Dev (optional)', fill=(255,245,225), sub='npm run dev / localhost:5173')

d.rectangle([520,120,920,700], outline=BORDER, width=2)
label(d,720,145,'Application Server',16,ACCENT)
box(d,560,200,320,90,'FastAPI + Uvicorn', fill=(230,242,255), sub='ASGI :8000 / HTTPS')
box(d,560,340,320,90,'Analysis Services', fill=(230,242,255), sub='AST, NLP, Transform, Quiz')
box(d,560,500,320,120,'Deployment Host', fill=(230,242,255), sub='Render / Railway / AWS / local')

d.rectangle([1000,120,1360,700], outline=BORDER, width=2)
label(d,1180,145,'Cloud Services',16,ACCENT)
box(d,1040,200,280,90,'MongoDB Atlas', fill=(232,255,238), sub='Replica set + TLS')
box(d,1040,340,280,90,'LLM Provider', fill=(232,255,238), sub='Gemini / OpenAI API')
box(d,1040,500,280,120,'Static Hosting / CDN', fill=(232,255,238), sub='GitHub Pages / Vercel')

arrow(d,420,320,520,260,'HTTPS REST API')
arrow(d,520,300,420,360,'JSON responses')
arrow(d,920,260,1000,240,'MongoDB driver (TLS)')
arrow(d,920,380,1000,380,'HTTPS API calls')
arrow(d,380,560,1040,560,'Load SPA assets',dashed=True)
save(img,'fig5_8_deployment.png')

# ---------------- 5.9 ERD ----------------
img,d = new_canvas(title='Figure 5.9: Entity Relationship Diagram (ERD) of MongoDB Collections', h=900)
# entity helper
def entity(x,y,name,fields, pk=None, fk=None):
    w,h=250, 40+22*len(fields)
    d.rectangle([x,y,x+w,y+h], outline=BORDER, width=2, fill=(245,250,255))
    d.rectangle([x,y,x+w,y+36], outline=BORDER, width=2, fill=(40,70,130))
    d.text((x+w/2,y+18), name, fill='white', font=FB, anchor='mm')
    for i,f in enumerate(fields):
        prefix = 'PK ' if f==pk else ('FK ' if f in (fk or []) else '   ')
        d.text((x+10,y+48+i*22), prefix+f, fill=(30,30,30), font=FS, anchor='lm')
    return (x,y,w,h)

e_users = entity(60,120,'users',['_id','name','email','password_hash','role','created_at'], pk='_id')
e_analyses = entity(400,100,'analyses',['_id','user_id','type','input_text/code','filename','created_at'], pk='_id', fk=['user_id'])
e_results = entity(740,100,'analysis_results',['_id','analysis_id','metrics','issues','score','summary'], pk='_id', fk=['analysis_id'])
e_rewrites = entity(740,380,'rewritten_contents',['_id','analysis_id','original','rewritten','diff'], pk='_id', fk=['analysis_id'])
e_tests = entity(400,420,'verification_tests',['_id','analysis_id','questions[]','created_at'], pk='_id', fk=['analysis_id'])
e_attempts = entity(400,670,'verification_attempts',['_id','test_id','user_id','answers[]','score','passed'], pk='_id', fk=['test_id','user_id'])
e_audit = entity(60,470,'audit_logs',['_id','user_id','action','ip','timestamp','meta'], pk='_id', fk=['user_id'])
e_otps = entity(60,700,'otps',['_id','email','otp_hash','expires_at'], pk='_id')

def rel(e1,side1,e2,side2,card1,card2):
    # side: r,l,t,b
    def pt(e,side):
        x,y,w,h=e
        return {'r':(x+w,y+h/2),'l':(x,y+h/2),'t':(x+w/2,y),'b':(x+w/2,y+h)}[side]
    p1=pt(e1,side1); p2=pt(e2,side2)
    arrow(d,p1[0],p1[1],p2[0],p2[1])
    # cards
    d.text((p1[0]+(10 if side1=='r' else -10), p1[1]-12), card1, fill=(120,0,0), font=FS, anchor='mm')
    d.text((p2[0]+(10 if side2=='r' else -10), p2[1]-12), card2, fill=(120,0,0), font=FS, anchor='mm')

rel(e_users,'r',e_analyses,'l','1','N')
rel(e_analyses,'r',e_results,'l','1','1')
rel(e_analyses,'r',e_rewrites,'l','1','N')
rel(e_analyses,'b',e_tests,'t','1','N')
rel(e_tests,'b',e_attempts,'t','1','N')
rel(e_users,'b',e_audit,'t','1','N')
label(d,1080,720,'PK = Primary Key   FK = Foreign Key',14,(60,60,60))
label(d,1080,745,'Cardinality: 1 = one, N = many',14,(60,60,60))
save(img,'fig5_9_erd.png')

print('ALL DONE')

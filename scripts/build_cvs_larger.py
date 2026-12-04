from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, KeepTogether

ROOT = Path("cv")
ROOT.mkdir(exist_ok=True)
EMAIL = "rodrigofrontenddev@gmail.com"
PHONE = "381 362-3608"
TEL = "tel:+543813623608"
PORTFOLIO = "https://rodrigonickler.pages.dev/"
GITHUB = "https://github.com/RodrigoFrontendDev"
LINKEDIN = "https://www.linkedin.com/in/rodrigo-nickler-b8689b325/"
PROJECT_URLS = {"Open Sound":"https://open-sound-music.vercel.app/","Price Search":"https://price-search-three.vercel.app/","NEXO 64":"https://nexo-64.vercel.app/"}

S = getSampleStyleSheet()
S.add(ParagraphStyle(name="NameCV",fontName="Helvetica-Bold",fontSize=25,leading=29,alignment=TA_CENTER,textColor=colors.HexColor("#111111"),spaceAfter=1.5))
S.add(ParagraphStyle(name="RoleCV",fontName="Helvetica-Bold",fontSize=13.6,leading=16.5,alignment=TA_CENTER,textColor=colors.HexColor("#222222"),spaceAfter=6))
S.add(ParagraphStyle(name="ContactCV",fontName="Helvetica",fontSize=10.3,leading=13.6,alignment=TA_CENTER,textColor=colors.HexColor("#222222"),spaceAfter=1.7))
S.add(ParagraphStyle(name="SectionCV",fontName="Helvetica-Bold",fontSize=13.5,leading=16.7,alignment=TA_CENTER,textColor=colors.HexColor("#111111"),spaceBefore=12,spaceAfter=4.5))
S.add(ParagraphStyle(name="BodyCV",fontName="Helvetica",fontSize=12,leading=15.3,textColor=colors.HexColor("#222222"),spaceAfter=2.2))
S.add(ParagraphStyle(name="EducationCV",fontName="Helvetica-Bold",fontSize=11.3,leading=14.2,textColor=colors.HexColor("#222222"),spaceAfter=1.3))
S.add(ParagraphStyle(name="NoteCV",fontName="Helvetica-Oblique",fontSize=10.7,leading=13.4,textColor=colors.HexColor("#333333"),spaceAfter=1))
S.add(ParagraphStyle(name="SkillsCV",fontName="Helvetica",fontSize=11,leading=14,textColor=colors.HexColor("#222222"),spaceAfter=.5))
S.add(ParagraphStyle(name="ProjectTitleCV",fontName="Helvetica-Bold",fontSize=12.3,leading=15,textColor=colors.HexColor("#111111"),spaceBefore=4.6))
S.add(ParagraphStyle(name="ProjectSubtitleCV",fontName="Helvetica-Oblique",fontSize=10.8,leading=13.4,textColor=colors.HexColor("#333333"),spaceAfter=.8))
S.add(ParagraphStyle(name="TechCV",fontName="Helvetica",fontSize=10.4,leading=13,textColor=colors.HexColor("#222222"),spaceAfter=.9))
S.add(ParagraphStyle(name="BulletCV",fontName="Helvetica",fontSize=11,leading=14.2,textColor=colors.HexColor("#222222"),leftIndent=10,firstLineIndent=-8,spaceAfter=.6))
S.add(ParagraphStyle(name="LanguageCV",fontName="Helvetica",fontSize=11.4,leading=14.5,textColor=colors.HexColor("#222222"),spaceAfter=1))

def para(text,style): return Paragraph(text,S[style])
def section(title): return [para(title,"SectionCV"),HRFlowable(width="100%",thickness=.65,color=colors.HexColor("#333333"),spaceAfter=4.2)]
def header(role):
    return [para("Rodrigo Nickler","NameCV"),para(role,"RoleCV"),
      para(f'<link href="mailto:{EMAIL}" color="#222222"><u>{EMAIL}</u></link>&nbsp;&nbsp; • &nbsp;&nbsp;<link href="{TEL}" color="#222222"><u>{PHONE}</u></link>&nbsp;&nbsp; • &nbsp;&nbsp;Argentina',"ContactCV"),
      para(f'<link href="{PORTFOLIO}" color="#222222"><u>Portfolio</u></link>&nbsp;&nbsp; • &nbsp;&nbsp;<link href="{GITHUB}" color="#222222"><u>GitHub</u></link>&nbsp;&nbsp; • &nbsp;&nbsp;<link href="{LINKEDIN}" color="#222222"><u>LinkedIn</u></link>',"ContactCV"),Spacer(1,2.5)]
def project(name,subtitle,tech,summary,tech_label):
    url=PROJECT_URLS[name]
    return KeepTogether([para(f'<link href="{url}" color="#111111"><u>{name}</u></link>&nbsp;&nbsp; <font name="Helvetica" size="9.5"><link href="{url}" color="#333333"><u>{url}</u></link></font>',"ProjectTitleCV"),
      para(subtitle,"ProjectSubtitleCV"),para(f"<b>{tech_label}:</b> {tech}","TechCV"),para(f"- {summary}","BulletCV"),Spacer(1,2)])
def build(path,role,profile_title,profile,edu_title,education,note,skills_title,skills,projects_title,projects,langs_title,langs,title,tech_label):
    story=header(role)+section(profile_title)+[para(profile,"BodyCV")]+section(edu_title)+[para(education,"EducationCV"),para(note,"NoteCV")]+section(skills_title)
    story += [para(f"<b>{k}:</b> {v}","SkillsCV") for k,v in skills]
    story += section(projects_title)+[project(*p,tech_label) for p in projects]+section(langs_title)+[para(langs,"LanguageCV")]
    SimpleDocTemplate(str(path),pagesize=A4,rightMargin=43,leftMargin=43,topMargin=34,bottomMargin=34,title=title,author="Rodrigo Nickler").build(story)

EN=[
("Open Sound","Music streaming web application","Next.js, React, TypeScript, Tailwind CSS, Supabase, PostgreSQL, Audius API","Built a Next.js and React music platform with Audius playback, Supabase authentication, a personal library, favorites, and persistent playlists."),
("Price Search","Product search and comparison platform","Next.js, React, TypeScript, marketplace APIs, OAuth 2.0, PKCE, Upstash Redis, AES-256-GCM","Integrated Mercado Libre, Amazon, and AliExpress; implemented OAuth 2.0 with PKCE, server-side APIs, and encrypted credentials using AES-256-GCM and Upstash Redis."),
("NEXO 64","Online chess platform","Next.js, React, TypeScript, Supabase, react-chessboard, chess.js, Stockfish 19","Built live multiplayer chess with Supabase, legal-move validation in chess.js, Stockfish 19 analysis, and post-game position review.")]
ES=[
("Open Sound","Aplicación web de streaming musical","Next.js, React, TypeScript, Tailwind CSS, Supabase, PostgreSQL, Audius API","Desarrollé una plataforma musical con Next.js y React, reproducción mediante Audius, autenticación con Supabase, biblioteca personal, favoritos y playlists persistentes."),
("Price Search","Plataforma de búsqueda y comparación de productos","Next.js, React, TypeScript, APIs de marketplaces, OAuth 2.0, PKCE, Upstash Redis, AES-256-GCM","Integré Mercado Libre, Amazon y AliExpress; implementé OAuth 2.0 con PKCE, APIs del servidor y credenciales cifradas con AES-256-GCM y Upstash Redis."),
("NEXO 64","Plataforma de ajedrez online","Next.js, React, TypeScript, Supabase, react-chessboard, chess.js, Stockfish 19","Desarrollé partidas multijugador en vivo con Supabase, validación de movimientos mediante chess.js, análisis con Stockfish 19 y revisión de partidas.")]
SKILLS_EN=[("Frontend","HTML5, CSS3, JavaScript (ES6+), TypeScript, React, Next.js, Tailwind CSS, responsive design"),("Backend and APIs","Node.js, REST APIs, OAuth 2.0, PKCE, JWT, Cloudflare Pages Functions"),("Data and state","Supabase, PostgreSQL, Redis (Upstash), Zustand"),("Tools","Git, GitHub, GitHub Actions, Playwright, pnpm, Vercel")]
SKILLS_ES=[("Frontend","HTML5, CSS3, JavaScript (ES6+), TypeScript, React, Next.js, Tailwind CSS, diseño responsivo"),("Backend y APIs","Node.js, APIs REST, OAuth 2.0, PKCE, JWT, Cloudflare Pages Functions"),("Datos y estado","Supabase, PostgreSQL, Redis (Upstash), Zustand"),("Herramientas","Git, GitHub, GitHub Actions, Playwright, pnpm, Vercel")]
build(ROOT/"Rodrigo Nickler-CV-EN.pdf","FULL STACK DEVELOPER","Professional Profile","Full Stack Developer focused on building web applications with React, Next.js, and TypeScript. Hands-on experience integrating REST APIs, authentication, databases, and backend services through personal projects.","Education","National University of Tucumán - Programador Universitario (University Programmer; 6 months of study, program not completed)","Continuous self-directed learning in web development, frontend and backend technologies","Technical Skills",SKILLS_EN,"Relevant Projects",EN,"Languages","Spanish: Native&nbsp;&nbsp; • &nbsp;&nbsp;English: Intermediate (B1)","Rodrigo Nickler - CV (English)","Technologies")
build(ROOT/"Rodrigo Nickler-CV.pdf","DESARROLLADOR FULL STACK","Perfil profesional","Desarrollador Full Stack enfocado en crear aplicaciones web con React, Next.js y TypeScript. Experiencia práctica integrando APIs REST, autenticación, bases de datos y servicios backend en proyectos propios.","Educación","Universidad Nacional de Tucumán - Programador Universitario (6 meses cursados; carrera no finalizada)","Formación autodidacta continua en desarrollo web y tecnologías frontend y backend","Habilidades técnicas",SKILLS_ES,"Proyectos relevantes",ES,"Idiomas","Español: Nativo&nbsp;&nbsp; • &nbsp;&nbsp;Inglés: Intermedio (B1)","Rodrigo Nickler - CV (Español)","Tecnologías")
print("Generated larger CV PDFs with three visible production URLs.")

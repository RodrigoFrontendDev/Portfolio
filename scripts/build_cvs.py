from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, KeepTogether

ROOT = Path("cv")
EMAIL = "rodrigofrontenddev@gmail.com"
PHONE = "381 362-3608"
TEL = "tel:+543813623608"
PORTFOLIO = "https://rodrigonickler.pages.dev/"
GITHUB = "https://github.com/RodrigoFrontendDev"
LINKEDIN = "https://www.linkedin.com/in/rodrigo-nickler-b8689b325/"
URL = {"Open Sound":"https://open-sound-music.vercel.app/","Price Search":"https://price-search-three.vercel.app/","NEXO 64":"https://nexo-64.vercel.app/"}

S = getSampleStyleSheet()
S.add(ParagraphStyle(name="NameCV",fontName="Helvetica-Bold",fontSize=24.5,leading=28,alignment=TA_CENTER,textColor=colors.HexColor("#111111"),spaceAfter=1.5))
S.add(ParagraphStyle(name="RoleCV",fontName="Helvetica-Bold",fontSize=12.8,leading=15.5,alignment=TA_CENTER,textColor=colors.HexColor("#222222"),spaceAfter=6))
S.add(ParagraphStyle(name="ContactCV",fontName="Helvetica",fontSize=9.6,leading=13,alignment=TA_CENTER,textColor=colors.HexColor("#222222"),spaceAfter=1.7))
S.add(ParagraphStyle(name="SectionCV",fontName="Helvetica-Bold",fontSize=12.6,leading=15.5,alignment=TA_CENTER,textColor=colors.HexColor("#111111"),spaceBefore=14,spaceAfter=5))
S.add(ParagraphStyle(name="BodyCV",fontName="Helvetica",fontSize=10.6,leading=14.2,textColor=colors.HexColor("#222222"),spaceAfter=2.8))
S.add(ParagraphStyle(name="EducationCV",fontName="Helvetica-Bold",fontSize=10.3,leading=13.5,textColor=colors.HexColor("#222222"),spaceAfter=1.6))
S.add(ParagraphStyle(name="NoteCV",fontName="Helvetica-Oblique",fontSize=9.8,leading=12.8,textColor=colors.HexColor("#333333"),spaceAfter=1.5))
S.add(ParagraphStyle(name="SkillsCV",fontName="Helvetica",fontSize=10.0,leading=13.4,textColor=colors.HexColor("#222222"),spaceAfter=0.8))
S.add(ParagraphStyle(name="ProjectTitleCV",fontName="Helvetica-Bold",fontSize=11.3,leading=14.1,textColor=colors.HexColor("#111111"),spaceBefore=6.4))
S.add(ParagraphStyle(name="ProjectSubtitleCV",fontName="Helvetica-Oblique",fontSize=9.9,leading=12.6,textColor=colors.HexColor("#333333"),spaceAfter=1.5))
S.add(ParagraphStyle(name="TechCV",fontName="Helvetica",fontSize=9.45,leading=12.4,textColor=colors.HexColor("#222222"),spaceAfter=1.7))
S.add(ParagraphStyle(name="BulletCV",fontName="Helvetica",fontSize=9.7,leading=12.9,textColor=colors.HexColor("#222222"),leftIndent=10,firstLineIndent=-8,spaceAfter=1.0))
S.add(ParagraphStyle(name="LanguageCV",fontName="Helvetica",fontSize=10.5,leading=14.2,textColor=colors.HexColor("#222222"),spaceAfter=1))

def P(t,style): return Paragraph(t,S[style])
def section(title): return [P(title,"SectionCV"),HRFlowable(width="100%",thickness=.65,color=colors.HexColor("#333333"),spaceAfter=4.8)]
def header(role):
    return [P("Rodrigo Nickler","NameCV"),P(role,"RoleCV"),
      P(f'<link href="mailto:{EMAIL}" color="#222222"><u>{EMAIL}</u></link>&nbsp;&nbsp; • &nbsp;&nbsp;<link href="{TEL}" color="#222222"><u>{PHONE}</u></link>&nbsp;&nbsp; • &nbsp;&nbsp;Argentina',"ContactCV"),
      P(f'<link href="{PORTFOLIO}" color="#222222"><u>Portfolio</u></link>&nbsp;&nbsp; • &nbsp;&nbsp;<link href="{GITHUB}" color="#222222"><u>GitHub</u></link>&nbsp;&nbsp; • &nbsp;&nbsp;<link href="{LINKEDIN}" color="#222222"><u>LinkedIn</u></link>',"ContactCV"),Spacer(1,3)]
def project(name,subtitle,tech,bullets):
    rows=[P(f'<link href="{URL[name]}" color="#111111"><u>{name}</u></link>',"ProjectTitleCV"),P(subtitle,"ProjectSubtitleCV"),P(f"<b>Technologies:</b> {tech}","TechCV")]
    rows += [P(f"- {b}","BulletCV") for b in bullets]
    rows.append(Spacer(1,4))
    return KeepTogether(rows)
def build(path,role,profile_title,profile,edu_title,education,note,skills_title,skills,projects_title,projects,langs_title,langs,title):
    story=header(role)+section(profile_title)+[P(profile,"BodyCV")]+section(edu_title)+[P(education,"EducationCV"),P(note,"NoteCV")]+section(skills_title)
    story += [P(f"<b>{k}:</b> {v}","SkillsCV") for k,v in skills]
    story += section(projects_title)+[project(*p) for p in projects]+section(langs_title)+[P(langs,"LanguageCV")]
    SimpleDocTemplate(str(path),pagesize=A4,rightMargin=43,leftMargin=43,topMargin=36,bottomMargin=39,title=title,author="Rodrigo Nickler").build(story)

EN=[
("Open Sound","Music streaming web application","Next.js, React, TypeScript, Tailwind CSS, Supabase, PostgreSQL, Audius API",["Developed a music streaming application with Next.js, React, and TypeScript, integrating the Audius catalog and a shared audio player.","Implemented authentication and personal library management, favorites, and persistent playlists with Supabase and PostgreSQL."]),
("Price Search","Product search and comparison platform","Next.js, React, TypeScript, marketplace APIs, OAuth 2.0, PKCE, Upstash Redis, AES-256-GCM",["Developed a platform to search and compare products from Mercado Libre, Amazon, and AliExpress.","Implemented OAuth 2.0 with PKCE, server-side integrations, and AES-256-GCM encryption for credentials stored in Upstash Redis."]),
("NEXO 64","Online chess platform","Next.js, React, TypeScript, Supabase, react-chessboard, chess.js, Stockfish 19",["Built real-time multiplayer chess with Stockfish 19 analysis and post-game position review.","Added user accounts, friend invitations, and live matches with Supabase; chess.js validates legal moves and game state."])]
ES=[
("Open Sound","Aplicación web de streaming musical","Next.js, React, TypeScript, Tailwind CSS, Supabase, PostgreSQL, Audius API",["Desarrollé una aplicación de streaming musical con Next.js, React y TypeScript, integrada con el catálogo de Audius y un reproductor compartido.","Implementé autenticación y gestión de biblioteca personal, favoritos y playlists persistentes con Supabase y PostgreSQL."]),
("Price Search","Plataforma de búsqueda y comparación de productos","Next.js, React, TypeScript, APIs de marketplaces, OAuth 2.0, PKCE, Upstash Redis, AES-256-GCM",["Desarrollé una plataforma para buscar y comparar productos de Mercado Libre, Amazon y AliExpress.","Implementé OAuth 2.0 con PKCE, integraciones del lado del servidor y cifrado AES-256-GCM para credenciales almacenadas en Upstash Redis."]),
("NEXO 64","Plataforma de ajedrez online","Next.js, React, TypeScript, Supabase, react-chessboard, chess.js, Stockfish 19",["Desarrollé partidas multijugador en tiempo real con análisis de Stockfish 19 y revisión de posiciones después de jugar.","Incorporé cuentas de usuario, invitaciones y partidas en vivo con Supabase; chess.js valida los movimientos legales y el estado de cada partida."])]

build(ROOT/"Rodrigo Nickler-CV-EN.pdf","FULL STACK DEVELOPER","Professional Profile",
"Full Stack Developer with hands-on experience building personal projects. I started in frontend development and progressively expanded into backend implementation, integrating APIs, authentication, and databases. I work with React, Next.js, and TypeScript to build modern, functional, and scalable web applications. Eager to keep growing professionally and contribute high-quality solutions to development teams.",
"Education","National University of Tucumán - Programador Universitario (University Programmer; 6 months of study, program not completed)",
"Continuous self-directed learning in web development, frontend and backend technologies","Technical Skills",
[("Frontend","HTML5, CSS3, JavaScript (ES6+), TypeScript, React, Next.js, Tailwind CSS, responsive design"),("Backend and APIs","Node.js, REST APIs, OAuth 2.0, PKCE, JWT, Cloudflare Pages Functions"),("Data and state","Supabase, PostgreSQL, Redis (Upstash), Zustand"),("Tools","Git, GitHub, GitHub Actions, Playwright, pnpm, Vercel")],
"Relevant Projects",EN,"Languages","Spanish: Native&nbsp;&nbsp; • &nbsp;&nbsp;English: Intermediate (B1)","Rodrigo Nickler - CV (English)")
build(ROOT/"Rodrigo Nickler-CV.pdf","DESARROLLADOR FULL STACK","Perfil profesional",
"Desarrollador Full Stack con experiencia práctica en proyectos propios. Comencé en el desarrollo frontend y fui incorporando progresivamente el backend, integrando APIs, autenticación y bases de datos. Trabajo con React, Next.js y TypeScript para crear aplicaciones web modernas, funcionales y escalables. Interesado en seguir creciendo profesionalmente y aportar soluciones de calidad a equipos de desarrollo.",
"Educación","Universidad Nacional de Tucumán - Programador Universitario (6 meses cursados; carrera no finalizada)",
"Formación autodidacta continua en desarrollo web y tecnologías frontend y backend","Habilidades técnicas",
[("Frontend","HTML5, CSS3, JavaScript (ES6+), TypeScript, React, Next.js, Tailwind CSS, diseño responsivo"),("Backend y APIs","Node.js, APIs REST, OAuth 2.0, PKCE, JWT, Cloudflare Pages Functions"),("Datos y estado","Supabase, PostgreSQL, Redis (Upstash), Zustand"),("Herramientas","Git, GitHub, GitHub Actions, Playwright, pnpm, Vercel")],
"Proyectos relevantes",ES,"Idiomas","Español: Nativo&nbsp;&nbsp; • &nbsp;&nbsp;Inglés: Intermedio (B1)","Rodrigo Nickler - CV (Español)")
print("Built revised English and Spanish CVs.")

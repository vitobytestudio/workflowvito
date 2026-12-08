#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display

FONTS_DIR = os.path.join(os.path.dirname(__file__), "fonts")
PDF_PATH = os.path.join(os.path.dirname(__file__), "CV-AMARA-MOHAMMED-ZINEDDINE-PREMIUM.pdf")

INK = (15, 23, 42)
INK_SOFT = (30, 41, 59)
AMBER = (245, 158, 11)
AMBER_BG = (255, 251, 235)
BORDER = (229, 231, 235)
LIGHT = (249, 250, 251)
SKY = (14, 165, 233)
STONE = (120, 113, 108)
EMERALD = (16, 185, 129)
SLATE = (100, 116, 139)

def ar(text):
    if not text: return ""
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)

class CVPDF(FPDF):
    def __init__(self):
        super().__init__(orientation='P', unit='mm', format='A4')
        self.set_auto_page_break(auto=False)
        self.add_font("Arabic", "", os.path.join(FONTS_DIR, "Amiri-Regular.ttf"), uni=True)
        self.add_font("Arabic", "B", os.path.join(FONTS_DIR, "Amiri-Bold.ttf"), uni=True)
        self.add_font("Latin", "", os.path.join(FONTS_DIR, "Cairo-Variable.ttf"), uni=True)
        self.add_font("Latin", "B", os.path.join(FONTS_DIR, "Cairo-Variable.ttf"), uni=True)
        self.add_font("Deja", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", uni=True)
        self.add_font("Deja", "B", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", uni=True)

pdf = CVPDF()
pdf.add_page()
# Background cream
pdf.set_fill_color(255, 251, 235)
pdf.rect(0, 0, 210, 297, 'F')
pdf.set_fill_color(*AMBER)
pdf.rect(0, 0, 210, 2.5, 'F')
# Soft blobs
pdf.set_fill_color(254, 243, 199)
pdf.ellipse(130, -20, 110, 110, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(130,-20,110,110,'F')
pdf.set_fill_color(224, 242, 254)
pdf.ellipse(-30, 70, 90, 90, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(-30,70,90,90,'F')

# TOP CARD
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(12, 8, 186, 38, 'D')
# Left accent
pdf.set_fill_color(*INK)
pdf.rect(12, 8, 3, 38, 'F')
# Avatar
pdf.set_fill_color(*INK)
pdf.rect(17, 14, 18, 26, 'F')
pdf.set_fill_color(*AMBER)
pdf.rect(17, 14, 18, 3, 'F')
pdf.set_font("Latin", "B", 7)
pdf.set_text_color(255,255,255)
pdf.set_xy(17, 18)
pdf.cell(18, 5, "AM", align='C')
pdf.set_font("Latin", "B", 5)
pdf.set_text_color(*AMBER_BG)
pdf.set_xy(17, 23)
pdf.cell(18, 3, "VITO", align='C')
pdf.set_font("Latin", "", 4)
pdf.set_text_color(203,213,225)
pdf.set_xy(17, 27)
pdf.cell(18, 3, "STUDIO", align='C')
pdf.set_font("Deja", "", 4)
pdf.set_text_color(148,163,184)
pdf.set_xy(17, 32)
pdf.cell(18, 3, "ORAN • DZ", align='C')

# Name + Title
pdf.set_font("Latin", "B", 13)
pdf.set_text_color(*INK)
pdf.set_xy(38, 13)
pdf.cell(100, 6, "AMARA MOHAMMED ZINEDDINE", align='L')
pdf.set_font("Arabic", "B", 7)
pdf.set_text_color(*AMBER)
pdf.set_xy(38, 20)
pdf.cell(100, 4, ar("مطور برمجيات — Web Full-Stack & AI Agents Team Lead"), align='L')
pdf.set_font("Latin", "", 5.5)
pdf.set_text_color(245,158,11)
pdf.set_xy(38, 24.5)
pdf.cell(100, 3, "Full-Stack • Cloudflare • AI Agents Engineering Team", align='L')
# Contact right
pdf.set_draw_color(*BORDER)
pdf.line(142, 12, 142, 42)
pdf.set_font("Latin", "", 5)
pdf.set_text_color(*INK_SOFT)
pdf.set_xy(144, 13)
pdf.cell(50, 3, "Oran, Algeria", align='L')
pdf.set_font("Latin", "", 5)
pdf.set_xy(144, 17)
pdf.cell(50, 3, "+213 0777 845 635", align='L')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*SKY)
pdf.set_xy(144, 21)
pdf.cell(50, 3, "github.com/vitobytestudio", align='L')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*STONE)
pdf.set_xy(144, 25)
pdf.cell(50, 3, "nexus.vitobytestudio.workers.dev", align='L')
pdf.set_xy(144, 28.5)
pdf.cell(50, 3, "naksab.vitobytestudio.workers.dev", align='L')
pdf.set_fill_color(*INK)
pdf.rect(144, 33, 38, 6, 'F')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(255,255,255)
pdf.set_xy(144, 33)
pdf.cell(38, 6, ar("جاهز لمنصة كاملة — End-to-End"), align='C')

# SUMMARY
y = 50
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(12, y, 186, 18, 'D')
pdf.set_fill_color(*AMBER)
pdf.rect(12, y, 2, 18, 'F')
pdf.set_font("Arabic", "B", 6.5)
pdf.set_text_color(*INK)
pdf.set_xy(16, y+3)
pdf.cell(40, 4, ar("الملخص التنفيذي"), align='R')
pdf.set_draw_color(*AMBER)
pdf.line(16, y+7.5, 50, y+7.5)
pdf.set_font("Arabic", "", 5.5)
pdf.set_text_color(55,65,81)
pdf.set_xy(16, y+9)
pdf.multi_cell(182, 3.2, ar("مطور ويب بخبرة عملية كبيرة في منظومة Cloudflare و قواعد البيانات و GitHub، أمتلك Sandbox سحابي و حاسوب سحابي جاهز — قادر على تحمّل منصة كاملة من كل النواحي: من التصميم و التطوير إلى النشر و المراقبة. أقود فريقاً قوياً من وكلاء الذكاء الاصطناعي (AS2) يعمل كفريق برمجي حقيقي: تخطيط • كتابة كود • مراجعة • اختبار • نشر."), align='R')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*STONE)
pdf.set_xy(16, y+15)
pdf.cell(182, 2, ar("Web Full-Stack & AI Agents Team • Cloud Sandbox Ready • End-to-End Ownership"), align='R')

y += 21
# CORE STRENGTHS 3 cards
pdf.set_font("Arabic", "B", 7)
pdf.set_text_color(*INK)
pdf.set_xy(12, y)
pdf.cell(186, 5, ar("نقاط القوة — لماذا أنا مختلف؟"), align='C')
y += 7
cards = [
    ("01", ar("حاسوب سحابي + Sandbox"), ar("بيئة عمل سحابية جاهزة للتجريب و النشر الفوري — أعمل من أي مكان بمرونة عالية"), SKY),
    ("02", ar("منصة كاملة End-to-End"), ar("من الفكرة إلى الإنتاج: تصميم، تطوير، قواعد بيانات، Cloudflare، GitHub، مراقبة"), AMBER),
    ("03", ar("فريق وكلاء AI حقيقي"), ar("AS2 Agents Team — ليس أداة واحدة بل فريق: يخطط، يكتب، يراجع، يختبر كفريق حقيقي"), EMERALD),
]
for i, (num, title, desc, col) in enumerate(cards):
    x = 12 + i*62
    pdf.set_fill_color(255,255,255)
    pdf.set_draw_color(*BORDER)
    pdf.rect(x, y, 60, 22, 'D')
    pdf.set_fill_color(*col)
    pdf.rect(x, y, 60, 1.5, 'F')
    pdf.set_fill_color(*col)
    pdf.ellipse(x+26, y+4, 8, 6, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(x+26,y+4,8,6,'F')
    pdf.set_font("Latin", "B", 6)
    pdf.set_text_color(255,255,255)
    pdf.set_xy(x, y+4)
    pdf.cell(60, 6, num, align='C')
    pdf.set_font("Arabic", "B", 6)
    pdf.set_text_color(*INK)
    pdf.set_xy(x+2, y+11)
    pdf.cell(56, 4, title, align='C')
    pdf.set_font("Arabic", "", 4.8)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+2, y+15)
    pdf.multi_cell(56, 2.7, desc, align='C')

y += 25
# TECH STACK
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(12, y, 186, 26, 'D')
pdf.set_font("Arabic", "B", 6.5)
pdf.set_text_color(*INK)
pdf.set_xy(16, y+3)
pdf.cell(50, 4, ar("المهارات التقنية — أجمع بين مختلف اللغات"), align='R')
pdf.set_font("Latin", "", 4)
pdf.set_text_color(*STONE)
pdf.set_xy(16, y+7)
pdf.cell(50, 3, "Strong across Web • Cloud • AI • Shell", align='L')
# Badges row 1
badges1 = ["JavaScript", "TypeScript", "Python", "React / Next.js", "Node.js", "Hono", "Cloudflare Workers", "D1 / KV / R2"]
bx = 16
by = y+11
for b in badges1:
    pdf.set_font("Latin", "B", 4.5)
    w = pdf.get_string_width(b) + 6
    if bx + w > 194:
        bx = 16
        by += 5
    pdf.set_fill_color(*LIGHT)
    pdf.set_draw_color(*BORDER)
    pdf.rect(bx, by, w, 4, 'DF')
    pdf.set_text_color(*INK_SOFT)
    pdf.set_xy(bx, by)
    pdf.cell(w, 4, b, align='C')
    bx += w + 2
# Row2
badges2 = ["PostgreSQL", "MySQL / SQLite", "Durable Objects", "Git / GitHub", "GitHub Actions", "Bash / Shell", "curl / jq", "MCP / LangChain", "CrewAI / AutoGen"]
bx = 16
by += 5
for b in badges2:
    pdf.set_font("Latin", "B", 4.5)
    w = pdf.get_string_width(b) + 6
    if bx + w > 194:
        bx = 16
        by += 5
    # highlight shell/curl/MCP
    is_hot = b in ["Bash / Shell", "curl / jq", "MCP / LangChain"]
    pdf.set_fill_color(*AMBER_BG if is_hot else LIGHT)
    pdf.set_draw_color(*(252,211,77) if is_hot else BORDER)
    pdf.rect(bx, by, w, 4, 'DF')
    pdf.set_text_color(*(146,64,14) if is_hot else INK_SOFT)
    pdf.set_xy(bx, by)
    pdf.cell(w, 4, b, align='C')
    bx += w + 2

y += 28
# EXPERIENCE
pdf.set_font("Arabic", "B", 7)
pdf.set_text_color(*INK)
pdf.set_xy(12, y)
pdf.cell(186, 5, ar("الخبرة العملية — Vito byte studio"), align='R')
pdf.set_draw_color(*AMBER)
pdf.line(150, y+6, 198, y+6)
y += 7
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(12, y, 186, 26, 'D')
pdf.set_fill_color(*AMBER)
pdf.rect(12, y, 2, 26, 'F')
pdf.set_font("Latin", "B", 6)
pdf.set_text_color(*INK)
pdf.set_xy(16, y+3)
pdf.cell(100, 4, "Founder & Engineering Lead — Vito byte studio", align='L')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(*EMERALD)
pdf.set_xy(16, y+7.5)
pdf.cell(80, 3, ar("فريق AS2 — وكلاء ذكاء اصطناعي يعملون كفريق برمجي حقيقي"), align='L')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*STONE)
pdf.set_xy(130, y+3)
pdf.cell(50, 3, "2024 — Present  •  Oran, Algeria", align='R')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*SKY)
pdf.set_xy(130, y+7)
pdf.cell(50, 3, "Remote • Cloud Sandbox Ready", align='R')
# bullets
bullets = [
    ar("قيادة فريق AS2 من وكلاء AI: تخطيط المعمارية، تقسيم المهام، كتابة الكود، Code Review، اختبار ونشر — كفريق حقيقي"),
    ar("خبرة عملية كبيرة في Cloudflare (Workers, D1, KV, R2, Durable Objects) و قواعد البيانات و GitHub و CI/CD"),
    ar("أمتلك Sandbox سحابي و حاسوب سحابي — أتكفل بمنصة كاملة End-to-End من الصفر إلى الإنتاج و المراقبة"),
]
by = y+11
for b in bullets:
    pdf.set_font("Arabic", "", 5)
    pdf.set_text_color(55,65,81)
    pdf.set_xy(16, by)
    pdf.cell(4, 3, "•", align='C')
    pdf.set_xy(20, by)
    pdf.multi_cell(172, 3, b, align='R')
    by += 5.5

y += 28
# PROJECTS
pdf.set_font("Arabic", "B", 7)
pdf.set_text_color(*INK)
pdf.set_xy(12, y)
pdf.cell(186, 5, ar("مشاريع حية — Live Products"), align='R')
pdf.set_draw_color(*AMBER)
pdf.line(155, y+6, 198, y+6)
y += 7
projects = [
    ("Nexus", "nexus.vitobytestudio.workers.dev", ar("منصة Workflow وكلاء AI — تنسيق مهام، أتمتة، لوحة تحكم سحابية"), ["Workers", "D1", "KV", "MCP", "React"], SKY),
    ("Naksab", "naksab.vitobytestudio.workers.dev", ar("منصة محتوى/سوق — بحث، فلاتر، إدارة، نشر فوري على Cloudflare"), ["Next.js", "D1", "R2", "GitHub"], AMBER),
    ("AS2 Agents Team", "Private Workspace 8790", ar("مساحة عمل خاصة + فريق وكلاء يتعاون كـ Engineering Team حقيقي"), ["Sandbox", "Shell", "curl", "Agents"], EMERALD),
]
for title, link, desc, stack, col in projects:
    pdf.set_fill_color(255,255,255)
    pdf.set_draw_color(*BORDER)
    pdf.rect(12, y, 186, 18, 'D')
    pdf.set_fill_color(*col)
    pdf.rect(12, y, 2, 18, 'F')
    pdf.set_font("Latin", "B", 7)
    pdf.set_text_color(*INK)
    pdf.set_xy(16, y+3)
    pdf.cell(40, 4, title, align='L')
    pdf.set_font("Latin", "", 4.5)
    pdf.set_text_color(*SKY)
    pdf.set_xy(16, y+8)
    pdf.cell(60, 3, link, align='L')
    pdf.set_font("Arabic", "", 5)
    pdf.set_text_color(55,65,81)
    pdf.set_xy(16, y+12)
    pdf.cell(100, 3, desc, align='L')
    # stack badges right
    sx = 120
    for s in stack:
        pdf.set_font("Latin", "", 4)
        w = pdf.get_string_width(s) + 5
        pdf.set_fill_color(*LIGHT)
        pdf.set_draw_color(*BORDER)
        pdf.rect(sx, y+4, w, 4, 'DF')
        pdf.set_text_color(*STONE)
        pdf.set_xy(sx, y+4)
        pdf.cell(w, 4, s, align='C')
        sx += w + 2
    y += 20

# FOOTER PAGE 1
pdf.set_draw_color(*BORDER)
pdf.line(12, 287, 198, 287)
pdf.set_font("Arabic", "", 4.5)
pdf.set_text_color(*STONE)
pdf.set_xy(12, 288)
pdf.cell(186, 3, ar("Oran, Algeria  •  +213 0777845635  •  github.com/vitobytestudio  •  متاح فوراً لمنصة كاملة"), align='C')
pdf.set_font("Latin", "", 3.5)
pdf.set_text_color(148,163,184)
pdf.set_xy(12, 291)
pdf.cell(186, 2, "AMARA MOHAMMED ZINEDDINE  •  CLOUD SANDBOX READY  •  PAGE 1/2", align='C')

# PAGE 2
pdf.add_page()
pdf.set_fill_color(255, 251, 235)
pdf.rect(0, 0, 210, 297, 'F')
pdf.set_fill_color(*AMBER)
pdf.rect(0, 0, 210, 2, 'F')
# Header page2
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(12, 6, 186, 10, 'D')
pdf.set_font("Latin", "B", 5)
pdf.set_text_color(*INK)
pdf.set_xy(14, 8)
pdf.cell(60, 4, "AMARA M. ZINEDDINE — CV", align='L')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(*STONE)
pdf.set_xy(130, 8)
pdf.cell(60, 4, ar("السيرة الذاتية — صفحة 2"), align='R')

y = 20
# INFRA
pdf.set_font("Arabic", "B", 7)
pdf.set_text_color(*INK)
pdf.set_xy(12, y)
pdf.cell(186, 5, ar("البنية التحتية — لماذا أنا جاهز فوراً؟"), align='R')
pdf.set_draw_color(*AMBER)
pdf.line(130, y+6, 198, y+6)
y += 8
infra = [
    (ar("Cloudflare Expert"), ar("Workers / Pages / D1 / KV / R2 / Durable Objects / Queues — خبرة إنتاج حقيقية"), "CF"),
    (ar("قواعد البيانات"), ar("PostgreSQL / MySQL / SQLite / D1 — تصميم، هجرة، أداء، نسخ احتياطي"), "DB"),
    (ar("GitHub & CI/CD"), ar("Git / GitHub Actions / Branching / PR / Code Review — سير عمل احترافي"), "GH"),
    (ar("Sandbox سحابي"), ar("حاسوب سحابي جاهز — أعمل وأجرب وأنشر من المتصفح بدون قيود"), "SB"),
]
for i, (t, d, abbr) in enumerate(infra):
    x = 12 + (i%2)*94
    yy = y + (i//2)*18
    pdf.set_fill_color(255,255,255)
    pdf.set_draw_color(*BORDER)
    pdf.rect(x, yy, 92, 16, 'D')
    pdf.set_fill_color(*INK)
    pdf.rect(x+3, yy+4, 8, 8, 'F')
    pdf.set_font("Latin", "B", 5)
    pdf.set_text_color(255,255,255)
    pdf.set_xy(x+3, yy+4)
    pdf.cell(8, 8, abbr, align='C')
    pdf.set_font("Arabic", "B", 6)
    pdf.set_text_color(*INK)
    pdf.set_xy(x+13, yy+3)
    pdf.cell(75, 4, t, align='R')
    pdf.set_font("Arabic", "", 4.5)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+13, yy+8)
    pdf.multi_cell(75, 2.7, d, align='R')

y += 40
# LANGUAGES + SHELL
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(12, y, 92, 18, 'D')
pdf.set_fill_color(*AMBER)
pdf.rect(12, y, 2, 18, 'F')
pdf.set_font("Arabic", "B", 6)
pdf.set_text_color(*INK)
pdf.set_xy(16, y+3)
pdf.cell(40, 4, ar("اللغات — أجمع بين مختلف اللغات"), align='R')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*STONE)
pdf.set_xy(16, y+8)
# dots for levels
langs = [("AR", "العربية", "Native"), ("FR", "الفرنسية", "Fluent"), ("EN", "الإنجليزية", "Tech Pro")]
lx = 16
for code, name, lvl in langs:
    pdf.set_font("Latin", "B", 5)
    pdf.set_text_color(*INK)
    pdf.set_xy(lx, y+8)
    pdf.cell(12, 4, code, align='C')
    pdf.set_font("Arabic", "", 4)
    pdf.set_text_color(*STONE)
    pdf.set_xy(lx, y+11)
    pdf.cell(12, 3, ar(name), align='C')
    pdf.set_font("Latin", "", 3.5)
    pdf.set_text_color(*AMBER)
    pdf.set_xy(lx, y+13)
    pdf.cell(12, 2, lvl, align='C')
    lx += 18
# shell highlight
pdf.set_fill_color(*AMBER_BG)
pdf.set_draw_color(252,211,77)
pdf.rect(16, y+15.5, 84, 4, 'DF')
pdf.set_font("Latin", "B", 4.5)
pdf.set_text_color(146,64,14)
pdf.set_xy(16, y+15.5)
pdf.cell(84, 4, "Bash • Shell • curl • jq • + All Programming Languages", align='C')

# Right card - Availability
pdf.set_fill_color(*INK)
pdf.rect(106, y, 92, 18, 'F')
pdf.set_font("Arabic", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(108, y+3)
pdf.cell(88, 4, ar("متاح فوراً — جاهز لمنصة كاملة"), align='C')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*AMBER_BG)
pdf.set_xy(108, y+8)
pdf.cell(88, 3, "Full Platform Ownership • Cloud Sandbox Ready", align='C')
pdf.set_font("Arabic", "", 4.5)
pdf.set_text_color(203,213,225)
pdf.set_xy(108, y+11)
pdf.cell(88, 3, ar("من الصفر إلى الإنتاج — تصميم، كود، بيانات، نشر"), align='C')
pdf.set_font("Latin", "B", 5)
pdf.set_text_color(*AMBER)
pdf.set_xy(108, y+14)
pdf.cell(88, 3, "+213 0777 845 635 — Contact Now", align='C')

y += 22
# WHAT I BRING
pdf.set_font("Arabic", "B", 7)
pdf.set_text_color(*INK)
pdf.set_xy(12, y)
pdf.cell(186, 5, ar("ماذا أقدّم لشركتك؟"), align='R')
pdf.set_draw_color(*AMBER)
pdf.line(150, y+6, 198, y+6)
y += 8
offers = [
    (ar("تسليم سريع"), ar("Sandbox + فريق وكلاء = سرعة إنجاز مضاعفة — أسلم MVP في أيام لا أسابيع")),
    (ar("جودة إنتاج"), ar("Cloudflare + DB + GitHub — كود نظيف، اختبارات، CI/CD، مراقبة")),
    (ar("توفير تكلفة"), ar("فريق AI يقلل الحاجة لتوظيف كبير — جودة فريق كامل بتكلفة ذكية")),
    (ar("التزام كامل"), ar("أتحمل المنصة من كل النواحي — لا تحتاج تنسيق فرق متعددة")),
]
for i, (t, d) in enumerate(offers):
    x = 12 + (i%2)*94
    yy = y + (i//2)*16
    pdf.set_fill_color(255,255,255)
    pdf.set_draw_color(*BORDER)
    pdf.rect(x, yy, 92, 14, 'D')
    pdf.set_fill_color(*AMBER)
    pdf.ellipse(x+4, yy+5, 4, 4, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(x+4,yy+5,4,4,'F')
    pdf.set_font("Arabic", "B", 5.5)
    pdf.set_text_color(*INK)
    pdf.set_xy(x+10, yy+3)
    pdf.cell(78, 4, t, align='R')
    pdf.set_font("Arabic", "", 4.5)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+10, yy+7.5)
    pdf.multi_cell(78, 2.7, d, align='R')

y += 36
# EDUCATION + LINKS
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(12, y, 92, 20, 'D')
pdf.set_font("Arabic", "B", 6)
pdf.set_text_color(*INK)
pdf.set_xy(16, y+3)
pdf.cell(80, 4, ar("التعليم"), align='R')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(55,65,81)
pdf.set_xy(16, y+8)
pdf.multi_cell(84, 3, ar("علوم الحاسوب — جامعة وهران 1 أحمد بن بلة\nتكوين مستمر: Cloudflare Workers / AI Agents / قواعد البيانات\nتعلم ذاتي مكثف + مشاريع إنتاج حية"), align='R')

pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(106, y, 92, 20, 'D')
pdf.set_font("Arabic", "B", 6)
pdf.set_text_color(*INK)
pdf.set_xy(110, y+3)
pdf.cell(80, 4, ar("روابط وأعمال"), align='R')
pdf.set_font("Latin", "", 5)
pdf.set_text_color(*SKY)
pdf.set_xy(110, y+8)
pdf.cell(80, 3, "Nexus.vitobytestudio.workers.dev", align='L')
pdf.set_xy(110, y+11)
pdf.cell(80, 3, "Naksab.vitobytestudio.workers.dev", align='L')
pdf.set_xy(110, y+14)
pdf.cell(80, 3, "github.com/vitobytestudio/workflowvito", align='L')
pdf.set_font("Latin", "", 4)
pdf.set_text_color(*STONE)
pdf.set_xy(110, y+17)
pdf.cell(80, 2, "All live on Cloudflare — Production Ready", align='L')

y += 24
pdf.set_fill_color(*INK)
pdf.rect(12, y, 186, 12, 'F')
pdf.set_font("Arabic", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(14, y+1)
pdf.cell(182, 4, ar("أبحث عن فرصة أثبت فيها أن فريق وكلاء AI يمكنه بناء منصة كاملة بجودة فريق حقيقي — أعطني التحدي، وأنا أسلّم النتيجة"), align='C')
pdf.set_font("Latin", "", 4)
pdf.set_text_color(*AMBER)
pdf.set_xy(14, y+6)
pdf.cell(182, 3, "Ready to own your platform — From idea to production — Contact: +213 0777 845 635", align='C')

pdf.set_draw_color(*BORDER)
pdf.line(12, 287, 198, 287)
pdf.set_font("Arabic", "", 4)
pdf.set_text_color(*STONE)
pdf.set_xy(12, 288)
pdf.cell(186, 3, ar("السيرة الذاتية — AMARA MOHAMMED ZINEDDINE — وهران، الجزائر — متاح فوراً"), align='C')

pdf.output(PDF_PATH)
print(f"Generated {PDF_PATH} {os.path.getsize(PDF_PATH)} bytes")

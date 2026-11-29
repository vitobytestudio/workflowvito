#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CV Premium v3 — خط عريض غليظ (ExtraBold/Black) على طريقة الشركات العالمية
Research: DIN Next Arabic / GE SS TWO / Almarai ExtraBold / Noto Kufi Black / Cairo Black
Design: Apple × McKinsey × Stripe — أبيض نقي + مساحات بيضاء واسعة + خط فاصل ذهبي واحد + هرمية قوية
"""
import os
from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display

FONTS_DIR = os.path.join(os.path.dirname(__file__), "fonts")
PDF_PATH = os.path.join(os.path.dirname(__file__), "CV-AMARA-MOHAMMED-ZINEDDINE-V3-PREMIUM.pdf")

# Luxury minimal palette — 2025 premium corporate
INK = (10, 14, 26)        # Deep ink #0A0E1A — name/headings
INK_SOFT = (30, 41, 59)    # slate-800
GOLD = (180, 130, 50)      # Muted gold #B48232 — luxury accent, single color only
GOLD_LIGHT = (251, 245, 230)
CREAM_LINE = (229, 220, 190)
STONE = (100, 116, 139)    # slate-500 — secondary
BORDER = (226, 228, 232)    # hairline #E2E4E8
LIGHT_BG = (250, 250, 248)  # off-white section bg
MUTED_BG = (248, 248, 246)

def ar(text):
    if not text: return ""
    return get_display(arabic_reshaper.reshape(text))

class CVPDF(FPDF):
    def __init__(self):
        super().__init__('P', 'mm', 'A4')
        self.set_auto_page_break(auto=False)
        # Arabic THICK Ghalid — Noto Kufi Black (headings) + IBM Plex Bold (body) — both have FE presentation forms → correct joining + bullet
        self.add_font("ArabicHead", "", os.path.join(FONTS_DIR, "NotoKufi-Variable.ttf"), uni=True)
        self.add_font("ArabicHead", "B", os.path.join(FONTS_DIR, "NotoKufi-Variable.ttf"), uni=True)
        self.add_font("ArabicBody", "", os.path.join(FONTS_DIR, "IBMPlex-Bold.ttf"), uni=True)
        self.add_font("ArabicBody2", "", os.path.join(FONTS_DIR, "IBMPlex-Bold.ttf"), uni=True)
        # Latin modern: Cairo Variable with heavy weight
        self.add_font("Latin", "", os.path.join(FONTS_DIR, "Cairo-Variable.ttf"), uni=True)
        self.add_font("Latin", "", os.path.join(FONTS_DIR, "Cairo-Variable.ttf"), uni=True)
        # For thick latin headings we will use same Cairo but larger size
        self.add_font("Deja", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", uni=True)
        self.add_font("DejaB", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", uni=True)
        # Tajawal Black for ultra thick alternative
        self.add_font("TajawalBlack", "", os.path.join(FONTS_DIR, "Tajawal-Black.ttf"), uni=True)
        self.add_font("NotoKufi", "", os.path.join(FONTS_DIR, "NotoKufi-Variable.ttf"), uni=True)

pdf = CVPDF()
pdf.add_page()
# Pure white background — luxury is whiteness
pdf.set_fill_color(255,255,255)
pdf.rect(0,0,210,297,'F')
# Top thin gold hairline
pdf.set_fill_color(*GOLD)
pdf.rect(0,0,210,1.2,'F')

# === HEADER — Luxury minimal like Apple/McKinsey ===
# Large name — ArabicHead ExtraBold
pdf.set_font("ArabicHead", "", 18)
pdf.set_text_color(*INK)
pdf.set_xy(14, 10)
pdf.cell(182, 7, "AMARA  MOHAMMED  ZINEDDINE", align='C')
# Thin gold line under name — signature luxury detail
pdf.set_fill_color(*GOLD)
pdf.rect(78, 18.5, 54, 0.6, 'F')
# Title — thick arabic
pdf.set_font("ArabicHead", "", 8)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, 20)
pdf.cell(182, 5, ar("مطـور برمجيـات  •  Full-Stack & AI Agents Team Lead"), align='C')
# Subtitle latin — thin
pdf.set_font("Latin", "", 5)
pdf.set_text_color(*STONE)
pdf.set_xy(14, 25)
pdf.cell(182, 3, "Web Engineering  •  Cloudflare Platform  •  AI Agents as Real Engineering Team  •  Sandbox Cloud Ready", align='C')

# Contact bar — single line, pipe separated, minimal icons drawn
pdf.set_draw_color(*BORDER)
pdf.line(14, 30, 196, 30)
pdf.set_font("Latin", "", 5)
pdf.set_text_color(*INK_SOFT)
pdf.set_xy(14, 31.5)
pdf.cell(182, 3, "Oran, Algeria  |  +213 0777 845 635  |  github.com/vitobytestudio  |  nexus.vitobytestudio.workers.dev  |  naksab.vitobytestudio.workers.dev", align='C')
pdf.set_draw_color(*BORDER)
pdf.line(14, 36, 196, 36)

# === EXECUTIVE SUMMARY — with thick heading ===
y = 40
pdf.set_font("ArabicHead", "", 8)
pdf.set_text_color(*INK)
pdf.set_xy(14, y)
pdf.cell(60, 5, ar("الملخص التنفيذي"), align='R')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y+2)
pdf.cell(60, 5, "EXECUTIVE  SUMMARY", align='L')
pdf.set_draw_color(*GOLD)
pdf.set_line_width(0.5)
pdf.line(14, y+9, 196, y+9)
pdf.set_line_width(0.2)
y += 12
pdf.set_font("ArabicBody2", "", 6.5)
pdf.set_text_color(55,65,81)
pdf.set_xy(14, y)
pdf.multi_cell(182, 3.8, ar("مطور ويب بخبرة عملية كبيرة في منظومة Cloudflare وقواعد البيانات و GitHub. أمتلك Sandbox سحابي وحاسوب سحابي جاهز — قادر على تحمّل منصة كاملة من كل النواحي: من التصميم والتطوير إلى النشر والمراقبة والـScale. أقود فريقاً قوياً من وكلاء الذكاء الاصطناعي (AS2) يعمل كفريق برمجي حقيقي: تخطيط معمارية، كتابة كود، مراجعة، اختبار، ونشر مستمر."), align='R')
pdf.set_font("Latin", "", 4)
pdf.set_text_color(*STONE)
pdf.set_xy(14, y+13)
pdf.cell(182, 3, "End-to-End Ownership  •  Cloud Sandbox Ready  •  Production-Grade Engineering", align='C')

y += 19
# === CORE VALUE — 3 columns with numbers, not boxes ===
pdf.set_font("ArabicHead", "", 7.5)
pdf.set_text_color(*INK)
pdf.set_xy(14, y)
pdf.cell(60, 5, ar("لماذا أنا مختلف؟"), align='R')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y+2)
pdf.cell(60, 5, "WHY  ME", align='L')
pdf.set_draw_color(*GOLD)
pdf.line(14, y+9, 196, y+9)
y += 12
values = [
    (ar("حاسوب سحابي + Sandbox"), ar("أعمل من أي مكان. أجرب، أبني، وأنشر من المتصفح مباشرة — لا قيود جهاز."), "01"),
    (ar("منصة كاملة End-to-End"), ar("من الفكرة إلى الإنتاج: تصميم، كود، بيانات، Cloudflare، GitHub، مراقبة."), "02"),
    (ar("فريق وكلاء AI حقيقي"), ar("AS2 — ليس أداة، بل فريق: يخطط، يكتب، يراجع، يختبر كمهندسين حقيقيين."), "03"),
]
for i, (title, desc, num) in enumerate(values):
    x = 14 + i*62
    # Number huge light
    pdf.set_font("Latin", "", 22)
    pdf.set_text_color(241, 241, 238)
    pdf.set_xy(x, y)
    pdf.cell(60, 10, num, align='C')
    pdf.set_font("ArabicHead", "", 6.5)
    pdf.set_text_color(*INK)
    pdf.set_xy(x, y+9)
    pdf.cell(60, 4, title, align='C')
    pdf.set_draw_color(*GOLD)
    pdf.line(x+26, y+14, x+34, y+14)
    pdf.set_font("ArabicBody2", "", 5)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+2, y+16)
    pdf.multi_cell(56, 3, desc, align='C')

y += 26
# === TECH STACK — thick heading + minimal badges with thin border ===
pdf.set_font("ArabicHead", "", 7.5)
pdf.set_text_color(*INK)
pdf.set_xy(14, y)
pdf.cell(80, 5, ar("المهارات التقنية — أجمع بين كل اللغات"), align='R')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y+2)
pdf.cell(80, 5, "TECH  STACK", align='L')
pdf.set_draw_color(*GOLD)
pdf.line(14, y+9, 196, y+9)
y += 13
# Badges — ultra minimal: thin border + white bg, single accent for hot skills
all_badges = [
    ("JavaScript", False), ("TypeScript", False), ("Python", False), ("React", False), ("Next.js", False), ("Node.js", False), ("Hono", False), ("Cloudflare Workers", False),
    ("D1", False), ("KV", False), ("R2", False), ("Durable Objects", False), ("PostgreSQL", False), ("MySQL", False), ("SQLite", False),
    ("Git / GitHub", False), ("GitHub Actions", False), ("Bash / Shell", True), ("curl / jq", True), ("MCP", True), ("LangChain", True), ("CrewAI", False), ("OpenAI API", False),
]
bx, by = 14, y
for label, hot in all_badges:
    pdf.set_font("Latin", "", 5)
    w = pdf.get_string_width(label) + 6
    if bx + w > 196:
        bx = 14
        by += 6
    if hot:
        pdf.set_fill_color(*GOLD)
        pdf.set_text_color(255,255,255)
        pdf.set_draw_color(*GOLD)
    else:
        pdf.set_fill_color(255,255,255)
        pdf.set_text_color(*INK_SOFT)
        pdf.set_draw_color(*BORDER)
    pdf.rect(bx, by, w, 5, 'DF')
    pdf.set_xy(bx, by)
    pdf.cell(w, 5, label, align='C')
    bx += w + 2
# Highlight note
by += 7
pdf.set_font("ArabicBody2", "", 5)
pdf.set_text_color(*STONE)
pdf.set_xy(14, by)
pdf.cell(182, 3, ar("حتى Curl و Bash Shell — أتعامل مع الشبكة والنظام كمهندس بنية تحتية، لا كمستخدم أدوات فقط."), align='C')

y = by + 6
# === EXPERIENCE ===
pdf.set_font("ArabicHead", "", 7.5)
pdf.set_text_color(*INK)
pdf.set_xy(14, y)
pdf.cell(80, 5, ar("الخبرة — Vito byte studio"), align='R')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y+2)
pdf.cell(80, 5, "EXPERIENCE", align='L')
pdf.set_draw_color(*GOLD)
pdf.line(14, y+9, 196, y+9)
y += 12
# Job header — clean, no box, only left gold bar
pdf.set_fill_color(*GOLD)
pdf.rect(14, y, 1.2, 14, 'F')
pdf.set_font("Latin", "", 6.5)
pdf.set_text_color(*INK)
pdf.set_xy(17, y)
pdf.cell(100, 4, "Founder & Engineering Lead — Vito byte studio", align='L')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*STONE)
pdf.set_xy(17, y+5)
pdf.cell(100, 3, "AS2 AI Agents Team  •  Engineering Team as Real Developers", align='L')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*INK_SOFT)
pdf.set_xy(138, y+1)
pdf.cell(58, 3, "2024 — Present", align='R')
pdf.set_font("Latin", "", 4)
pdf.set_text_color(*STONE)
pdf.set_xy(138, y+5)
pdf.cell(58, 3, "Oran, Algeria  •  Remote  •  Cloud Sandbox", align='R')
y += 16
bullets = [
    ar("قيادة فريق AS2 — وكلاء AI يعملون كفريق هندسي حقيقي: تخطيط معمارية، تقسيم مهام، كتابة كود، Code Review، اختبار، ونشر مستمر."),
    ar("خبرة إنتاج واسعة في Cloudflare (Workers, D1, KV, R2, Durable Objects, Queues) وقواعد البيانات (PostgreSQL/MySQL/SQLite) و GitHub و CI/CD."),
    ar("أمتلك Sandbox سحابي وحاسوب سحابي — أتولى المنصة كاملة End-to-End: من الصفر إلى الإنتاج، المراقبة، والتطوير المستمر."),
]
for b in bullets:
    pdf.set_font("ArabicBody2", "", 5.5)
    pdf.set_text_color(55,65,81)
    # bullet dot small gold
    pdf.set_fill_color(*GOLD)
    pdf.ellipse(15, y+1.5, 1.8, 1.8, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(15,y+1.5,1.8,1.8,'F')
    pdf.set_xy(18, y)
    pdf.multi_cell(176, 3.2, b, align='R')
    y += 6.5

y += 2
# === PROJECTS — minimal with thin dividers, no boxes ===
pdf.set_font("ArabicHead", "", 7.5)
pdf.set_text_color(*INK)
pdf.set_xy(14, y)
pdf.cell(80, 5, ar("مشاريع حية — Live on Cloudflare"), align='R')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y+2)
pdf.cell(80, 5, "SELECTED  WORK", align='L')
pdf.set_draw_color(*GOLD)
pdf.line(14, y+9, 196, y+9)
y += 12
projects = [
    ("NEXUS", "nexus.vitobytestudio.workers.dev", ar("منصة Workflow لوكلاء AI — تنسيق مهام، أتمتة، لوحة تحكم سحابية، إدارة حالات معقدة."), "Workers  •  D1  •  KV  •  MCP  •  React"),
    ("NAKSAB", "naksab.vitobytestudio.workers.dev", ar("منصة محتوى/سوق — بحث متقدم، فلاتر ذكية، إدارة كاملة، نشر فوري على Edge."), "Next.js  •  D1  •  R2  •  GitHub"),
    ("AS2  WORKSPACE", "Private Workspace :8790", ar("مساحة عمل خاصة + فريق وكلاء يتعاون كـ Engineering Team — Sandbox متكامل."), "Sandbox  •  Shell  •  Agents  •  curl"),
]
for title, link, desc, stack in projects:
    pdf.set_font("Latin", "", 6.5)
    pdf.set_text_color(*INK)
    pdf.set_xy(14, y)
    pdf.cell(40, 4, title, align='L')
    pdf.set_font("Latin", "", 4.5)
    pdf.set_text_color(*GOLD)
    pdf.set_xy(14, y+5)
    pdf.cell(40, 3, link, align='L')
    pdf.set_font("ArabicBody2", "", 5)
    pdf.set_text_color(55,65,81)
    pdf.set_xy(60, y+1)
    pdf.multi_cell(90, 3, desc, align='R')
    pdf.set_font("Latin", "", 4)
    pdf.set_text_color(*STONE)
    pdf.set_xy(152, y+2)
    pdf.multi_cell(42, 3, stack, align='R')
    pdf.set_draw_color(*BORDER)
    pdf.line(14, y+11, 196, y+11)
    y += 14

# Footer page1
pdf.set_draw_color(*BORDER)
pdf.line(14, 286, 196, 286)
pdf.set_font("ArabicBody2", "", 4)
pdf.set_text_color(*STONE)
pdf.set_xy(14, 287)
pdf.cell(182, 3, ar("Amara Mohammed Zineddine  —  +213 0777845635  —  وهران، الجزائر  —  متاح فوراً لمنصة كاملة"), align='C')
pdf.set_font("Latin", "", 3.5)
pdf.set_text_color(160,160,160)
pdf.set_xy(14, 290)
pdf.cell(182, 2, "PAGE  01 / 02  —  CLOUD SANDBOX READY  —  VITO BYTE STUDIO", align='C')

# ========== PAGE 2 ==========
pdf.add_page()
pdf.set_fill_color(255,255,255)
pdf.rect(0,0,210,297,'F')
pdf.set_fill_color(*GOLD)
pdf.rect(0,0,210,1,'F')
# mini header page2
pdf.set_font("Latin", "", 5)
pdf.set_text_color(*INK)
pdf.set_xy(14, 7)
pdf.cell(80, 4, "AMARA M. ZINEDDINE", align='L')
pdf.set_font("ArabicBody2", "", 5)
pdf.set_text_color(*STONE)
pdf.set_xy(120, 7)
pdf.cell(76, 4, ar("السيرة الذاتية — التفاصيل"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(14, 12, 196, 12)

y = 16
pdf.set_font("ArabicHead", "", 7.5)
pdf.set_text_color(*INK)
pdf.set_xy(14, y)
pdf.cell(80, 5, ar("البنية التحتية — جاهز فوراً"), align='R')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y+2)
pdf.cell(80, 5, "INFRASTRUCTURE", align='L')
pdf.set_draw_color(*GOLD)
pdf.line(14, y+9, 196, y+9)
y += 13
# 4 infra — minimal with numbers
infra = [
    (ar("Cloudflare Expert"), ar("Workers / Pages / D1 / KV / R2 / Durable Objects / Queues — خبرة إنتاج حقيقية، Edge أولاً."), "01"),
    (ar("قواعد البيانات"), ar("PostgreSQL / MySQL / SQLite / D1 — تصميم، هجرة، فهرسة، أداء، نسخ احتياطي."), "02"),
    (ar("GitHub & CI/CD"), ar("Git / GitHub Actions / Branching / PR Review — سير عمل احترافي للفرق."), "03"),
    (ar("Sandbox سحابي"), ar("حاسوب سحابي جاهز — أعمل وأجرب وأنشر من المتصفح، لا قيود جهاز."), "04"),
]
for i, (t, d, num) in enumerate(infra):
    x = 14 + (i%2)*94
    yy = y + (i//2)*22
    pdf.set_font("Latin", "", 12)
    pdf.set_text_color(241,241,238)
    pdf.set_xy(x, yy)
    pdf.cell(12, 8, num, align='L')
    pdf.set_font("ArabicHead", "", 6)
    pdf.set_text_color(*INK)
    pdf.set_xy(x+12, yy+1)
    pdf.cell(78, 4, t, align='R')
    pdf.set_font("ArabicBody2", "", 5)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+12, yy+6)
    pdf.multi_cell(78, 3, d, align='R')
    if i%2==0:
        pdf.set_draw_color(*BORDER)
        pdf.line(x+94, yy+2, x+94, yy+14)

y += 46
# Languages + shell highlight
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 92, 20, 'D')
pdf.set_font("ArabicHead", "", 6)
pdf.set_text_color(*INK)
pdf.set_xy(16, y+3)
pdf.cell(88, 4, ar("اللغات — أجمع بين كل اللغات"), align='R')
pdf.set_font("Latin", "", 4)
pdf.set_text_color(*STONE)
pdf.set_xy(16, y+8)
pdf.cell(88, 3, "Arabic (Native)  •  French (Fluent)  •  English (Tech Pro)", align='R')
pdf.set_font("ArabicBody2", "", 4.5)
pdf.set_text_color(*STONE)
pdf.set_xy(16, y+12)
pdf.cell(88, 3, ar("حتى لغات الآلة: Bash / Shell / curl / jq / Python / JS / TS"), align='R')
pdf.set_fill_color(*GOLD)
pdf.rect(16, y+16, 88, 3, 'F')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(255,255,255)
pdf.set_xy(16, y+16)
pdf.cell(88, 3, "Bash  •  Shell  •  curl  •  jq  •  + All Programming Languages", align='C')

pdf.set_fill_color(*INK)
pdf.rect(110, y, 86, 20, 'F')
pdf.set_font("ArabicHead", "", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(112, y+3)
pdf.cell(82, 4, ar("متاح فوراً — أتحمل منصة كاملة"), align='C')
pdf.set_font("Latin", "", 4)
pdf.set_text_color(*GOLD_LIGHT)
pdf.set_xy(112, y+8)
pdf.cell(82, 3, "Full Platform Ownership  •  Cloud Sandbox Ready", align='C')
pdf.set_font("ArabicBody2", "", 4.5)
pdf.set_text_color(203,213,225)
pdf.set_xy(112, y+11.5)
pdf.cell(82, 3, ar("من الصفر إلى الإنتاج — بلا حاجة لفريق كبير"), align='C')
pdf.set_font("Latin", "", 5)
pdf.set_text_color(*GOLD)
pdf.set_xy(112, y+15)
pdf.cell(82, 3, "+213 0777 845 635  —  Contact Now", align='C')

y += 24
# What I bring — minimal
pdf.set_font("ArabicHead", "", 7.5)
pdf.set_text_color(*INK)
pdf.set_xy(14, y)
pdf.cell(80, 5, ar("ماذا أقدم لشركتك؟"), align='R')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y+2)
pdf.cell(80, 5, "VALUE  PROPOSITION", align='L')
pdf.set_draw_color(*GOLD)
pdf.line(14, y+9, 196, y+9)
y += 12
offers = [
    (ar("تسليم سريع"), ar("Sandbox + فريق وكلاء = سرعة مضاعفة — MVP في أيام.")),
    (ar("جودة إنتاج"), ar("Cloudflare + DB + GitHub — كود نظيف، اختبارات، CI/CD.")),
    (ar("توفير تكلفة"), ar("فريق AI كامل بتكلفة ذكية — بلا توظيف ضخم.")),
    (ar("التزام كامل"), ar("أتحمل المنصة من كل النواحي — فريق واحد يكفي.")),
]
for i, (t, d) in enumerate(offers):
    x = 14 + (i%2)*94
    yy = y + (i//2)*16
    pdf.set_font("ArabicHead", "", 6)
    pdf.set_text_color(*INK)
    # gold dot
    pdf.set_fill_color(*GOLD)
    pdf.ellipse(x, yy+2, 1.6, 1.6, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(x,yy+2,1.6,1.6,'F')
    pdf.set_xy(x+4, yy+1)
    pdf.cell(40, 4, t, align='R')
    pdf.set_draw_color(*BORDER)
    pdf.line(x+46, yy+2, x+46, yy+10)
    pdf.set_font("ArabicBody2", "", 5)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+48, yy+1)
    pdf.multi_cell(44, 3, d, align='R')

y += 36
# Education + Links — two columns minimal
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 92, 18, 'D')
pdf.set_font("ArabicHead", "", 6)
pdf.set_text_color(*INK)
pdf.set_xy(16, y+3)
pdf.cell(88, 4, ar("التعليم"), align='R')
pdf.set_font("ArabicBody2", "", 5)
pdf.set_text_color(55,65,81)
pdf.set_xy(16, y+8)
pdf.multi_cell(88, 3, ar("علوم الحاسوب — جامعة وهران 1 أحمد بن بلة\nتكوين مستمر: Cloudflare Workers / AI Agents / Databases\nتعلم ذاتي مكثف + مشاريع إنتاج حية"), align='R')

pdf.set_draw_color(*BORDER)
pdf.rect(110, y, 86, 18, 'D')
pdf.set_font("ArabicHead", "", 6)
pdf.set_text_color(*INK)
pdf.set_xy(112, y+3)
pdf.cell(82, 4, ar("أعمال حية"), align='R')
pdf.set_font("Latin", "", 4.5)
pdf.set_text_color(*GOLD)
pdf.set_xy(112, y+9)
pdf.cell(82, 3, "nexus.vitobytestudio.workers.dev", align='R')
pdf.set_xy(112, y+12)
pdf.cell(82, 3, "naksab.vitobytestudio.workers.dev", align='R')
pdf.set_xy(112, y+15)
pdf.cell(82, 3, "github.com/vitobytestudio/workflowvito", align='R')

y += 22
# Final CTA — black bar luxury
pdf.set_fill_color(*INK)
pdf.rect(14, y, 182, 14, 'F')
pdf.set_font("ArabicBody2", "", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(14, y+2)
pdf.cell(182, 4, ar("أبحث عن فرصة أثبت فيها أن فريق وكلاء AI يمكنه بناء منصة كاملة بجودة فريق حقيقي — أعطني التحدي، وأسلّم النتيجة"), align='C')
pdf.set_font("Latin", "", 4)
pdf.set_text_color(*GOLD_LIGHT)
pdf.set_xy(14, y+7)
pdf.cell(182, 3, "Ready to own your platform — From idea to production — Contact: +213 0777 845 635", align='C')

pdf.set_draw_color(*BORDER)
pdf.line(14, 286, 196, 286)
pdf.set_font("ArabicBody2", "", 4)
pdf.set_text_color(*STONE)
pdf.set_xy(14, 287)
pdf.cell(182, 3, ar("Amara M. Zineddine — وهران، الجزائر — متاح فوراً — Cloud Sandbox Ready"), align='C')

pdf.output(PDF_PATH)
print(f"Generated V3 Premium Thick {PDF_PATH} {os.path.getsize(PDF_PATH)}")

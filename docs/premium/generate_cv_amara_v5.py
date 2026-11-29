#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CV v4 — Navy مطفي + مراجعة لغوية كاملة
Palette: Navy Matte #1B2A4A (مطفي فخم) + Off-White + Slate — ستايل شركات استشارية عالمية (McKinsey/Deloitte)
Fonts: Noto Kufi Black 900 (عناوين عريضة غليظة) + IBM Plex Sans Arabic Bold (نص)
"""
import os
from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display

FONTS_DIR = os.path.join(os.path.dirname(__file__), "fonts")
PDF_PATH = os.path.join(os.path.dirname(__file__), "CV-AMARA-MOHAMMED-ZINEDDINE-V5-LARGE.pdf")

# Navy Matte Luxury — مطفي فخم، ليس لامع
NAVY = (27, 42, 74)         # #1B2A4A — الأساسي المطفي
NAVY_SOFT = (44, 62, 99)     # #2C3E63 — ثانوي
NAVY_LIGHT = (143, 168, 200) # #8FA8C8 — فاتح للخطوط الخفيفة
NAVY_PALE = (232, 238, 246)  # #E8EEF6 — خلفية بطاقات
STONE = (100, 116, 139)
BORDER = (212, 218, 230)     # حدود مزرقة هادئة
LIGHT = (248, 249, 251)
INK = NAVY

def ar(t):
    return get_display(arabic_reshaper.reshape(t)) if t else ""

class CVPDF(FPDF):
    def __init__(self):
        super().__init__('P','mm','A4')
        self.set_auto_page_break(auto=False)
        self.add_font("ArabicHead", "", os.path.join(FONTS_DIR, "NotoKufi-Variable.ttf"), uni=True)
        self.add_font("ArabicBody", "", os.path.join(FONTS_DIR, "IBMPlex-Bold.ttf"), uni=True)
        self.add_font("ArabicBody2", "", os.path.join(FONTS_DIR, "IBMPlex-Bold.ttf"), uni=True)
        self.add_font("Latin", "", os.path.join(FONTS_DIR, "Cairo-Variable.ttf"), uni=True)
        self.add_font("Deja", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", uni=True)

pdf = CVPDF()
pdf.add_page()
pdf.set_fill_color(255,255,255)
pdf.rect(0,0,210,297,'F')
pdf.set_fill_color(*NAVY)
pdf.rect(0,0,210,1.4,'F')

# HEADER — minimal luxury
pdf.set_font("ArabicHead", "", 19)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, 10.5)
pdf.cell(182, 7, "AMARA  MOHAMMED  ZINEDDINE", align='C')
pdf.set_fill_color(*NAVY)
pdf.rect(84, 19, 42, 0.7, 'F')
pdf.set_font("ArabicBody", "", 9)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, 20.5)
pdf.cell(182, 4, ar("مطور برمجيات — Full-Stack & AI Agents Team Lead"), align='C')
pdf.set_font("Latin", "", 5.6)
pdf.set_text_color(*STONE)
pdf.set_xy(14, 25)
pdf.cell(182, 3.7, "Cloudflare Platform  •  Web Engineering  •  AI Agents as Real Engineering Team  •  Cloud Sandbox Ready", align='C')
pdf.set_draw_color(*BORDER)
pdf.line(14, 30.5, 196, 30.5)
pdf.set_font("Latin", "", 5.6)
pdf.set_text_color(*NAVY_SOFT)
pdf.set_xy(14, 32)
pdf.cell(182, 3.7, "Oran, Algeria  |  +213 0777 845 635  |  github.com/vitobytestudio  |  nexus.vitobytestudio.workers.dev  |  naksab.vitobytestudio.workers.dev", align='C')
pdf.set_draw_color(*BORDER)
pdf.line(14, 36.5, 196, 36.5)

y = 40.5
pdf.set_font("ArabicHead", "", 9)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, y)
pdf.cell(60, 5, ar("الملخص التنفيذي"), align='R')
pdf.set_font("Latin", "", 5.3)
pdf.set_text_color(*NAVY_LIGHT)
pdf.set_xy(14, y+1.5)
pdf.cell(60, 5, "EXECUTIVE  SUMMARY", align='L')
pdf.set_draw_color(*NAVY)
pdf.set_line_width(0.45)
pdf.line(14, y+9, 196, y+9)
pdf.set_line_width(0.2)
y += 12
# Corrected Arabic — no tatweel, proper phrasing, ordered
pdf.set_font("ArabicBody", "", 7.2)
pdf.set_text_color(45,55,72)
pdf.set_xy(14, y)
pdf.multi_cell(182, 4.4, ar("مطور ويب بخبرة عملية واسعة في منظومة Cloudflare وقواعد البيانات وGitHub. أمتلك بيئة Sandbox سحابية وحاسوباً سحابياً جاهزاً، مما يمكّنني من تولي مسؤولية منصة كاملة من الفكرة إلى الإنتاج: التصميم، التطوير، إدارة البيانات، النشر، والمراقبة. أقود فريقاً من وكلاء الذكاء الاصطناعي (AS2) يعمل كفريق هندسي متكامل: تصميم المعمارية، كتابة الكود، المراجعة، الاختبار، والنشر المستمر."), align='R')
pdf.set_font("Latin", "", 4.8)
pdf.set_text_color(*STONE)
pdf.set_xy(14, y+14.5)
pdf.cell(182, 3.7, "End-to-End Ownership  •  Cloud Sandbox Ready  •  Production-Grade Engineering", align='C')
y += 20

pdf.set_font("ArabicHead", "", 8.5)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, y)
pdf.cell(80, 5, ar("لماذا أنا مختلف؟"), align='R')
pdf.set_font("Latin", "", 5.3)
pdf.set_text_color(*NAVY_LIGHT)
pdf.set_xy(14, y+1.5)
pdf.cell(80, 5, "WHY  ME", align='L')
pdf.set_draw_color(*NAVY)
pdf.line(14, y+9, 196, y+9)
y += 12
values = [
    (ar("بيئة سحابية جاهزة"), ar("أعمل من أي مكان. أجرّب، أبني، وأنشر مباشرة من المتصفح دون التقيد بجهاز محدد."), "01"),
    (ar("مسؤولية منصة كاملة"), ar("من الفكرة إلى الإنتاج: تصميم، برمجة، قواعد بيانات، Cloudflare، GitHub، والمتابعة."), "02"),
    (ar("فريق وكلاء ذكي متكامل"), ar("AS2 ليس أداة واحدة، بل فريق متكامل يخطط، يكتب، يراجع، ويختبر كمهندسين حقيقيين."), "03"),
]
for i, (title, desc, num) in enumerate(values):
    x = 14 + i*62
    pdf.set_font("Latin", "", 22)
    pdf.set_text_color(232,238,246)
    pdf.set_xy(x, y)
    pdf.cell(60, 9, num, align='C')
    pdf.set_font("ArabicHead", "", 7.2)
    pdf.set_text_color(*NAVY)
    pdf.set_xy(x, y+9)
    pdf.cell(60, 4, title, align='C')
    pdf.set_draw_color(*NAVY)
    pdf.line(x+25, y+14, x+35, y+14)
    pdf.set_font("ArabicBody", "", 6)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+2, y+16)
    pdf.multi_cell(56, 3.6, desc, align='C')
y += 26

pdf.set_font("ArabicHead", "", 8.5)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, y)
pdf.cell(100, 5, ar("المهارات التقنية — أتقن مختلف اللغات والتقنيات"), align='R')
pdf.set_font("Latin", "", 5.3)
pdf.set_text_color(*NAVY_LIGHT)
pdf.set_xy(14, y+1.5)
pdf.cell(100, 5, "TECH  STACK", align='L')
pdf.set_draw_color(*NAVY)
pdf.line(14, y+9, 196, y+9)
y += 13
badges = [
    ("JavaScript", False), ("TypeScript", False), ("Python", False), ("React", False), ("Next.js", False), ("Node.js", False), ("Hono", False), ("Cloudflare Workers", False),
    ("D1", False), ("KV", False), ("R2", False), ("Durable Objects", False), ("PostgreSQL", False), ("MySQL", False), ("SQLite", False),
    ("Git / GitHub", False), ("GitHub Actions", False), ("Bash / Shell", True), ("curl / jq", True), ("MCP", True), ("LangChain", True), ("CrewAI", False), ("OpenAI API", False),
]
bx, by = 14, y
for label, hot in badges:
    pdf.set_font("Latin", "", 5.6)
    w = pdf.get_string_width(label) + 6
    if bx + w > 196:
        bx = 14
        by += 6
    if hot:
        pdf.set_fill_color(*NAVY)
        pdf.set_text_color(255,255,255)
        pdf.set_draw_color(*NAVY)
    else:
        pdf.set_fill_color(255,255,255)
        pdf.set_text_color(*NAVY_SOFT)
        pdf.set_draw_color(*BORDER)
    pdf.rect(bx, by, w, 5, 'DF')
    pdf.set_xy(bx, by)
    pdf.cell(w, 5, label, align='C')
    bx += w + 2
by += 7
pdf.set_font("ArabicBody", "", 6)
pdf.set_text_color(*STONE)
pdf.set_xy(14, by)
pdf.cell(182, 3.7, ar("أتعامل باحتراف مع الشبكات والأنظمة عبر Bash و curl و jq — كمهندس بنية تحتية، لا كمستخدم أدوات فحسب."), align='C')
y = by + 7

pdf.set_font("ArabicHead", "", 8.5)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, y)
pdf.cell(80, 5, ar("الخبرة المهنية — Vito byte studio"), align='R')
pdf.set_font("Latin", "", 5.3)
pdf.set_text_color(*NAVY_LIGHT)
pdf.set_xy(14, y+1.5)
pdf.cell(80, 5, "EXPERIENCE", align='L')
pdf.set_draw_color(*NAVY)
pdf.line(14, y+9, 196, y+9)
y += 12
pdf.set_fill_color(*NAVY)
pdf.rect(14, y, 1.2, 14, 'F')
pdf.set_font("Latin", "", 7.7)
pdf.set_text_color(*NAVY)
pdf.set_xy(17, y)
pdf.cell(100, 4, "Founder & Engineering Lead  —  Vito byte studio", align='L')
pdf.set_font("ArabicBody", "", 6)
pdf.set_text_color(*NAVY_SOFT)
pdf.set_xy(17, y+5)
pdf.cell(100, 3.7, ar("فريق AS2 — وكلاء ذكاء اصطناعي يعملون كفريق هندسي حقيقي"), align='L')
pdf.set_font("Latin", "", 5.3)
pdf.set_text_color(*STONE)
pdf.set_xy(138, y+1)
pdf.cell(58, 3.7, "2024 — Present", align='R')
pdf.set_font("Latin", "", 4.8)
pdf.set_text_color(*STONE)
pdf.set_xy(138, y+5)
pdf.cell(58, 3.7, "Oran, Algeria  •  Remote  •  Cloud Sandbox", align='R')
y += 16
bullets = [
    ar("قيادة فريق AS2 من وكلاء الذكاء الاصطناعي كفريق هندسي متكامل: تصميم المعمارية، توزيع المهام، كتابة الكود، مراجعة الأكواد، الاختبار، والنشر المستمر."),
    ar("خبرة إنتاجية واسعة في Cloudflare (Workers, D1, KV, R2, Durable Objects, Queues) وإدارة قواعد البيانات وGitHub وسير عمل CI/CD."),
    ar("أمتلك بيئة Sandbox سحابية وحاسوباً سحابياً متكاملاً، أتولى من خلالهما مسؤولية المنصة بالكامل: من التأسيس إلى الإنتاج والمتابعة والتطوير المستمر."),
]
for b in bullets:
    pdf.set_fill_color(*NAVY)
    pdf.ellipse(15, y+1.5, 1.6, 1.6, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(15,y+1.5,1.6,1.6,'F')
    pdf.set_font("ArabicBody", "", 6.3)
    pdf.set_text_color(45,55,72)
    pdf.set_xy(18, y)
    pdf.multi_cell(176, 3.9, b, align='R')
    y += 6.5
y += 2

pdf.set_font("ArabicHead", "", 8.5)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, y)
pdf.cell(80, 5, ar("مشاريع حيّة على Cloudflare"), align='R')
pdf.set_font("Latin", "", 5.3)
pdf.set_text_color(*NAVY_LIGHT)
pdf.set_xy(14, y+1.5)
pdf.cell(80, 5, "SELECTED  WORK", align='L')
pdf.set_draw_color(*NAVY)
pdf.line(14, y+9, 196, y+9)
y += 12
projects = [
    ("NEXUS", "nexus.vitobytestudio.workers.dev", ar("منصة Workflow لوكلاء الذكاء الاصطناعي — تنسيق المهام، الأتمتة، ولوحة تحكم سحابية لإدارة العمليات المعقدة."), "Workers  •  D1  •  KV  •  MCP  •  React"),
    ("NAKSAB", "naksab.vitobytestudio.workers.dev", ar("منصة محتوى وسوق إلكتروني — بحث متقدم، فلاتر ذكية، إدارة شاملة، ونشر فوري عبر الحوسبة الطرفية."), "Next.js  •  D1  •  R2  •  GitHub"),
    ("AS2  WORKSPACE", "Private Workspace :8790", ar("مساحة عمل خاصة وفريق وكلاء متعاون كفريق هندسي متكامل — بيئة Sandbox متكاملة للعمل الجماعي."), "Sandbox  •  Shell  •  Agents  •  curl"),
]
for title, link, desc, stack in projects:
    pdf.set_font("Latin", "", 7.7)
    pdf.set_text_color(*NAVY)
    pdf.set_xy(14, y)
    pdf.cell(40, 4, title, align='L')
    pdf.set_font("Latin", "", 5.3)
    pdf.set_text_color(*NAVY_SOFT)
    pdf.set_xy(14, y+5)
    pdf.cell(40, 3.7, link, align='L')
    pdf.set_font("ArabicBody", "", 6)
    pdf.set_text_color(55,65,81)
    pdf.set_xy(60, y+1)
    pdf.multi_cell(90, 3.7, desc, align='R')
    pdf.set_font("Latin", "", 4.8)
    pdf.set_text_color(*STONE)
    pdf.set_xy(152, y+2)
    pdf.multi_cell(42, 3.7, stack, align='R')
    pdf.set_draw_color(*BORDER)
    pdf.line(14, y+11, 196, y+11)
    y += 14

pdf.set_draw_color(*BORDER)
pdf.line(14, 286.5, 196, 286.5)
pdf.set_font("ArabicBody", "", 4.8)
pdf.set_text_color(*STONE)
pdf.set_xy(14, 287.5)
pdf.cell(182, 3.7, ar("Amara Mohammed Zineddine  —  وهران، الجزائر  —  ‎+213 0777 845 635  —  متاح فوراً لتولي منصة كاملة"), align='C')
pdf.set_font("Latin", "", 4.3)
pdf.set_text_color(160,165,175)
pdf.set_xy(14, 290.5)
pdf.cell(182, 2, "PAGE  01 / 02  —  CLOUD SANDBOX READY  —  VITO BYTE STUDIO", align='C')

# PAGE 2
pdf.add_page()
pdf.set_fill_color(255,255,255)
pdf.rect(0,0,210,297,'F')
pdf.set_fill_color(*NAVY)
pdf.rect(0,0,210,1,'F')
pdf.set_font("Latin", "", 6)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, 7)
pdf.cell(80, 4, "AMARA M. ZINEDDINE", align='L')
pdf.set_font("ArabicBody", "", 6)
pdf.set_text_color(*STONE)
pdf.set_xy(120, 7)
pdf.cell(76, 4, ar("السيرة الذاتية — التفاصيل"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(14, 12, 196, 12)
y = 16.5
pdf.set_font("ArabicHead", "", 8.5)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, y)
pdf.cell(80, 5, ar("البنية التحتية — جاهز للعمل فوراً"), align='R')
pdf.set_font("Latin", "", 5.3)
pdf.set_text_color(*NAVY_LIGHT)
pdf.set_xy(14, y+1.5)
pdf.cell(80, 5, "INFRASTRUCTURE", align='L')
pdf.set_draw_color(*NAVY)
pdf.line(14, y+9, 196, y+9)
y += 13
infra = [
    (ar("خبير Cloudflare"), ar("Workers / Pages / D1 / KV / R2 / Durable Objects / Queues — خبرة إنتاجية فعلية بتركيز على الحوسبة الطرفية."), "01"),
    (ar("قواعد البيانات"), ar("PostgreSQL / MySQL / SQLite / D1 — تصميم، ترحيل، فهرسة، تحسين أداء، ونسخ احتياطي."), "02"),
    (ar("GitHub و CI/CD"), ar("Git / GitHub Actions / إدارة الفروع / مراجعة الكود — سير عمل احترافي للفرق."), "03"),
    (ar("بيئة سحابية متكاملة"), ar("حاسوب سحابي جاهز — أعمل وأجرّب وأنشر مباشرة من المتصفح دون التقيد بجهاز محدد."), "04"),
]
for i, (t, d, num) in enumerate(infra):
    x = 14 + (i%2)*94
    yy = y + (i//2)*22
    pdf.set_font("Latin", "", 13.5)
    pdf.set_text_color(232,238,246)
    pdf.set_xy(x, yy)
    pdf.cell(12, 8, num, align='L')
    pdf.set_font("ArabicHead", "", 7.2)
    pdf.set_text_color(*NAVY)
    pdf.set_xy(x+12, yy+1)
    pdf.cell(78, 4, t, align='R')
    pdf.set_font("ArabicBody", "", 6)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+12, yy+6)
    pdf.multi_cell(78, 3.7, d, align='R')
    if i%2==0:
        pdf.set_draw_color(*BORDER)
        pdf.line(x+94, yy+2, x+94, yy+16)
y += 46
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 92, 20, 'D')
pdf.set_font("ArabicHead", "", 7.2)
pdf.set_text_color(*NAVY)
pdf.set_xy(16, y+3)
pdf.cell(88, 4, ar("اللغات والتواصل"), align='R')
pdf.set_font("Latin", "", 4.8)
pdf.set_text_color(*STONE)
pdf.set_xy(16, y+8)
pdf.cell(88, 3.7, "Arabic (Native)  •  French (Fluent)  •  English (Technical Proficiency)", align='R')
pdf.set_font("ArabicBody", "", 5.3)
pdf.set_text_color(*STONE)
pdf.set_xy(16, y+12)
pdf.cell(88, 3.7, ar("ولغات البرمجة والأنظمة: Bash / Shell / curl / jq / Python / JavaScript / TypeScript"), align='R')
pdf.set_fill_color(*NAVY)
pdf.rect(16, y+16, 88, 3.7, 'F')
pdf.set_font("Latin", "", 5.3)
pdf.set_text_color(255,255,255)
pdf.set_xy(16, y+16)
pdf.cell(88, 3.7, "Bash  •  Shell  •  curl  •  jq  •  + All Programming Languages", align='C')
pdf.set_fill_color(*NAVY)
pdf.rect(110, y, 86, 20, 'F')
pdf.set_font("ArabicHead", "", 7.2)
pdf.set_text_color(255,255,255)
pdf.set_xy(112, y+3)
pdf.cell(82, 4, ar("متاح فوراً — أتكفل بمنصتك كاملة"), align='C')
pdf.set_font("Latin", "", 4.8)
pdf.set_text_color(220,230,245)
pdf.set_xy(112, y+8)
pdf.cell(82, 3.7, "Full Platform Ownership  •  Cloud Sandbox Ready", align='C')
pdf.set_font("ArabicBody", "", 5.3)
pdf.set_text_color(203,213,225)
pdf.set_xy(112, y+11.5)
pdf.cell(82, 3.7, ar("من التأسيس إلى الإنتاج دون الحاجة لفريق كبير"), align='C')
pdf.set_font("Latin", "", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(112, y+15)
pdf.cell(82, 3.7, "+213 0777 845 635  —  Contact Now", align='C')
y += 24
pdf.set_font("ArabicHead", "", 8.5)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, y)
pdf.cell(80, 5, ar("ماذا أقدم لشركتك؟"), align='R')
pdf.set_font("Latin", "", 5.3)
pdf.set_text_color(*NAVY_LIGHT)
pdf.set_xy(14, y+1.5)
pdf.cell(80, 5, "VALUE  PROPOSITION", align='L')
pdf.set_draw_color(*NAVY)
pdf.line(14, y+9, 196, y+9)
y += 12
offers = [
    (ar("تسليم سريع"), ar("بفضل Sandbox وفريق الوكلاء، أسلم نموذجاً أولياً خلال أيام لا أسابيع.")),
    (ar("جودة بمستوى الإنتاج"), ar("كود نظيف، اختبارات، وتكامل مستمر عبر Cloudflare وقواعد البيانات وGitHub.")),
    (ar("توفير في التكلفة"), ar("فريق ذكاء اصطناعي متكامل يغني عن توظيف فريق كبير بتكلفة ذكية.")),
    (ar("التزام شامل"), ar("أتكفل بالمنصة من جميع الجوانب — فريق واحد يغني عن فرق متعددة.")),
]
for i, (t, d) in enumerate(offers):
    x = 14 + (i%2)*94
    yy = y + (i//2)*16
    pdf.set_fill_color(*NAVY)
    pdf.ellipse(x, yy+2, 1.6, 1.6, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(x,yy+2,1.6,1.6,'F')
    pdf.set_font("ArabicHead", "", 7.2)
    pdf.set_text_color(*NAVY)
    pdf.set_xy(x+4, yy+1)
    pdf.cell(40, 4, t, align='R')
    pdf.set_draw_color(*BORDER)
    pdf.line(x+46, yy+2, x+46, yy+10)
    pdf.set_font("ArabicBody", "", 6)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+48, yy+1)
    pdf.multi_cell(44, 3.7, d, align='R')
y += 36
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 92, 18, 'D')
pdf.set_font("ArabicHead", "", 7.2)
pdf.set_text_color(*NAVY)
pdf.set_xy(16, y+3)
pdf.cell(88, 4, ar("التعليم والتكوين"), align='R')
pdf.set_font("ArabicBody", "", 6)
pdf.set_text_color(55,65,81)
pdf.set_xy(16, y+8)
pdf.multi_cell(88, 3.7, ar("علوم الحاسوب — جامعة وهران 1 أحمد بن بلة\nتكوين مستمر: Cloudflare Workers، وكلاء الذكاء الاصطناعي، وقواعد البيانات\nتعلم ذاتي مكثف مدعوم بمشاريع إنتاجية حيّة"), align='R')
pdf.set_draw_color(*BORDER)
pdf.rect(110, y, 86, 18, 'D')
pdf.set_font("ArabicHead", "", 7.2)
pdf.set_text_color(*NAVY)
pdf.set_xy(112, y+3)
pdf.cell(82, 4, ar("أعمال منشورة"), align='R')
pdf.set_font("Latin", "", 5.3)
pdf.set_text_color(*NAVY_SOFT)
pdf.set_xy(112, y+9)
pdf.cell(82, 3.7, "nexus.vitobytestudio.workers.dev", align='R')
pdf.set_xy(112, y+12)
pdf.cell(82, 3.7, "naksab.vitobytestudio.workers.dev", align='R')
pdf.set_xy(112, y+15)
pdf.cell(82, 3.7, "github.com/vitobytestudio/workflowvito", align='R')
y += 22
pdf.set_fill_color(*NAVY)
pdf.rect(14, y, 182, 14, 'F')
pdf.set_font("ArabicBody", "", 7.2)
pdf.set_text_color(255,255,255)
pdf.set_xy(14, y+2)
pdf.cell(182, 4, ar("أبحث عن فرصة أثبت فيها أن فريق وكلاء ذكاء اصطناعي يمكنه بناء منصة كاملة بجودة تضاهي فريقاً حقيقياً — امنحني التحدي وسأسلّم النتيجة"), align='C')
pdf.set_font("Latin", "", 4.8)
pdf.set_text_color(200,215,235)
pdf.set_xy(14, y+7)
pdf.cell(182, 3.7, "Ready to own your platform — From idea to production — Contact: +213 0777 845 635", align='C')
pdf.set_draw_color(*BORDER)
pdf.line(14, 286, 196, 286)
pdf.set_font("ArabicBody", "", 4.8)
pdf.set_text_color(*STONE)
pdf.set_xy(14, 287)
pdf.cell(182, 3.7, ar("أمارة محمد زين الدين — وهران، الجزائر — متاح فوراً — بيئة سحابية جاهزة"), align='C')
pdf.output(PDF_PATH)
print(f"Generated Navy Matte V4 {PDF_PATH} {os.path.getsize(PDF_PATH)}")

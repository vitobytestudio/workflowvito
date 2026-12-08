#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display

FONTS_DIR = os.path.join(os.path.dirname(__file__), "fonts")
PDF_PATH = os.path.join(os.path.dirname(__file__), "AS2-ONB-2026-01-Ilyass-chamali-PREMIUM.pdf")

# === MODERN PREMIUM PALETTE 2026 ===
# Deep ink + warm amber + cool-slate + soft cream — trendy, not classic navy/gold
INK = (15, 23, 42)          # slate-900 - main text / cover
INK_SOFT = (30, 41, 59)     # slate-800
AMBER = (245, 158, 11)      # amber-500 - primary accent
AMBER_LIGHT = (252, 211, 77) # amber-300
AMBER_BG = (255, 251, 235)  # amber-50
CREAM = (255, 251, 235)     # warm bg
STONE = (120, 113, 108)     # stone-500 muted
BORDER = (229, 231, 235)    # gray-200
LIGHT = (249, 250, 251)     # gray-50
SKY = (14, 165, 233)        # sky-500 secondary
EMERALD = (16, 185, 129)     # emerald-500
ROSE = (244, 63, 94)        # rose-500 for warnings
CARD_BORDER = (229, 231, 235)

def ar(text):
    if not text: return ""
    # Use reshape that keeps numbers/Latin, then bidi
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)

class PremiumPDF(FPDF):
    def __init__(self):
        super().__init__(orientation='P', unit='mm', format='A4')
        self.set_auto_page_break(auto=False)
        # Arabic premium: Amiri (elegant Naskh, full FE + bullets)
        self.add_font("Arabic", "", os.path.join(FONTS_DIR, "Amiri-Regular.ttf"), uni=True)
        self.add_font("Arabic", "B", os.path.join(FONTS_DIR, "Amiri-Bold.ttf"), uni=True)
        # Latin modern: Cairo Variable (geometric sans for branding, latin only)
        self.add_font("Latin", "", os.path.join(FONTS_DIR, "Cairo-Variable.ttf"), uni=True)
        self.add_font("Latin", "B", os.path.join(FONTS_DIR, "Cairo-Variable.ttf"), uni=True)
        # Symbols fallback: DejaVu for geometric icons
        self.add_font("Symbols", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", uni=True)
        self.add_font("Symbols", "B", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", uni=True)
        # For mixed we use Arabic (has latin fallback) but headings latin use Latin

    def header(self):
        # fpdf calls header automatically without args; we handle manually via header_manual
        return
    def header_manual(self, page_num, total):
        if page_num == 1:
            return
        self.set_fill_color(*LIGHT)
        self.rect(0, 0, 210, 12, 'F')
        self.set_font("Latin", "B", 6)
        self.set_text_color(*INK)
        self.set_xy(14, 3)
        self.cell(40, 3, "VITO BYTE STUDIO", align='L')
        self.set_font("Arabic", "", 5)
        self.set_text_color(*STONE)
        self.set_xy(14, 6.5)
        self.cell(40, 2.5, ar("حاضنة أعمال — وهران"), align='L')
        self.set_font("Latin", "", 5)
        self.set_text_color(*STONE)
        self.set_xy(150, 3)
        self.cell(46, 3, "AS2-ONB-2026-01", align='R')
        self.set_font("Arabic", "", 5)
        self.set_text_color(16,185,129)
        self.set_xy(150, 6.5)
        self.cell(46, 2.5, ar("• سارية — 21 نوفمبر 2026"), align='R')
        self.set_draw_color(*BORDER)
        self.line(14, 11, 196, 11)

    def footer_manual(self, page_num, total):
        self.set_draw_color(*BORDER)
        self.line(14, 287, 196, 287)
        self.set_font("Arabic", "", 5)
        self.set_text_color(*STONE)
        self.set_xy(14, 288)
        self.cell(182, 4, ar(f"المرجع AS2-ONB-2026-01  •  وثيقة سرية — Vito byte studio  •  صفحة {page_num} من {total}"), align='C')

pdf = PremiumPDF()

# ========== COVER - MODERN GLASS + CREAM ==========
pdf.add_page()
# Warm cream background with subtle amber gradient simulated via rectangles
pdf.set_fill_color(255, 251, 235) # CREAM
pdf.rect(0, 0, 210, 297, 'F')
# Top amber accent bar
pdf.set_fill_color(*AMBER)
pdf.rect(0, 0, 210, 3, 'F')
# Decorative soft blobs (large circles low opacity via light amber)
pdf.set_fill_color(254, 243, 199) # amber-100
pdf.ellipse(120, -30, 140, 140, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(120,-30,140,140,'F')
pdf.set_fill_color(224, 242, 254) # sky-100
pdf.ellipse(-40, 80, 120, 120, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(-40,80,120,120,'F')
pdf.set_fill_color(255, 251, 235)
pdf.ellipse(40, 180, 180, 180, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(40,180,180,180,'F')

# Header row cover
pdf.set_fill_color(255, 255, 255)
pdf.set_draw_color(*BORDER)
pdf.rect(14, 10, 182, 14, 'DF')
pdf.set_fill_color(*INK)
pdf.rect(16, 12, 9, 9, 'F')
pdf.set_font("Latin", "B", 7)
pdf.set_text_color(255,255,255)
pdf.set_xy(16, 12)
pdf.cell(9, 9, "V", align='C')
pdf.set_font("Latin", "B", 7)
pdf.set_text_color(*INK)
pdf.set_xy(27, 13)
pdf.cell(50, 4, "VITO BYTE STUDIO", align='L')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(*STONE)
pdf.set_xy(27, 17)
pdf.cell(50, 3, ar("حاضنة أعمال • استوديو تقني — وهران، الجزائر"), align='L')
# Badge
pdf.set_fill_color(*INK)
pdf.rect(148, 12, 46, 9, 'F')
pdf.set_font("Arabic", "", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(148, 12)
pdf.cell(46, 9, ar("المرجع  AS2-ONB-2026-01"), align='C')
pdf.set_fill_color(*EMERALD)
pdf.ellipse(190, 14, 3, 3, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(190,14,3,3,'F')

# Eyebrow pill - modern minimal
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(52, 42, 106, 8, 'DF')
pdf.set_font("Arabic", "", 6)
pdf.set_text_color(*STONE)
pdf.set_xy(52, 42)
pdf.cell(106, 8, ar("وثيقة رسمية — مسار التشغيل التقني والدخل المباشر"), align='C')
pdf.set_fill_color(*AMBER)
pdf.ellipse(54, 44.5, 3, 3, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(54,44.5,3,3,'F')
pdf.set_fill_color(*SKY)
pdf.ellipse(152, 44.5, 3, 3, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(152,44.5,3,3,'F')

# Main title - large elegant Arabic with Amiri
pdf.set_font("Arabic", "B", 26)
pdf.set_text_color(*INK)
pdf.set_xy(14, 56)
pdf.cell(182, 11, ar("وثيقة الانضمام"), align='C')
pdf.set_font("Arabic", "B", 26)
# Gradient effect simulated with two colors: use AMBER for second line
pdf.set_text_color(*AMBER)
pdf.set_xy(14, 70)
pdf.cell(182, 11, ar("والتشغيل التقني"), align='C')
pdf.set_font("Arabic", "", 8)
pdf.set_text_color(*STONE)
pdf.set_xy(14, 84)
pdf.cell(182, 5, ar("فريق AS2 — وكلاء الذكاء الاصطناعي  •  مرحلة التوسّع وإطلاق المشاريع"), align='C')
pdf.set_draw_color(*AMBER)
pdf.set_line_width(0.6)
pdf.line(92, 92, 118, 92)
pdf.set_line_width(0.2)

# Description - centered card white with shadow
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(22, 97, 166, 22, 'DF')
pdf.set_font("Arabic", "", 7)
pdf.set_text_color(71,85,105)
pdf.set_xy(26, 100)
pdf.multi_cell(158, 4.2, ar("وثيقة توظيف بعد اجتياز الاختبارات — تفتح للعضو مسارين متكاملين: دخل أساسي بالساعة بالدولار عبر Outlier AI و Alignerr بعد القبول، ومسار مشاريع AS2 بنظام الشراكة. بدون اقتطاع — ملكيتك 100%"), align='C')

# Member card - modern with left accent
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(14, 128, 182, 30, 'DF')
pdf.set_fill_color(*AMBER)
pdf.rect(14, 128, 2, 30, 'F')
pdf.set_fill_color(*INK)
pdf.rect(18, 134, 14, 14, 'F')
pdf.set_font("Latin", "B", 8)
pdf.set_text_color(255,255,255)
pdf.set_xy(18, 134)
pdf.cell(14, 14, "IC", align='C')
pdf.set_font("Latin", "B", 10)
pdf.set_text_color(*INK)
pdf.set_xy(35, 133)
pdf.cell(70, 5, "Ilyass chamali", align='L')
pdf.set_font("Arabic", "", 6)
pdf.set_text_color(*STONE)
pdf.set_xy(35, 139)
pdf.cell(70, 4, ar("Partner Software Developer — مطور برمجيات"), align='L')
pdf.set_font("Latin", "", 6)
pdf.set_text_color(*AMBER)
pdf.set_xy(35, 144)
pdf.cell(70, 4, "WEBSITE  •  SAAS  •  APPLICATION  |  FRONT-END  •  BACK-END  •  MOBILE", align='L')
# Right meta - clean
pdf.set_draw_color(*BORDER)
pdf.line(130, 131, 130, 155)
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(*STONE)
pdf.set_xy(132, 132)
pdf.cell(30, 3, ar("تاريخ الإصدار"), align='R')
pdf.set_font("Latin", "B", 7)
pdf.set_text_color(*INK)
pdf.set_xy(132, 136)
pdf.cell(30, 4, "21 NOV 2026", align='R')
pdf.set_fill_color(*INK)
pdf.rect(152, 141, 40, 7, 'F')
pdf.set_font("Latin", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(152, 141)
pdf.cell(40, 7, "AS2-ONB-2026-01", align='C')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(*STONE)
pdf.set_xy(132, 149)
pdf.cell(30, 3, ar("المملكة المغربية"), align='R')
pdf.set_font("Arabic", "", 6)
pdf.set_text_color(*INK)
pdf.set_xy(165, 149)
pdf.cell(15, 3, ar("المغرب"), align='R')

# Specs 3 cards - modern minimal with icons drawn as shapes
y0 = 166
for i, (title, desc, color) in enumerate([
    (ar("يضمن دخلاً فورياً"), ar("بعد القبول — مهام\nCoding & AI Evaluation"), AMBER),
    (ar("100% بدون عمولة"), ar("أرباحك تُحوّل مباشرة\nمن المنصة لحسابك"), EMERALD),
    (ar("حاضنة رسمية"), ar("Vito byte studio\nتأهيل • شفافية • أولوية"), SKY),
]):
    x = 14 + i*60
    pdf.set_fill_color(255,255,255)
    pdf.set_draw_color(*BORDER)
    pdf.rect(x, y0, 58, 32, 'DF')
    # top color line
    pdf.set_fill_color(*color)
    pdf.rect(x, y0, 58, 2, 'F')
    # icon circle drawn
    pdf.set_fill_color(*color)
    pdf.ellipse(x+24, y0+6, 10, 10, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(x+24,y0+6,10,10,'F')
    pdf.set_font("Latin", "B", 6)
    pdf.set_text_color(255,255,255)
    pdf.set_xy(x, y0+6)
    pdf.cell(58, 10, str(i+1), align='C')
    pdf.set_font("Arabic", "B", 7)
    pdf.set_text_color(*INK)
    pdf.set_xy(x, y0+18)
    pdf.cell(58, 4, title, align='C')
    pdf.set_font("Arabic", "", 5.5)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+2, y0+23)
    pdf.multi_cell(54, 3, desc, align='C')

# Confidential - minimal line
pdf.set_draw_color(*BORDER)
pdf.line(14, 210, 196, 210)
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(*STONE)
pdf.set_xy(14, 211)
pdf.cell(182, 4, ar("وثيقة سرية — مخصصة للعضو المذكور فقط  •  يُمنع مشاركتها خارج الفريق"), align='C')
pdf.set_font("Latin", "", 4)
pdf.set_text_color(148,163,184)
pdf.set_xy(14, 216)
pdf.cell(182, 3, "VITO BYTE STUDIO  •  CONFIDENTIAL  •  v1.0 — 21/11/2026", align='C')

# ========== PAGE 2 ==========
pdf.add_page()
pdf.header_manual(2, 4)

# Notice - modern amber left border
pdf.set_fill_color(*AMBER_BG)
pdf.rect(14, 14, 182, 16, 'F')
pdf.set_fill_color(*AMBER)
pdf.rect(14, 14, 3, 16, 'F')
pdf.set_draw_color(*BORDER)
pdf.rect(14, 14, 182, 16, 'D')
pdf.set_font("Arabic", "B", 7)
pdf.set_text_color(146,64,14)
pdf.set_xy(20, 16)
pdf.cell(170, 4, ar("تنويه قانوني — القبول والاستمرارية"), align='R')
pdf.set_font("Arabic", "", 5.5)
pdf.set_text_color(120,53,15)
pdf.set_xy(20, 20.5)
pdf.multi_cell(170, 3, ar("القبول والاستمرارية والأجر في كل منصة يخضع حصرياً لتقييمها المستقل واجتياز الاختبارات وتوفر المشاريع. دور Vito byte studio هو التأهيل والتوجيه ومراجعة السيرة — لا نضمن قبول المنصة ولا نتدخل في قراراتها."), align='R')

y = 34
# Section 01 header - modern with number pill
pdf.set_fill_color(*INK)
pdf.rect(14, y, 10, 7, 'F')
pdf.set_font("Latin", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(14, y)
pdf.cell(10, 7, "01", align='C')
pdf.set_font("Arabic", "B", 9)
pdf.set_text_color(*INK)
pdf.set_xy(26, y)
pdf.cell(100, 7, ar("هيكل العمل ومسار الدخل الأساسي"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(26, y+7.5, 196, y+7.5)
y += 10
pdf.set_font("Arabic", "", 6)
pdf.set_text_color(*STONE)
pdf.set_fill_color(*LIGHT)
pdf.rect(14, y, 182, 10, 'F')
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 182, 10, 'D')
pdf.set_xy(16, y+1)
pdf.multi_cell(178, 3.2, ar("يعتمد فريق AS2 نموذجاً مزدوجاً يهدف إلى تمكين العضو من فرصة دخل مستقل بالدولار بعد اجتياز التقييم، مع حفظ كامل حقوقه في مشاريع الفريق المستقبلية."), align='R')
y += 13

# Dual cards - redesigned with better spacing
# Left amber accent card
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 89, 42, 'DF')
pdf.set_fill_color(*INK)
pdf.rect(14, y, 89, 2, 'F')
pdf.set_fill_color(*AMBER)
pdf.rounded_rect = None  # dummy
pdf.set_fill_color(*AMBER_BG)
pdf.rect(16, y+4, 28, 5, 'F')
pdf.set_font("Arabic", "B", 5)
pdf.set_text_color(*AMBER)
pdf.set_xy(16, y+4)
pdf.cell(28, 5, ar("المسار الأساسي"), align='C')
pdf.set_font("Arabic", "B", 7)
pdf.set_text_color(*INK)
pdf.set_xy(16, y+11)
pdf.cell(85, 4, ar("الدخل بالساعة — Outlier AI و Alignerr"), align='R')
pdf.set_font("Arabic", "", 6)
pdf.set_text_color(100,116,139)
pdf.set_xy(16, y+16)
pdf.cell(85, 3, ar("مهام تدريب وتقييم نماذج الذكاء الاصطناعي البرمجية"), align='R')
pdf.set_font("Arabic", "", 5.5)
pdf.set_text_color(*INK_SOFT)
pdf.set_xy(16, y+20)
pdf.multi_cell(85, 3, ar("• Coding & AI Evaluation — كتابة حلول، مراجعة أكواد، وتبريرات بالإنجليزية\n• تأهيل وتوجيه تقني بناءً على خبرة الفريق للعمل بعد القبول المستقل\n• يضمن دخلاً فورياً عند بدء المهام — بالساعة، بالدولار حسب شروط المنصة"), align='R')
# highlight bottom
pdf.set_fill_color(*AMBER)
pdf.rect(16, y+37, 85, 3, 'F')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(255,255,255)
pdf.set_xy(16, y+37)
pdf.cell(85, 3, ar("التسجيل في المنصتين يضاعف فرص المهام"), align='C')

# Right card light
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(107, y, 89, 42, 'DF')
pdf.set_fill_color(*LIGHT)
pdf.rect(107, y, 89, 2, 'F')
pdf.set_fill_color(224,242,254)
pdf.rect(165, y+4, 28, 5, 'F')
pdf.set_font("Arabic", "B", 5)
pdf.set_text_color(*SKY)
pdf.set_xy(165, y+4)
pdf.cell(28, 5, ar("المسار الثاني"), align='C')
pdf.set_font("Arabic", "B", 7)
pdf.set_text_color(*INK)
pdf.set_xy(109, y+11)
pdf.cell(85, 4, ar("مشاريع الفريق — AS2 Projects"), align='R')
pdf.set_font("Arabic", "", 6)
pdf.set_text_color(*SKY)
pdf.set_xy(109, y+16)
pdf.cell(85, 3, ar("Revenue Share  /  الأجر بالمهمة"), align='R')
pdf.set_font("Arabic", "", 5.5)
pdf.set_text_color(*INK_SOFT)
pdf.set_xy(109, y+20)
pdf.multi_cell(85, 3, ar("• مهام تطويرية محددة أو مشاريع عملاء داخل الفريق\n• بنظام الشراكة والنسبة أو الأجر بالمهمة — اتفاق مسبق مكتوب\n• دون إلزام بدوام يومي غير مدفوع — كل مهمة باتفاق مستقل"), align='R')
pdf.set_fill_color(*EMERALD)
pdf.rect(109, y+37, 85, 3, 'F')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(255,255,255)
pdf.set_xy(109, y+37)
pdf.cell(85, 3, ar("أولوية للأعضاء المؤهلين عند توفر المشاريع"), align='C')

y += 45
pdf.set_fill_color(236,253,245)
pdf.set_draw_color(167,243,208)
pdf.rect(14, y, 182, 10, 'DF')
pdf.set_fill_color(*EMERALD)
pdf.ellipse(17, y+2, 6, 6, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(17,y+2,6,6,'F')
pdf.set_font("Latin", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(17, y+2)
pdf.cell(6, 6, "100%", align='C')
pdf.set_font("Arabic", "B", 6.5)
pdf.set_text_color(6,95,70)
pdf.set_xy(26, y+1)
pdf.cell(80, 4, ar("ملكية الأرباح 100% — بدون عمولة"), align='R')
pdf.set_font("Arabic", "", 5.5)
pdf.set_text_color(4,120,87)
pdf.set_xy(26, y+5.5)
pdf.cell(152, 3, ar("لا تقتطع إدارة AS2 أي نسبة — تُحوّل مستحقاتك مباشرة من المنصة إلى حسابك البنكي أو محفظتك حسب شروط كل منصة."), align='R')

y += 13
pdf.set_fill_color(*INK)
pdf.rect(14, y, 10, 7, 'F')
pdf.set_font("Latin", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(14, y)
pdf.cell(10, 7, "02", align='C')
pdf.set_font("Arabic", "B", 9)
pdf.set_text_color(*INK)
pdf.set_xy(26, y)
pdf.cell(120, 7, ar("المتطلبات التقنية والمهنية الكاملة"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(26, y+7.5, 196, y+7.5)
y += 10
pdf.set_fill_color(*AMBER_BG)
pdf.set_draw_color(252,211,77)
pdf.rect(14, y, 182, 6, 'DF')
pdf.set_font("Arabic", "", 5.5)
pdf.set_text_color(146,64,14)
pdf.set_xy(14, y)
pdf.cell(182, 6, ar("لزيادة فرص القبول في Outlier AI و Alignerr — يوصى باستيفاء التالي قبل التسجيل"), align='C')
y += 9

# 3 cards - cleaner
for idx, (title, subtitle, points, col) in enumerate([
    ("المتطلبات البرمجية", "لغة واحدة بإتقان عملي", [
        "إتقان Python أو JavaScript/TypeScript أو C++ أو تطوير الويب",
        "قراءة الأكواد، Debugging، حلول نظيفة مشروحة",
        "ملاءم لتخصصك: Website / SaaS / Application"
    ], (14,165,233)),
    ("المتطلبات اللغوية", "إنجليزية تقنية + ميزة", [
        "إنجليزية تقنية للتعليمات وكتابة Justifications",
        "ميزة: العربية والفرنسية — منافسة أقل",
        "الدقة اللغوية = تقييم أعلى"
    ], (245,158,11)),
    ("السيرة الذاتية", "CV احترافي بالإنجليزية", [
        "PDF يبرز المشاريع والمهارات التقنية",
        "مراجعة مجانية من AS2 قبل التقديم",
        "CV قوي = قبول أسرع"
    ], (168,85,247)),
]):
    x = 14 + idx*60
    pdf.set_fill_color(255,255,255)
    pdf.set_draw_color(*BORDER)
    pdf.rect(x, y, 58, 30, 'DF')
    pdf.set_fill_color(*col)
    pdf.rect(x, y, 58, 1.5, 'F')
    # icon
    pdf.set_fill_color(*col)
    pdf.ellipse(x+24, y+4, 10, 6, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(x+24,y+4,10,6,'F')
    pdf.set_font("Latin", "B", 6)
    pdf.set_text_color(255,255,255)
    pdf.set_xy(x, y+4)
    pdf.cell(58, 6, str(idx+1), align='C')
    pdf.set_font("Arabic", "B", 6)
    pdf.set_text_color(*INK)
    pdf.set_xy(x, y+11)
    pdf.cell(58, 4, ar(title), align='C')
    pdf.set_font("Arabic", "", 4.5)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x, y+15)
    pdf.cell(58, 2.5, ar(subtitle), align='C')
    pdf.set_font("Arabic", "", 5)
    pdf.set_text_color(55,65,81)
    py = y+18.5
    for p in points:
        pdf.set_xy(x+2, py)
        pdf.cell(54, 3, ar("• " + p), align='R')
        py += 3.5

y += 33
# Tech bar
pdf.set_fill_color(249,250,251)
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 89, 12, 'DF')
pdf.set_fill_color(*INK)
pdf.ellipse(16, y+3, 6, 6, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(16,y+3,6,6,'F')
pdf.set_font("Arabic", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(16, y+3)
pdf.cell(6, 6, "PC", align='C')
pdf.set_font("Arabic", "B", 6)
pdf.set_text_color(*INK)
pdf.set_xy(24, y+2)
pdf.cell(60, 4, ar("حاسوب حديث + Chrome / Edge"), align='R')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(*STONE)
pdf.set_xy(24, y+6)
pdf.cell(60, 3, ar("اتصال مستقر من المغرب"), align='R')

pdf.set_fill_color(254,242,242)
pdf.set_draw_color(252,165,165)
pdf.rect(107, y, 89, 12, 'DF')
pdf.set_fill_color(*ROSE)
pdf.ellipse(109, y+3, 6, 6, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(109,y+3,6,6,'F')
pdf.set_font("Latin", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(109, y+3)
pdf.cell(6, 6, "!", align='C')
pdf.set_font("Arabic", "B", 6)
pdf.set_text_color(159,18,57)
pdf.set_xy(117, y+2)
pdf.cell(70, 4, ar("حظر VPN / Proxy"), align='R')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(159,18,57)
pdf.set_xy(117, y+6)
pdf.cell(70, 3, ar("IP مغربي ثابت — VPN = تعليق"), align='R')

y += 15
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 182, 12, 'DF')
pdf.set_fill_color(*INK)
pdf.ellipse(16, y+3, 6, 6, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(16,y+3,6,6,'F')
pdf.set_font("Arabic", "B", 5)
pdf.set_text_color(255,255,255)
pdf.set_xy(16, y+3)
pdf.cell(6, 6, "ID", align='C')
pdf.set_font("Arabic", "B", 6)
pdf.set_text_color(*INK)
pdf.set_xy(24, y+2)
pdf.cell(150, 4, ar("توثيق الهوية KYC — فحص مباشر"), align='R')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(*STONE)
pdf.set_xy(24, y+6.5)
pdf.multi_cell(150, 3, ar("CNIE أو جواز سفر ساري + Liveness Check — الاسم في المنصة يجب أن يطابق الوثيقة حرفياً."), align='R')

pdf.footer_manual(2, 4)

# ========== PAGE 3 ==========
pdf.add_page()
pdf.header_manual(3, 4)
y = 14
pdf.set_fill_color(*INK)
pdf.rect(14, y, 10, 7, 'F')
pdf.set_font("Latin", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(14, y)
pdf.cell(10, 7, "03", align='C')
pdf.set_font("Arabic", "B", 9)
pdf.set_text_color(*INK)
pdf.set_xy(26, y)
pdf.cell(120, 7, ar("شروط العمل وبروتوكول حماية الحساب"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(26, y+7.5, 196, y+7.5)
y += 10
pdf.set_font("Arabic", "", 6)
pdf.set_text_color(*STONE)
pdf.set_fill_color(*LIGHT)
pdf.rect(14, y, 182, 7, 'F')
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 182, 7, 'D')
pdf.set_xy(16, y+1)
pdf.cell(178, 5, ar("المنصتان تراقبان بالذكاء الاصطناعي — أي مخالفة = إغلاق تلقائي وتجميد أرباح."), align='C')
y += 10

for idx, (title, desc, col, bg) in enumerate([
    ("حساب واحد فقط", "يُمنع فتح أكثر من حساب أو مشاركة بيانات الدخول.", (244,63,94), (255,241,242)),
    ("حظر AI والنسخ", "يُمنع توليد الإجابات بأدوات AI خارجية أو نسخ الأكواد.", (245,158,11), (255,251,235)),
    ("حظر Time Padding", "يُمنع إطالة وقت المهمة عمداً — الفوترة بالوقت الحقيقي.", (14,165,233), (240,249,255)),
]):
    x = 14 + idx*60
    pdf.set_fill_color(*bg)
    pdf.set_draw_color(*col)
    pdf.rect(x, y, 58, 20, 'DF')
    pdf.set_fill_color(*col)
    pdf.ellipse(x+24, y+3, 10, 7, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(x+24,y+3,10,7,'F')
    pdf.set_font("Latin", "B", 6)
    pdf.set_text_color(255,255,255)
    pdf.set_xy(x, y+3)
    pdf.cell(58, 7, str(idx+1), align='C')
    pdf.set_font("Arabic", "B", 6)
    pdf.set_text_color(*col)
    pdf.set_xy(x, y+11)
    pdf.cell(58, 3.5, ar(title), align='C')
    pdf.set_font("Arabic", "", 5)
    pdf.set_text_color(55,65,81)
    pdf.set_xy(x+2, y+15)
    pdf.multi_cell(54, 2.8, ar(desc), align='C')

y += 23
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(252,165,165)
pdf.rect(14, y, 182, 7, 'DF')
pdf.set_font("Arabic", "", 5.5)
pdf.set_text_color(159,18,57)
pdf.set_xy(14, y)
pdf.cell(182, 7, ar("تحذير: خلل واحد (VPN / حساب مكرر / نسخ / Time Padding) قد يؤدي لتعليق دائم وفقدان الأرباح المعلقة."), align='C')

y += 11
pdf.set_fill_color(*INK)
pdf.rect(14, y, 10, 7, 'F')
pdf.set_font("Latin", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(14, y)
pdf.cell(10, 7, "04", align='C')
pdf.set_font("Arabic", "B", 9)
pdf.set_text_color(*INK)
pdf.set_xy(26, y)
pdf.cell(120, 7, ar("إدارة توفر المهام وقنوات السحب — المغرب"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(26, y+7.5, 196, y+7.5)
y += 10
pdf.set_font("Arabic", "B", 7)
pdf.set_text_color(*INK)
pdf.set_xy(14, y)
pdf.cell(80, 5, ar("قنوات السحب المعتمدة"), align='R')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(*STONE)
pdf.set_fill_color(*LIGHT)
pdf.rect(120, y, 76, 5, 'DF')
pdf.set_xy(120, y)
pdf.cell(76, 5, ar("الدفع بالدولار › تحويل للدرهم"), align='C')
y += 7

# Table modern - header
pdf.set_fill_color(*INK)
pdf.rect(14, y, 182, 6, 'F')
headers = ["المنصة", "طريقة السحب الرسمية", "التفاصيل للمغرب", "التوقيت"]
widths = [30, 60, 64, 28]
x = 14
pdf.set_font("Arabic", "B", 5.5)
pdf.set_text_color(255,255,255)
for w, h in zip(widths, headers):
    pdf.set_xy(x, y)
    pdf.cell(w, 6, ar(h), align='C')
    # vertical divider
    if x != 14:
        pdf.set_draw_color(45,55,72)
        pdf.line(x, y, x, y+6)
    x += w
y += 6

# Rows
rows = [
    ["Outlier AI", "PayPal أو AirTM — تُحوّل مباشرة من المنصة", "CIH Code 30 أو Mastercard — AirTM مرونة أعلى للمغرب", "أسبوعي\nالثلاثاء/الأربعاء"],
    ["Alignerr", "Deel — دفع موحد وموثق", "RIB/SWIFT: CIH / التجاري وفا / Bank of Africa أو PayPal — الاسم يطابق الوثيقة", "شهري\nحسب Deel"],
]
for ri, row in enumerate(rows):
    bg = (255,255,255) if ri%2==0 else (249,250,251)
    pdf.set_fill_color(*bg)
    pdf.set_draw_color(*BORDER)
    pdf.rect(14, y, 182, 12, 'DF')
    x = 14
    for ci, (w, txt) in enumerate(zip(widths, row)):
        pdf.set_font("Latin" if ci==0 else "Arabic", "B" if ci==0 else "", 5.5 if "\n" not in txt else 5)
        pdf.set_text_color(*INK if ci==0 else (55,65,81))
        # tag for first col
        if ci == 0:
            pdf.set_xy(x, y+1)
            pdf.cell(w, 4, txt, align='C')
            # small pill
            pdf.set_fill_color(*AMBER if "Outlier" in txt else (224,242,254))
            pdf.set_draw_color(*AMBER if "Outlier" in txt else SKY)
            lab = ar("Outlier") if "Outlier" in txt else ar("Alignerr")
            # simplify: just text
        else:
            pdf.set_xy(x+1, y+1)
            pdf.multi_cell(w-2, 2.8, ar(txt), align='C' if "\n" in txt else 'R')
        if x != 14:
            pdf.set_draw_color(*BORDER)
            pdf.line(x, y, x, y+12)
        x += w
    y += 12

y += 2
pdf.set_fill_color(249,250,251)
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 182, 9, 'DF')
pdf.set_font("Arabic", "", 5)
pdf.set_text_color(*STONE)
pdf.set_xy(16, y+1)
pdf.multi_cell(178, 3, ar("نصيحة: افتح CIH Bank Code 30 + فعّل PayPal مغربي. للـ SWIFT اطلب RIB الدولي. التسجيل في المنصتين معاً هو أفضل إدارة للتوفر."), align='R')

y += 12
pdf.set_fill_color(*INK)
pdf.rect(14, y, 10, 7, 'F')
pdf.set_font("Latin", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(14, y)
pdf.cell(10, 7, "05", align='C')
pdf.set_font("Arabic", "B", 9)
pdf.set_text_color(*INK)
pdf.set_xy(26, y)
pdf.cell(120, 7, ar("التزامات فريق AS2"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(26, y+7.5, 196, y+7.5)
y += 10
for idx, (title, desc) in enumerate([
    ("تأهيل شامل", "CV + تحضير اختبارات\n+ أفضل الممارسات"),
    ("شفافية 100%", "أرباحك حقك — تُدفع\nمباشرة دون وساطة"),
    ("أولوية المشاريع", "أولوية لمهام AS2\nالمدفوعة"),
    ("السرية والملكية", "حفظ سرية الأكواد\nوالخطط الداخلية"),
]):
    x = 14 + idx*44
    if idx>0: x += idx*1
    pdf.set_fill_color(255,255,255)
    pdf.set_draw_color(*BORDER)
    pdf.rect(x, y, 44, 20, 'DF')
    pdf.set_fill_color(*[ (224,242,254), (236,253,245), (255,251,235), (243,232,255) ][idx])
    pdf.ellipse(x+18, y+3, 8, 6, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(x+18,y+3,8,6,'F')
    pdf.set_font("Latin", "B", 5)
    pdf.set_text_color(*INK)
    pdf.set_xy(x, y+3)
    pdf.cell(44, 6, str(idx+1), align='C')
    pdf.set_font("Arabic", "B", 5.5)
    pdf.set_text_color(*INK)
    pdf.set_xy(x, y+10)
    pdf.cell(44, 3, ar(title), align='C')
    pdf.set_font("Arabic", "", 4.5)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+1, y+13.5)
    pdf.multi_cell(42, 2.5, ar(desc), align='C')

pdf.footer_manual(3, 4)

# ========== PAGE 4 SIGNATURE ==========
pdf.add_page()
pdf.header_manual(4, 4)
y = 14
pdf.set_fill_color(*INK)
pdf.rect(14, y, 10, 7, 'F')
pdf.set_font("Latin", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(14, y)
pdf.cell(10, 7, "06", align='C')
pdf.set_font("Arabic", "B", 9)
pdf.set_text_color(*INK)
pdf.set_xy(26, y)
pdf.cell(120, 7, ar("الاعتماد والتوقيع"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(26, y+7.5, 196, y+7.5)
y += 12
# Two boxes
for col_idx, (title, subtitle, accent) in enumerate([
    ("اعتماد إدارة AS2 — Vito byte studio", "الجهة الحاضنة — وهران، الجزائر", AMBER),
    ("موافقة العضو الشريك", "Ilyass chamali — المملكة المغربية", SKY),
]):
    x = 14 + col_idx*94
    pdf.set_fill_color(255,255,255)
    pdf.set_draw_color(*BORDER)
    pdf.rect(x, y, 88, 48, 'DF')
    pdf.set_fill_color(*accent)
    pdf.rect(x, y, 88, 2, 'F')
    pdf.set_font("Arabic", "B", 6.5)
    pdf.set_text_color(*INK)
    pdf.set_xy(x+2, y+5)
    pdf.cell(84, 4, ar(title), align='C')
    pdf.set_font("Arabic", "", 5)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+2, y+10)
    pdf.cell(84, 3, ar(subtitle), align='C')
    pdf.set_font("Arabic", "", 5)
    pdf.set_text_color(55,65,81)
    pdf.set_xy(x+4, y+18)
    pdf.cell(30, 4, ar("الاسم والصفة:"), align='R')
    pdf.set_draw_color(*BORDER)
    pdf.line(x+36, y+22, x+84, y+22)
    pdf.set_xy(x+4, y+24)
    pdf.cell(30, 4, ar("التوقيع والختم:"), align='R')
    pdf.line(x+36, y+28, x+84, y+28)
    # stamp / placeholder
    if col_idx == 0:
        pdf.set_draw_color(*AMBER)
        pdf.ellipse(x+34, y+31, 20, 14, 'D') if hasattr(pdf, 'ellipse') else pdf.rect(x+34,y+31,20,14,'D')
        pdf.set_font("Latin", "B", 5)
        pdf.set_text_color(*INK)
        pdf.set_xy(x+34, y+33)
        pdf.cell(20, 4, "VITO BYTE", align='C')
        pdf.set_xy(x+34, y+36)
        pdf.cell(20, 3, "STUDIO", align='C')
        pdf.set_font("Latin", "", 4)
        pdf.set_text_color(*AMBER)
        pdf.set_xy(x+34, y+39)
        pdf.cell(20, 3, "AS2 • 2026", align='C')
    else:
        pdf.set_draw_color(*BORDER)
        pdf.rect(x+34, y+31, 20, 14, 'D')
        pdf.set_font("Arabic", "", 5)
        pdf.set_text_color(*STONE)
        pdf.set_xy(x+34, y+31)
        pdf.cell(20, 14, ar("مكان\nالتوقيع"), align='C')
    pdf.set_font("Arabic", "", 4)
    pdf.set_text_color(*STONE)
    pdf.set_xy(x+4, y+45)
    pdf.cell(80, 2, ar("نسخة واحدة لكل طرف — التوقيع يعني قبول الشروط أعلاه"), align='C')

y += 52
pdf.set_fill_color(*INK)
pdf.rect(14, y, 182, 10, 'F')
pdf.set_font("Arabic", "", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(14, y)
pdf.cell(182, 10, ar("لأي استفسار فريق Vito byte studio في الخدمة — عبر القناة الرسمية لفريق AS2  •  هذه الوثيقة لا تطلب أي رسوم"), align='C')
y += 13
pdf.set_font("Arabic", "", 4.5)
pdf.set_text_color(*STONE)
pdf.set_xy(14, y)
pdf.cell(182, 3, ar("وثيقة داخلية سرية — يُمنع مشاركتها خارج الفريق  •  Vito byte studio — وهران  •  إصدار 2.0 — 21/11/2026"), align='C')

pdf.footer_manual(4,4)
pdf.output(PDF_PATH)
print(f"Generated {PDF_PATH} {os.path.getsize(PDF_PATH)} bytes")

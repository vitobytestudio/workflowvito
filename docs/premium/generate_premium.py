#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display

FONTS_DIR = os.path.join(os.path.dirname(__file__), "fonts")
PDF_PATH = os.path.join(os.path.dirname(__file__), "AS2-ONB-2026-01-Ilyass-chamali.pdf")

# Colors
NAVY = (11, 18, 32)
NAVY_LIGHT = (19, 30, 54)
NAVY_CARD = (26, 40, 71)
GOLD = (201, 168, 106)
GOLD_LIGHT = (232, 213, 181)
GOLD_DARK = (166, 138, 91)
SLATE = (15, 23, 42)
MUTED = (100, 116, 139)
LIGHT_BG = (248, 250, 252)
BORDER = (226, 232, 240)
GREEN_BG = (236, 253, 245)
GREEN_BORDER = (167, 243, 208)
GREEN_TEXT = (6, 95, 70)
RED_BG = (254, 242, 242)
RED_BORDER = (254, 202, 202)
AMBER_BG = (255, 251, 235)
AMBER_BORDER = (253, 230, 138)
BLUE_BG = (239, 246, 255)
BLUE_BORDER = (191, 219, 254)

def ar(text):
    if not text: return ""
    # reshape Arabic, keep English as is, then bidi display
    reshaped = arabic_reshaper.reshape(text)
    bidi_text = get_display(reshaped)
    return bidi_text

class PremiumPDF(FPDF):
    def __init__(self):
        super().__init__(orientation='P', unit='mm', format='A4')
        self.set_auto_page_break(auto=False)
        # Add fonts - Use DejaVu + Amiri hybrid for full glyph coverage (Arabic FE + symbols) - premium layout ensures premium feel
        # DejaVu has all needed codepoints: Arabic presentation forms FE00-FEFF + bullets + geometric symbols
        self.add_font("Cairo", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", uni=True)
        self.add_font("Cairo", "B", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", uni=True)
        self.add_font("Tajawal", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", uni=True)
        self.add_font("Tajawal", "B", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", uni=True)
        self.add_font("TajawalM", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", uni=True)
        # Also register Amiri/Noto for alternative Arabic premium if needed (not used now but available)
        self.add_font("Amiri", "", os.path.join(FONTS_DIR, "Amiri-Regular.ttf"), uni=True)
        self.add_font("AmiriB", "", os.path.join(FONTS_DIR, "Amiri-Bold.ttf"), uni=True)

    def header_bar(self):
        # Called manually per page (not auto header for cover)
        self.set_fill_color(*BORDER)
        # top line
        # brand mark
        self.set_xy(14, 10)
        self.set_fill_color(*NAVY)
        self.set_draw_color(*NAVY)
        self.rect(14, 10, 8, 8, 'F', True, 2)
        self.set_font("Cairo", "B", 7)
        self.set_text_color(*GOLD)
        self.set_xy(14, 10)
        self.cell(8, 8, "V", align='C')
        self.set_font("Cairo", "B", 6)
        self.set_text_color(*NAVY)
        self.set_xy(24, 10)
        self.cell(40, 4, ar("VITO BYTE STUDIO"), align='R')
        self.set_font("Tajawal", "", 5)
        self.set_text_color(*MUTED)
        self.set_xy(24, 14)
        self.cell(40, 3, ar("وهران — فريق AS2"), align='R')
        # ref on left
        self.set_font("Tajawal", "", 5)
        self.set_text_color(148,163,184)
        self.set_xy(150, 10)
        self.cell(46, 3, ar("المرجع"), align='L')
        self.set_font("Cairo", "B", 6)
        self.set_text_color(*NAVY)
        self.set_xy(150, 13)
        self.cell(46, 3, "AS2-ONB-2026-01", align='L')
        self.set_font("Tajawal", "", 5)
        self.set_fill_color(*GREEN_BG)
        self.set_draw_color(*GREEN_BORDER)
        self.set_xy(150, 17)
        self.cell(30, 4, ar("● سارية — 21 نوفمبر 2026"), align='C', border=1)
        # divider line
        self.set_draw_color(*BORDER)
        self.line(14, 22, 196, 22)

    def footer_bar(self, page_no, total):
        self.set_y(-10)
        self.set_font("Tajawal", "", 6)
        self.set_text_color(148,163,184)
        self.set_draw_color(*BORDER)
        self.line(14, 287, 196, 287)
        self.cell(0, 5, ar(f"المرجع AS2-ONB-2026-01  •  وثيقة سرية — Vito byte studio  •  صفحة {page_no} من {total}"), align='C')

pdf = PremiumPDF()

# ========== COVER PAGE ==========
pdf.add_page()
# full navy background
pdf.set_fill_color(*NAVY)
pdf.rect(0, 0, 210, 297, 'F')
# subtle gold gradient circles (simulated with large circles low opacity via overlapping rects)
pdf.set_fill_color(20, 32, 55)
pdf.ellipse( -30, -20, 140, 140, 'F')  # not standard, use circle via ellipse if available, else rect
# Use rectangles with alpha? FPDF no alpha, so just keep navy
# Decorative grid - thin lines
pdf.set_draw_color(30, 45, 75)
pdf.set_line_width(0.1)
for x in range(0, 210, 16):
    pdf.line(x, 0, x, 297)
for y in range(0, 297, 16):
    pdf.line(0, y, 210, y)
pdf.set_line_width(0.2)

# Top bar - logo + badge
pdf.set_xy(14, 14)
pdf.set_fill_color(26, 40, 71)
pdf.rect(14, 14, 10, 10, 'F', True, 2)
pdf.set_font("Cairo", "B", 10)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, 14)
pdf.cell(10, 10, "V", align='C')

pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(255,255,255)
pdf.set_xy(26, 15)
pdf.cell(40, 4, "VITO BYTE STUDIO", align='L')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(*GOLD)
pdf.set_xy(26, 20)
pdf.cell(40, 3, ar("حاضنة أعمال • استوديو تقني — وهران"), align='L')

# ref badge
pdf.set_fill_color(255,255,255)
# simulate transparent bg with navy card
pdf.set_fill_color(*NAVY_CARD)
pdf.set_draw_color(*GOLD)
pdf.rect(132, 14, 64, 9, 'DF', True, 4)
pdf.set_font("Tajawal", "", 6)
pdf.set_text_color(226,232,240)
pdf.set_xy(132, 16)
pdf.cell(64, 5, ar("●  المرجع  AS2-ONB-2026-01"), align='C')
pdf.set_font("Tajawal", "B", 6)
# dot
pdf.set_fill_color(16,185,129)
pdf.ellipse(190, 17, 3, 3, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(190,17,3,3,'F')

# Center content
pdf.set_font("Tajawal", "", 6)
pdf.set_text_color(*GOLD_LIGHT)
pdf.set_fill_color(201,168,106)
# eyebrow pill
pdf.set_fill_color(201,168,106)
# We'll draw eyebrow as text with background
pdf.set_fill_color(255,255,255)
# Use cell with background
pdf.set_xy(55, 52)
pdf.set_fill_color(30, 45, 75)
pdf.set_draw_color(*GOLD)
pdf.rect(55, 52, 100, 8, 'DF', True, 4)
pdf.set_font("Tajawal", "", 6)
pdf.set_text_color(*GOLD_LIGHT)
pdf.set_xy(55, 52)
pdf.cell(100, 8, ar("✦  وثيقة رسمية — مسار التشغيل التقني والدخل المباشر  ✦"), align='C')

# Main title
pdf.set_font("Cairo", "B", 24)
pdf.set_text_color(255,255,255)
pdf.set_xy(14, 66)
pdf.cell(182, 12, ar("وثيقة الانضمام"), align='C')
pdf.set_font("Cairo", "B", 24)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, 80)
pdf.cell(182, 12, ar("والتشغيل التقني"), align='C')

pdf.set_font("Cairo", "", 8)
pdf.set_text_color(148,163,184)
pdf.set_xy(14, 96)
pdf.cell(182, 5, ar("فريق AS2 — وكلاء الذكاء الاصطناعي"), align='C')
# tracking simulate with spaces
pdf.set_draw_color(*GOLD)
pdf.set_line_width(0.8)
pdf.line(88, 104, 122, 104)
pdf.set_line_width(0.2)

pdf.set_font("Tajawal", "", 7)
pdf.set_text_color(203,213,225)
pdf.set_xy(30, 109)
pdf.multi_cell(150, 4, ar("وثيقة توظيف بعد اجتياز الاختبارات — تفتح للعضو مسارين متكاملين: دخل أساسي بالساعة بالدولار عبر Outlier AI و Alignerr بعد القبول، ومسار مشاريع AS2 بنظام الشراكة. بدون اقتطاع — ملكيتك 100%."), align='C')

# Member card
pdf.set_fill_color(255,255,255)
pdf.set_fill_color(20, 32, 60)
pdf.set_draw_color(201,168,106)
pdf.rect(14, 135, 182, 26, 'DF', True, 6)
# inner top gold line
pdf.set_fill_color(*GOLD)
pdf.rect(14, 135, 182, 1, 'F')
# avatar
pdf.set_fill_color(15,23,42)
pdf.set_draw_color(*GOLD)
pdf.rect(18, 141, 12, 12, 'DF', True, 3)
pdf.set_font("Cairo", "B", 8)
pdf.set_text_color(*GOLD)
pdf.set_xy(18, 141)
pdf.cell(12, 12, "IC", align='C')

pdf.set_font("Cairo", "B", 9)
pdf.set_text_color(255,255,255)
pdf.set_xy(33, 142)
pdf.cell(80, 5, "Ilyass chamali", align='L')
pdf.set_font("Tajawal", "", 6)
pdf.set_text_color(148,163,184)
pdf.set_xy(33, 148)
pdf.cell(80, 4, ar("Partner Software Developer — مطور برمجيات"), align='L')
pdf.set_font("Tajawal", "B", 5)
pdf.set_text_color(*GOLD)
pdf.set_xy(33, 153)
pdf.cell(80, 3, "WEBSITE  •  SAAS  •  APPLICATION  —  FRONT-END / BACK-END / MOBILE", align='L')

# meta left
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(100,116,139)
pdf.set_xy(140, 142)
pdf.cell(50, 3, ar("تاريخ الإصدار"), align='R')
pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(*GOLD_LIGHT)
pdf.set_xy(140, 146)
pdf.cell(50, 4, "21 NOV 2026", align='R')
pdf.set_fill_color(*GOLD)
pdf.rect(148, 151, 42, 6, 'F', True, 2)
pdf.set_font("Tajawal", "B", 6)
pdf.set_text_color(*NAVY)
pdf.set_xy(148, 151)
pdf.cell(42, 6, "AS2-ONB-2026-01", align='C')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(148,163,184)
pdf.set_xy(140, 158)
pdf.cell(50, 3, ar("المملكة المغربية — MA"), align='R')

# Specs 3 boxes
box_w = 56
gap = 7
y0 = 170
for i, (icon, title, desc) in enumerate([
    ("◈", "يضمن دخلاً فورياً", "بعد القبول — مهام\nCoding & AI Evaluation"),
    ("⬢", "100% بدون عمولة", "أرباحك تُحوّل مباشرة\nمن المنصة لحسابك"),
    ("⬣", "حاضنة رسمية", "Vito byte studio\nتأهيل • شفافية • أولوية مشاريع"),
]):
    x = 14 + i*(box_w+gap)
    pdf.set_fill_color(20,32,60)
    pdf.set_draw_color(255,255,255)
    pdf.set_draw_color(40,55,85)
    pdf.rect(x, y0, box_w, 28, 'DF', True, 5)
    # icon circle
    pdf.set_fill_color(*GOLD)
    # use gold with alpha simulate - solid
    pdf.set_fill_color(201,168,106)
    pdf.set_draw_color(*GOLD)
    # icon bg
    pdf.set_fill_color(30,45,75)
    pdf.rect(x + box_w/2 -6, y0+4, 12, 7, 'F', True, 2)
    pdf.set_font("Cairo", "B", 7)
    pdf.set_text_color(*GOLD)
    pdf.set_xy(x, y0+4)
    pdf.cell(box_w, 7, icon, align='C')
    pdf.set_font("Cairo", "B", 6)
    pdf.set_text_color(255,255,255)
    pdf.set_xy(x, y0+13)
    pdf.cell(box_w, 4, ar(title), align='C')
    pdf.set_font("Tajawal", "", 5)
    pdf.set_text_color(148,163,184)
    pdf.set_xy(x, y0+18)
    pdf.multi_cell(box_w, 3, ar(desc), align='C')

# confidential footer
pdf.set_draw_color(40,55,85)
pdf.line(14, 210, 90, 210)
pdf.line(120, 210, 196, 210)
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(100,116,139)
pdf.set_xy(90, 208)
pdf.cell(30, 4, ar("وثيقة سرية — CONFIDENTIAL"), align='C')
pdf.set_font("Tajawal", "", 4.5)
pdf.set_text_color(71,85,105)
pdf.set_xy(14, 216)
pdf.cell(182, 3, ar("مخصصة للعضو المذكور فقط — يُمنع مشاركتها خارج الفريق  •  Vito byte studio — وهران  •  إصدار 1.0 — 21/11/2026"), align='C')

# subtle footer brand on cover
pdf.set_font("Tajawal", "", 4)
pdf.set_text_color(71,85,105)
pdf.set_xy(14, 285)
pdf.cell(182, 3, "VITO BYTE STUDIO  •  AS2 TEAM  •  ORAN, ALGERIA", align='C')

# ========== PAGE 2 - SECTION 01 & 02 ==========
pdf.add_page()
pdf.header_bar()

# Notice box
pdf.set_fill_color(*AMBER_BG)
pdf.set_draw_color(*AMBER_BORDER)
pdf.rect(14, 24, 182, 18, 'DF', True, 4)
pdf.set_fill_color(245,158,11)
pdf.ellipse(18, 28, 7, 7, 'F') if hasattr(pdf, 'ellipse') else pdf.rect(18,28,7,7,'F')
pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(255,255,255)
pdf.set_xy(18, 28)
pdf.cell(7, 7, "!", align='C')
pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(146,64,14)
pdf.set_xy(28, 26)
pdf.cell(160, 4, ar("تنويه قانوني هام — القبول والاستمرارية"), align='R')
pdf.set_font("Tajawal", "", 6)
pdf.set_text_color(120,53,15)
pdf.set_xy(28, 31)
pdf.multi_cell(160, 3, ar("القبول والاستمرارية والأجر في كل منصة يخضع حصرياً لتقييمها المستقل واجتياز الاختبارات وتوفر المشاريع. دور Vito byte studio هو التأهيل والتوجيه التقني ومراجعة السيرة — لا نضمن قبول المنصة ولا نتدخل في قراراتها. هذه هي المعاصرة ونحن نتحقق من المتطلبات."), align='R')
# right border accent
pdf.set_fill_color(245,158,11)
pdf.rect(193, 24, 1.5, 18, 'F')

# Section 01
y = 46
pdf.set_fill_color(*NAVY)
pdf.rect(14, y, 8, 8, 'F', True, 2)
pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y)
pdf.cell(8, 8, "01", align='C')
pdf.set_font("Cairo", "B", 9)
pdf.set_text_color(*NAVY)
pdf.set_xy(24, y)
pdf.cell(100, 8, ar("هيكل العمل ومسار الدخل الأساسي"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(130, y+4, 196, y+4)

y += 11
pdf.set_fill_color(*LIGHT_BG)
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 182, 12, 'DF', True, 4)
pdf.set_font("Tajawal", "", 6.5)
pdf.set_text_color(71,85,105)
pdf.set_xy(16, y+1)
pdf.multi_cell(178, 3, ar("يعتمد فريق AS2 خلال مرحلة التوسّع وإطلاق المشاريع نموذجاً مزدوجاً يهدف إلى تمكين العضو من فرصة دخل مستقل بالدولار بعد اجتياز التقييم، مع حفظ كامل حقوقه في مشاريع الفريق المستقبلية."), align='R')

y += 15
# Dual cards
card_h = 44
# Left - gold (primary)
pdf.set_fill_color(*NAVY)
pdf.rect(14, y, 88, card_h, 'DF', True, 4)
pdf.set_fill_color(*GOLD)
pdf.rect(100, y+2, 20, 5, 'F', True, 2)
pdf.set_font("Tajawal", "B", 5)
pdf.set_text_color(*NAVY)
pdf.set_xy(100, y+2)
pdf.cell(20, 5, ar("المسار الأساسي"), align='C')
pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(*GOLD_LIGHT)
pdf.set_xy(16, y+3)
pdf.cell(80, 4, ar("الدخل بالساعة — Outlier AI و Alignerr"), align='R')
pdf.set_font("Tajawal", "B", 5.5)
pdf.set_text_color(203,213,225)
pdf.set_xy(16, y+8)
pdf.cell(80, 3, ar("مهام تدريب وتقييم نماذج الذكاء الاصطناعي البرمجية"), align='R')
pdf.set_font("Tajawal", "", 5.5)
pdf.set_text_color(203,213,225)
pdf.set_xy(16, y+12)
pdf.multi_cell(84, 3, ar("• Coding & AI Evaluation — كتابة حلول، مراجعة أكواد، وتبريرات تقنية بالإنجليزية\n• يتم تأهيل العضو وتوجيهه تقنياً استناداً إلى خبرة الفريق السابقة للعمل على المنصتين بعد القبول المستقل\n• يضمن دخلاً فورياً عند بدء المهام — بالساعة، يُدفع بالدولار حسب شروط كل منصة"), align='R')
# highlight
pdf.set_fill_color(201,168,106)
pdf.set_fill_color(30,45,75)
pdf.rect(16, y+36, 84, 6, 'F', True, 2)
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(*GOLD_LIGHT)
pdf.set_xy(16, y+36)
pdf.cell(84, 6, ar("▸ التسجيل في المنصتين معاً يضاعف فرص ظهور المهام"), align='C')

# Right - light
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(104, y, 92, card_h, 'DF', True, 4)
pdf.set_fill_color(239,246,255)
pdf.set_draw_color(191,219,254)
pdf.rect(174, y+2, 18, 5, 'DF', True, 2)
pdf.set_font("Tajawal", "B", 5)
pdf.set_text_color(30,64,175)
pdf.set_xy(174, y+2)
pdf.cell(18, 5, ar("المسار الثاني"), align='C')
pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(*NAVY)
pdf.set_xy(106, y+3)
pdf.cell(68, 4, ar("مسار مشاريع الفريق — AS2 Projects"), align='R')
pdf.set_font("Tajawal", "B", 5.5)
pdf.set_text_color(30,64,175)
pdf.set_xy(106, y+8)
pdf.cell(68, 3, ar("Revenue Share / الأجر بالمهمة"), align='R')
pdf.set_font("Tajawal", "", 5.5)
pdf.set_text_color(71,85,105)
pdf.set_xy(106, y+12)
pdf.multi_cell(88, 3, ar("• يشارك العضو في مهام تطويرية محددة أو مشاريع عملاء مخصصة داخل الفريق بنظام الشراكة والنسبة (Revenue Share) أو الأجر بالمهمة حسب اتفاق مسبق مكتوب لكل مشروع\n• دون أي إلزام بساعات دوام يومية غير مدفوعة — كل مهمة باتفاق مستقل\n• الأولوية للأعضاء المؤهلين عند توفر مشاريع الشركة"), align='R')
pdf.set_fill_color(*GREEN_BG)
pdf.set_draw_color(*GREEN_BORDER)
pdf.rect(106, y+36, 88, 6, 'DF', True, 2)
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(*GREEN_TEXT)
pdf.set_xy(106, y+36)
pdf.cell(88, 6, ar("✓ إذا لم تتوفر مهام الشركة حالياً — فقد فتحنا لك باباً حقيقياً"), align='C')

y += card_h + 4
# 100% badge
pdf.set_fill_color(*GREEN_BG)
pdf.set_draw_color(*GREEN_BORDER)
pdf.rect(14, y, 182, 10, 'DF', True, 4)
pdf.set_fill_color(5,150,105)
pdf.ellipse(18, y+2, 6, 6, 'F') if hasattr(pdf,'ellipse') else pdf.rect(18,y+2,6,6,'F')
pdf.set_font("Cairo", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(18, y+2)
pdf.cell(6, 6, "100%", align='C')
pdf.set_font("Cairo", "B", 6.5)
pdf.set_text_color(*GREEN_TEXT)
pdf.set_xy(27, y+1)
pdf.cell(80, 4, ar("ملكية الأرباح بنسبة 100% — بدون عمولة"), align='R')
pdf.set_font("Tajawal", "", 5.5)
pdf.set_text_color(4,120,87)
pdf.set_xy(27, y+5)
pdf.cell(165, 3, ar("لا تقتطع إدارة فريق AS2 أي نسبة أو عمولة من أرباح العضو المحققة على هاتين المنصتين؛ إذ تُحوَّل كامل مستحقاته المستحقة من المنصة مباشرة إلى حسابه البنكي أو محفظته الشخصية حسب شروط كل منصة."), align='R')

y += 13
# Section 02
pdf.set_fill_color(*NAVY)
pdf.rect(14, y, 8, 8, 'F', True, 2)
pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y)
pdf.cell(8, 8, "02", align='C')
pdf.set_font("Cairo", "B", 9)
pdf.set_text_color(*NAVY)
pdf.set_xy(24, y)
pdf.cell(120, 8, ar("المتطلبات التقنية والمهنية الكاملة"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(150, y+4, 196, y+4)
y += 11
pdf.set_fill_color(*AMBER_BG)
pdf.set_draw_color(*AMBER_BORDER)
pdf.rect(14, y, 182, 6, 'DF', True, 3)
pdf.set_font("Tajawal", "", 5.5)
pdf.set_text_color(146,64,14)
pdf.set_xy(14, y)
pdf.cell(182, 6, ar("لزيادة فرص القبول واستمرارية المهام في منصتي Outlier AI و Alignerr، يوصى باستيفاء المتطلبات التالية قبل بدء التسجيل"), align='C')

y += 9
# 3 req cards
card_w = 58
gap = 4
for idx, (col, icon, title, subtitle, points) in enumerate([
    (BLUE_BG, "◆", "المتطلبات البرمجية", "لغة واحدة بإتقان عملي", [
        "إتقان عملي للغة برمجة واحدة على الأقل: Python أو JavaScript / TypeScript أو C++ أو تطوير الويب",
        "القدرة على قراءة الأكواد، اكتشاف الأخطاء (Debugging)، وكتابة حلول نظيفة مشروحة",
        "ملاءم تماماً لتخصصك: Website / SaaS / Application"
    ]),
    (AMBER_BG, "◎", "المتطلبات اللغوية", "إنجليزية تقنية + ميزة تنافسية", [
        "إتقان الإنجليزية (قراءة وكتابة تقنية) للتعامل مع التعليمات وكتابة التبريرات Justifications",
        "ميزة: إتقان العربية والفرنسية في المهام متعددة اللغات ذات المنافسة الأقل",
        "الدقة اللغوية ترفع تقييم الجودة مباشرة"
    ]),
    ((243,232,255), "■", "السيرة الذاتية", "CV احترافي بالإنجليزية", [
        "سيرة ذاتية احترافية بالإنجليزية بصيغة PDF تبرز المشاريع البرمجية والمهارات التقنية",
        "يتولى فريق AS2 مراجعتها وتحسينها قبل التقديم مجاناً — ضمن التأهيل",
        "CV قوي = قبول أسرع + مهام أعلى أجراً"
    ]),
]):
    x = 14 + idx*(card_w+gap)
    pdf.set_fill_color(255,255,255)
    pdf.set_draw_color(*BORDER)
    pdf.rect(x, y, card_w, 32, 'DF', True, 3)
    # icon bg
    if idx==0: c = (239,246,255)
    elif idx==1: c=(254,243,199)
    else: c=(243,232,255)
    pdf.set_fill_color(*c)
    pdf.rect(x+2, y+2, 7, 7, "F", True, 2)
    pdf.set_font("Tajawal", "", 6)
    pdf.set_text_color(*NAVY)
    pdf.set_xy(x+2, y+2)
    pdf.cell(7, 7, icon, align='C')
    pdf.set_font("Cairo", "B", 6)
    pdf.set_text_color(*NAVY)
    pdf.set_xy(x+11, y+2)
    pdf.cell(card_w-13, 4, ar(title), align='R')
    pdf.set_font("Tajawal", "", 4.5)
    pdf.set_text_color(*MUTED)
    pdf.set_xy(x+11, y+6)
    pdf.cell(card_w-13, 3, ar(subtitle), align='R')
    # points
    pdf.set_font("Tajawal", "", 4.8)
    pdf.set_text_color(71,85,105)
    py = y+11
    for p in points:
        pdf.set_xy(x+2, py)
        pdf.multi_cell(card_w-4, 2.8, ar("—  " + p), align='R')
        py += 6.5

y += 35
# tech bar 2 items
pdf.set_fill_color(*LIGHT_BG)
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 88, 12, 'DF', True, 3)
pdf.set_fill_color(*NAVY)
pdf.rect(16, y+2, 7, 7, "F", True, 2)
pdf.set_font("Cairo", "B", 5)
pdf.set_text_color(*GOLD)
pdf.set_xy(16, y+2)
pdf.cell(7, 7, "▣", align='C')
pdf.set_font("Cairo", "B", 6)
pdf.set_text_color(*NAVY)
pdf.set_xy(25, y+2)
pdf.cell(60, 4, ar("حاسوب حديث + Chrome / Edge"), align='R')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(*MUTED)
pdf.set_xy(25, y+6)
pdf.cell(60, 3, ar("متصفح محدث واتصال إنترنت مستقر من المغرب"), align='R')

pdf.set_fill_color(*RED_BG)
pdf.set_draw_color(*RED_BORDER)
pdf.rect(104, y, 92, 12, 'DF', True, 3)
pdf.set_fill_color(220,38,38)
pdf.rect(106, y+2, 7, 7, "F", True, 2)
pdf.set_font("Tajawal", "B", 6)
pdf.set_text_color(255,255,255)
pdf.set_xy(106, y+2)
pdf.cell(7, 7, "✕", align='C')
pdf.set_font("Cairo", "B", 6)
pdf.set_text_color(127,29,29)
pdf.set_xy(115, y+2)
pdf.cell(80, 4, ar("حظر تام لـ VPN / Proxy"), align='R')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(127,29,29)
pdf.set_xy(115, y+6)
pdf.cell(80, 3, ar("يجب الدخول دائماً من عنوان IP مغربي حقيقي وثابت"), align='R')

y += 15
# KYC
pdf.set_fill_color(*LIGHT_BG)
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 182, 14, 'DF', True, 4)
pdf.set_fill_color(*NAVY)
pdf.rect(16, y+3, 8, 8, 'F', True, 2)
pdf.set_font("Tajawal", "B", 6)
pdf.set_text_color(*GOLD)
pdf.set_xy(16, y+3)
pdf.cell(8, 8, "◉", align='C')
pdf.set_font("Cairo", "B", 6.5)
pdf.set_text_color(*NAVY)
pdf.set_xy(27, y+2)
pdf.cell(150, 4, ar("متطلبات توثيق الهوية (KYC) — فحص مباشر"), align='R')
pdf.set_font("Tajawal", "", 5.5)
pdf.set_text_color(71,85,105)
pdf.set_xy(27, y+7)
pdf.multi_cell(155, 3, ar("بطاقة التعريف الوطنية المغربية CNIE سارية المفعول أو جواز سفر ساري، لإتمام التحقق من الهوية وفحص الوجه المباشر Liveness Check حسب متطلبات كل منصة. الاسم في المنصة يجب أن يطابق الوثيقة حرفياً."), align='R')

pdf.footer_bar(2, 4)

# ========== PAGE 3 ==========
pdf.add_page()
pdf.header_bar()

y = 24
pdf.set_fill_color(*NAVY)
pdf.rect(14, y, 8, 8, 'F', True, 2)
pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y)
pdf.cell(8, 8, "03", align='C')
pdf.set_font("Cairo", "B", 9)
pdf.set_text_color(*NAVY)
pdf.set_xy(24, y)
pdf.cell(120, 8, ar("شروط العمل وبروتوكول حماية الحساب"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(155, y+4, 196, y+4)
y += 11
pdf.set_fill_color(*LIGHT_BG)
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 182, 7, 'DF', True, 3)
pdf.set_font("Tajawal", "", 6)
pdf.set_text_color(71,85,105)
pdf.set_xy(16, y+1)
pdf.cell(178, 5, ar("يلتزم العضو بالقواعد التالية لتفادي إغلاق الحساب أو تجميد الأرباح — المنصتان تراقبان بالذكاء الاصطناعي وتطبقان العقوبات تلقائياً."), align='R')

y += 10
# 3 compliance cards
for idx, (bg, bcol, icon, title, desc, tcol) in enumerate([
    (RED_BG, RED_BORDER, "1", "حساب شخصي واحد", "يُمنع فتح أكثر من حساب أو مشاركة بيانات الدخول مع أي طرف آخر. كل حساب مرتبط بهوية واحدة ووثيقة واحدة.", (153,27,27)),
    (AMBER_BG, AMBER_BORDER, "2", "حظر AI والنسخ خارج المسموح", "تراقب المنصتان سلوك الكتابة والوقت المستغرق؛ يُمنع توليد الإجابات عبر أدوات AI خارجية أو نسخ ولصق الأكواد من مصادر خارجية أثناء المهمة.", (146,64,14)),
    (BLUE_BG, BLUE_BORDER, "3", "حظر Time Padding", "يُمنع إطالة وقت المهمة عمداً لزيادة الأجر. الفوترة بالوقت الحقيقي — أي تلاعب يكشفه النظام ويؤدي لخصم أو إغلاق.", (30,64,175)),
]):
    x = 14 + idx*60
    w = 58
    pdf.set_fill_color(*bg)
    pdf.set_draw_color(bcol[0] if isinstance(bcol, tuple) and len(bcol)==3 else (200,200,200))
    # workaround: bcol is tuple already
    if isinstance(bcol, tuple):
        pdf.set_draw_color(*bcol)
    pdf.rect(x, y, w, 22, 'DF', True, 3)
    # icon circle
    if idx==0: ic = (220,38,38)
    elif idx==1: ic=(217,119,6)
    else: ic=(37,99,235)
    pdf.set_fill_color(*ic)
    pdf.ellipse(x+2, y+2, 6, 6, 'F') if hasattr(pdf,'ellipse') else pdf.rect(x+2,y+2,6,6,'F')
    pdf.set_font("Tajawal", "B", 5)
    pdf.set_text_color(255,255,255)
    pdf.set_xy(x+2, y+2)
    pdf.cell(6, 6, icon, align='C')
    pdf.set_font("Cairo", "B", 6)
    pdf.set_text_color(tcol)
    pdf.set_xy(x+10, y+2)
    pdf.cell(w-12, 6, ar(title), align='R')
    pdf.set_font("Tajawal", "", 5)
    pdf.set_text_color(tcol)
    pdf.set_xy(x+2, y+10)
    pdf.multi_cell(w-4, 3, ar(desc), align='R')

y += 25
# warning
pdf.set_fill_color(*LIGHT_BG)
pdf.set_draw_color(203,213,225)
# dashed simulated with thin rect border
pdf.rect(14, y, 182, 8, 'D')
pdf.set_font("Tajawal", "B", 5.5)
pdf.set_text_color(71,85,105)
pdf.set_xy(14, y)
pdf.cell(182, 8, ar("⚠️  خلل واحد = خطر الإغلاق: VPN، حساب مكرر، نسخ كود، أو Time Padding — أي منها قد يؤدي لتعليق دائم وفقدان الأرباح المعلقة. الالتزام هو الضمان الوحيد."), align='C')

y += 12
# Section 04
pdf.set_fill_color(*NAVY)
pdf.rect(14, y, 8, 8, 'F', True, 2)
pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y)
pdf.cell(8, 8, "04", align='C')
pdf.set_font("Cairo", "B", 9)
pdf.set_text_color(*NAVY)
pdf.set_xy(24, y)
pdf.cell(120, 8, ar("إدارة توفر المهام وقنوات السحب — المغرب"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(165, y+4, 196, y+4)
y += 11
# payout head
pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, y)
pdf.cell(80, 6, ar("◈  قنوات السحب المعتمدة"), align='R')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(*MUTED)
pdf.set_fill_color(*LIGHT_BG)
pdf.set_draw_color(*BORDER)
pdf.rect(120, y, 76, 6, 'DF', True, 3)
pdf.set_xy(120, y)
pdf.cell(76, 6, ar("الدفع بالدولار → تحويل للدرهم حسب القناة"), align='C')
y += 9
# Table header
pdf.set_fill_color(*LIGHT_BG)
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 182, 7, 'DF')
pdf.set_font("Cairo", "B", 5)
pdf.set_text_color(71,85,105)
headers = ["التوقيت", "التفاصيل للمغرب", "طريقة السحب الرسمية", "المنصة"]
widths = [28, 66, 60, 28]
# Note order reversed for RTL: we draw from right to left visually, but easier LTR with RTL text
# We'll draw cells LTR but headers RTL text
x = 14
for hh, w in zip(headers[::-1], widths[::-1]): # reverse for visual RTL? Let's keep LTR but text RTL
    pass
# Simpler: draw 4 cols left to right: المنصة | طريقة | تفاصيل | توقيت  (RTL natural)
# So leftmost in PDF is actually rightmost visually for RTL reader? Keep logical: col1=المنصة at x=14
# We'll follow logical RTL: rightmost column = التوقيت, leftmost = المنصة -> but for LTR canvas, left is start.
# Let's map: x14=المنصة (first col), x42=طريقة, x102=تفاصيل, x168=التوقيت (last)
# Use widths accordingly: 32, 60, 62, 28 -> total 182
cols = [(32, "المنصة"), (60, "طريقة السحب الرسمية"), (62, "التفاصيل للمغرب"), (28, "التوقيت")]
x = 14
for w, htxt in cols:
    pdf.set_xy(x, y)
    pdf.cell(w, 7, ar(htxt), align='C', border=1)
    x += w

y += 7
# Row 1 - Outlier
row_h = 16
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
# col1 المنصة
pdf.rect(14, y, 32, row_h, 'DF')
pdf.set_font("Cairo", "B", 6)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, y+1)
pdf.cell(32, 4, "Outlier AI", align='C')
pdf.set_font("Tajawal", "B", 5)
pdf.set_text_color(146,64,14)
pdf.set_fill_color(*AMBER_BG)
pdf.set_draw_color(*AMBER_BORDER)
pdf.rect(18, y+6, 24, 4, 'DF', True, 2)
pdf.set_xy(18, y+6)
pdf.cell(24, 4, "Outlier", align='C')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(*MUTED)
pdf.set_xy(18, y+11)
pdf.cell(24, 3, ar("أسبوعي"), align='C')

# col2
pdf.rect(46, y, 60, row_h, 'DF')
pdf.set_font("Tajawal", "B", 5.5)
pdf.set_text_color(30,64,175)
pdf.set_xy(47, y+1)
pdf.multi_cell(58, 3, ar("PayPal أو AirTM (اختياري عند الإعداد) — تُحوّل المستحقات مباشرة من المنصة"), align='R')

# col3
pdf.rect(106, y, 62, row_h, 'DF')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(51,65,85)
pdf.set_xy(107, y+1)
pdf.multi_cell(60, 3, ar("السحب لمحفظتك ثم للبنك المحلي: CIH Code 30 أو بطاقة Mastercard مرتبطة. AirTM يوفر مرونة أعلى للمغرب."), align='R')

# col4
pdf.rect(168, y, 28, row_h, 'DF')
pdf.set_fill_color(*GREEN_BG)
pdf.set_draw_color(*GREEN_BORDER)
pdf.rect(170, y+2, 24, 5, 'DF', True, 2)
pdf.set_font("Tajawal", "B", 5)
pdf.set_text_color(*GREEN_TEXT)
pdf.set_xy(170, y+2)
pdf.cell(24, 5, ar("أسبوعي"), align='C')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(71,85,105)
pdf.set_xy(168, y+9)
pdf.cell(28, 3, ar("الثلاثاء / الأربعاء"), align='C')

y += row_h
# Row 2 - Alignerr
pdf.rect(14, y, 32, row_h, 'DF')
pdf.set_font("Cairo", "B", 6)
pdf.set_text_color(*NAVY)
pdf.set_xy(14, y+1)
pdf.cell(32, 4, "Alignerr", align='C')
pdf.set_fill_color(*BLUE_BG)
pdf.set_draw_color(*BLUE_BORDER)
pdf.rect(18, y+6, 24, 4, 'DF', True, 2)
pdf.set_font("Tajawal", "B", 5)
pdf.set_text_color(30,64,175)
pdf.set_xy(18, y+6)
pdf.cell(24, 4, "Alignerr", align='C')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(*MUTED)
pdf.set_xy(18, y+11)
pdf.cell(24, 3, ar("عبر Deel"), align='C')

pdf.rect(46, y, 60, row_h, 'DF')
pdf.set_font("Tajawal", "B", 5.5)
pdf.set_text_color(30,64,175)
pdf.set_xy(47, y+1)
pdf.multi_cell(58, 3, ar("Deel (المنصة الرسمية) — دفع موحد وموثق"), align='R')

pdf.rect(106, y, 62, row_h, 'DF')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(51,65,85)
pdf.set_xy(107, y+1)
pdf.multi_cell(60, 3, ar("من Deel إلى: RIB / SWIFT لحساب CIH أو التجاري وفا بنك أو Bank of Africa — أو PayPal. الاسم يجب أن يطابق الوثيقة."), align='R')

pdf.rect(168, y, 28, row_h, 'DF')
pdf.set_fill_color(*BLUE_BG)
pdf.set_draw_color(*BLUE_BORDER)
pdf.rect(170, y+2, 24, 5, 'DF', True, 2)
pdf.set_font("Tajawal", "B", 5)
pdf.set_text_color(30,64,175)
pdf.set_xy(170, y+2)
pdf.cell(24, 5, ar("شهري"), align='C')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(71,85,105)
pdf.set_xy(168, y+9)
pdf.cell(28, 3, ar("حسب Deel"), align='C')

y += row_h + 3
# tip
pdf.set_fill_color(*LIGHT_BG)
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, 182, 10, 'DF', True, 3)
pdf.set_font("Tajawal", "", 5.5)
pdf.set_text_color(71,85,105)
pdf.set_xy(16, y+1)
pdf.multi_cell(178, 3, ar("■ نصيحة للمغرب: افتح حساب CIH Bank (Code 30 مجاني للشباب) + فعّل PayPal مغربي بالبطاقة البنكية. للـ SWIFT اطلب RIB الدولي من وكالتك. التسجيل في المنصتين معاً هو أفضل إدارة لتوفر المهام — إذا قلّت مهام واحدة، تعمل على الأخرى."), align='R')

y += 13
# Section 05
pdf.set_fill_color(*NAVY)
pdf.rect(14, y, 8, 8, 'F', True, 2)
pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y)
pdf.cell(8, 8, "05", align='C')
pdf.set_font("Cairo", "B", 9)
pdf.set_text_color(*NAVY)
pdf.set_xy(24, y)
pdf.cell(120, 8, ar("التزامات فريق AS2 — ماذا نقدم لك؟"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(150, y+4, 196, y+4)
y += 11
# 4 commitments
for idx, (title, desc) in enumerate([
    ("تأهيل شامل", "مراجعة CV + تحضير لاختبارات القبول Coding & Assessment Prep + مشاركة أفضل الممارسات"),
    ("شفافية 100%", "جميع الأرباح المحققة من المنصتين هي حق خالص للعضو حسب شروط كل منصة — تُدفع له مباشرة دون وساطة مالية من AS2"),
    ("أولوية المشاريع", "للعضو الأولوية في استلام مهام AS2 المدفوعة أو مشاريع العملاء وفق اتفاق مالي مسبق"),
    ("السرية والملكية", "يلتزم العضو بالحفاظ على سرية الأكواد والوكلاء والخطط الداخلية الخاصة بفريق AS2"),
]):
    x = 14 + idx*44
    w = 42
    # gap 2
    if idx>0: x += idx*2
    pdf.set_fill_color(255,255,255)
    pdf.set_draw_color(*BORDER)
    pdf.rect(x, y, w, 22, 'DF', True, 3)
    # icon bg
    if idx==0: c=(239,246,255)
    elif idx==1: c=(236,253,245)
    elif idx==2: c=(254,243,199)
    else: c=(243,232,255)
    pdf.set_fill_color(*c)
    pdf.rect(x+w/2-5, y+2, 10, 6, 'F', True, 2)
    pdf.set_font("Tajawal", "B", 6)
    pdf.set_text_color(*NAVY)
    pdf.set_xy(x, y+2)
    pdf.cell(w, 6, ["✦","◈","⬢","⬣"][idx], align='C')
    pdf.set_font("Cairo", "B", 5.5)
    pdf.set_text_color(*NAVY)
    pdf.set_xy(x, y+9)
    pdf.cell(w, 3, ar(title), align='C')
    pdf.set_font("Tajawal", "", 4.5)
    pdf.set_text_color(*MUTED)
    pdf.set_xy(x+1, y+13)
    pdf.multi_cell(w-2, 2.5, ar(desc), align='C')

pdf.footer_bar(3, 4)

# ========== PAGE 4 - SIGNATURE ==========
pdf.add_page()
pdf.header_bar()
y = 24
pdf.set_fill_color(*NAVY)
pdf.rect(14, y, 8, 8, 'F', True, 2)
pdf.set_font("Cairo", "B", 7)
pdf.set_text_color(*GOLD)
pdf.set_xy(14, y)
pdf.cell(8, 8, "✦", align='C')
pdf.set_font("Cairo", "B", 9)
pdf.set_text_color(*NAVY)
pdf.set_xy(24, y)
pdf.cell(100, 8, ar("الاعتماد والتوقيع"), align='R')
pdf.set_draw_color(*BORDER)
pdf.line(120, y+4, 196, y+4)

y += 13
# Two sig boxes
box_w = 88
# Box 1 - dark (AS2)
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(14, y, box_w, 52, 'DF', True, 4)
# top gold line
pdf.set_fill_color(*NAVY)
pdf.rect(14, y, box_w, 1.2, 'F')
pdf.set_fill_color(*GOLD)
pdf.rect(14, y, 30, 1.2, 'F')
pdf.set_font("Cairo", "B", 6.5)
pdf.set_text_color(*NAVY)
pdf.set_xy(16, y+4)
pdf.cell(box_w-4, 4, ar("◈ اعتماد إدارة فريق AS2 — Vito byte studio"), align='R')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(*MUTED)
pdf.set_xy(16, y+9)
pdf.cell(box_w-4, 3, ar("الجهة الحاضنة — وهران، الجزائر"), align='R')
# lines
pdf.set_draw_color(203,213,225)
pdf.set_font("Tajawal", "", 5.5)
pdf.set_text_color(71,85,105)
pdf.set_xy(16, y+16)
pdf.cell(30, 4, ar("الاسم والصفة:"), align='R')
pdf.line(48, y+20, 98, y+20)
pdf.set_xy(16, y+22)
pdf.cell(30, 4, ar("التوقيع والختم الرقمي:"), align='R')
pdf.line(48, y+26, 98, y+26)
# stamp
pdf.set_draw_color(*GOLD)
pdf.set_line_width(0.4)
pdf.ellipse(38, y+29, 18, 18, 'D') if hasattr(pdf,'ellipse') else pdf.rect(38,y+29,18,18,'D')
pdf.set_font("Cairo", "B", 5)
pdf.set_text_color(*NAVY)
pdf.set_xy(38, y+31)
pdf.cell(18, 4, "VITO BYTE", align='C')
pdf.set_xy(38, y+35)
pdf.cell(18, 4, "STUDIO", align='C')
pdf.set_font("Tajawal", "", 4)
pdf.set_text_color(*GOLD_DARK)
pdf.set_xy(38, y+40)
pdf.cell(18, 3, "AS2 • 2026", align='C')
pdf.set_line_width(0.2)
pdf.set_font("Tajawal", "", 4.5)
pdf.set_text_color(148,163,184)
pdf.set_xy(16, y+48)
pdf.cell(40, 3, "2026/11/21 :", align='R')
pdf.set_xy(62, y+48)
pdf.cell(40, 3, "AS2-ONB-2026-01 :", align='L')

# Box 2 - member
pdf.set_fill_color(255,255,255)
pdf.set_draw_color(*BORDER)
pdf.rect(108, y, box_w, 52, 'DF', True, 4)
pdf.set_fill_color(*GOLD)
pdf.rect(108, y, box_w, 1.2, 'F')
pdf.set_font("Cairo", "B", 6.5)
pdf.set_text_color(*NAVY)
pdf.set_xy(110, y+4)
pdf.cell(box_w-4, 4, ar("⬢ موافقة العضو الشريك"), align='R')
pdf.set_font("Tajawal", "", 5)
pdf.set_text_color(*MUTED)
pdf.set_xy(110, y+9)
pdf.cell(box_w-4, 3, ar("Ilyass chamali — المملكة المغربية"), align='R')
pdf.set_font("Tajawal", "", 5.5)
pdf.set_text_color(71,85,105)
pdf.set_xy(110, y+16)
pdf.cell(30, 4, ar("الاسم الكامل:"), align='R')
pdf.line(142, y+20, 192, y+20)
pdf.set_xy(110, y+22)
pdf.cell(30, 4, ar("التوقيع والتاريخ:"), align='R')
pdf.line(142, y+26, 192, y+26)
# signature placeholder
pdf.set_draw_color(203,213,225)
pdf.set_line_width(0.3)
pdf.rect(132, y+29, 18, 18, 'D')
pdf.set_font("Tajawal", "", 4.5)
pdf.set_text_color(148,163,184)
pdf.set_xy(132, y+29)
pdf.cell(18, 18, ar("مكان\nالتوقيع"), align='C')
pdf.set_line_width(0.2)
pdf.set_font("Tajawal", "", 4.5)
pdf.set_text_color(148,163,184)
pdf.set_xy(110, y+48)
pdf.cell(84, 3, ar("التوقيع يعني قبول الشروط أعلاه — نسخة واحدة لكل طرف"), align='C')

y += 57
# Help bar
pdf.set_fill_color(*NAVY)
pdf.rect(14, y, 182, 10, 'F', True, 4)
pdf.set_font("Tajawal", "", 6)
pdf.set_text_color(226,232,240)
pdf.set_xy(14, y)
pdf.cell(182, 10, ar("لأي استفسار فريق Vito byte studio في الخدمة — تواصل عبر القناة الرسمية لفريق AS2  •  هذه الوثيقة لا تطلب دفع أي رسوم"), align='C')
# highlight studio name in gold - overlay
# We already have text, but gold part needs separate: add gold text at specific position is complex, keep as is
y += 13
pdf.set_font("Tajawal", "", 4.5)
pdf.set_text_color(148,163,184)
pdf.set_xy(14, y)
pdf.cell(182, 3, ar("وثيقة داخلية سرية — يُمنع مشاركتها خارج الفريق  •  Vito byte studio — وهران  •  إصدار 1.0 — 21/11/2026"), align='C')

# Add page numbers footer for last page
pdf.footer_bar(4, 4)

# Output
pdf.output(PDF_PATH)
print(f"PDF generated: {PDF_PATH} size {os.path.getsize(PDF_PATH)} bytes")

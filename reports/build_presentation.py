from pathlib import Path
import os
import re

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "reports" / "figures"
OUTPUT = Path(
    os.environ.get(
        "PRESENTATION_OUTPUT",
        str(ROOT / "reports" / "presentation.pptx"),
    )
)

NAVY = "142B45"
INK = "203247"
MUTED = "64748B"
TEAL = "138A8A"
GOLD = "D9A441"
CORAL = "D96B58"
BG = "F3F6F9"
WHITE = "FFFFFF"
LINE = "DCE4EC"
PALE_TEAL = "E8F4F3"
PALE_GOLD = "FBF4E6"
PALE_CORAL = "FAEEEB"
FONT = "Arial"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
prs.core_properties.title = "تحليل الطلب على الوجبات | تقرير العمليات"
prs.core_properties.subject = "ملخص النتائج والعروض وأولويات المخزون والتنبؤ الأسبوعي"
prs.core_properties.author = "Food Demand Analysis"


def color(value: str) -> RGBColor:
    return RGBColor.from_string(value)


def set_background(slide, value: str = BG) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color(value)


def rectangle(slide, x, y, width, height, fill, rounded=False, outline=None):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        kind, Inches(x), Inches(y), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    if outline:
        shape.line.color.rgb = color(outline)
        shape.line.width = Pt(0.7)
    else:
        shape.line.fill.background()
    if rounded:
        shape.adjustments[0] = 0.08
    return shape


def add_text(
    slide,
    value,
    x,
    y,
    width,
    height,
    size=18,
    fill=INK,
    bold=False,
    align=PP_ALIGN.RIGHT,
    valign=MSO_ANCHOR.TOP,
    margin=0.03,
    line_spacing=1.08,
):
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(width), Inches(height)
    )
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    frame.vertical_anchor = valign

    rows = str(value).split("\n")
    for index, row in enumerate(rows):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.line_spacing = line_spacing
        paragraph.space_after = Pt(4 if index < len(rows) - 1 else 0)
        paragraph._p.get_or_add_pPr().set("rtl", "1")
        tokens = re.split(r"([+-]?\d[\d,]*(?:\.\d+)?%?)", row)
        for token in tokens:
            if not token:
                continue
            run = paragraph.add_run()
            run.text = token
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = color(fill)
            run_properties = run._r.get_or_add_rPr()
            run_properties.set(
                "lang", "en-US" if any(character.isdigit() for character in token) else "ar-SA"
            )
            complex_script = OxmlElement("a:cs")
            complex_script.set("typeface", FONT)
            run_properties.append(complex_script)
    return box


def panel(slide, x, y, width, height, fill=WHITE):
    return rectangle(slide, x, y, width, height, fill, rounded=True, outline=LINE)


def add_header(slide, title, source, subtitle=None):
    rectangle(slide, 0, 0, 13.333, 0.08, TEAL)
    add_text(slide, title, 0.65, 0.27, 12.0, 0.62, 27, NAVY, True)
    if subtitle:
        add_text(slide, subtitle, 0.65, 0.91, 12.0, 0.36, 12, MUTED)
    rectangle(slide, 0.55, 7.05, 12.25, 0.012, LINE)
    add_text(slide, source, 0.65, 7.12, 11.6, 0.22, 9.5, MUTED)


def add_chart(slide, filename):
    image_path = FIGURES / filename
    if not image_path.is_file():
        raise FileNotFoundError(image_path)
    panel(slide, 0.45, 1.45, 7.58, 5.45)
    with Image.open(image_path) as image:
        ratio = image.width / image.height
    max_width, max_height = 7.22, 4.90
    width = min(max_width, max_height * ratio)
    height = width / ratio
    x = 0.45 + (7.58 - width) / 2
    y = 1.45 + (5.45 - height) / 2
    slide.shapes.add_picture(
        str(image_path), Inches(x), Inches(y), width=Inches(width), height=Inches(height)
    )


def metric(slide, x, y, width, height, value, label, tint=PALE_TEAL,
           value_color=TEAL, value_size=24, label_size=12):
    panel(slide, x, y, width, height, tint)
    add_text(slide, value, x + 0.14, y + 0.13, width - 0.28, 0.48,
             value_size, value_color, True)
    add_text(slide, label, x + 0.14, y + 0.67, width - 0.28, height - 0.76,
             label_size, INK)


def side_panel(slide, heading):
    panel(slide, 8.25, 1.45, 4.62, 5.45)
    add_text(slide, heading, 8.55, 1.72, 4.02, 0.48, 19, NAVY, True)


def content_slide(title, source, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, title, source, subtitle)
    return slide


# 1. Executive summary
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_background(slide, NAVY)
rectangle(slide, 12.96, 0, 0.37, 7.5, TEAL)
rectangle(slide, 0.62, 0.62, 0.10, 1.56, GOLD)
add_text(slide, "تحليل الطلب على الوجبات", 1.02, 0.62, 11.25, 0.85,
         34, WHITE, True)
add_text(slide, "من نتائج البيانات إلى قرارات تشغيلية أسبوعية",
         1.02, 1.58, 11.25, 0.50, 19, "C8D6E4")
add_text(slide, "ملخص تنفيذي لمديرة العمليات",
         1.02, 2.23, 11.25, 0.38, 13, "AFC2D4")

cover_cards = [
    ("81.40%", "من إجمالي الطلب ضمن أعلى 5 فئات", TEAL),
    ("1,303,457", "أعلى إجمالي أسبوعي مرصود\nالأسبوع 48", GOLD),
    ("65.475", "MAE لـRandom Forest\nوفق الأرقام الواردة في التقرير", CORAL),
]
for index, (value, label, accent) in enumerate(cover_cards):
    x = 0.82 + index * 4.08
    panel(slide, x, 3.25, 3.72, 1.82, "203A56")
    rectangle(slide, x + 3.53, 3.45, 0.08, 1.42, accent)
    add_text(slide, value, x + 0.18, 3.57, 3.16, 0.55, 25, WHITE, True)
    add_text(slide, label, x + 0.18, 4.22, 3.16, 0.60, 13, "D7E1EA")
add_text(slide, "الرسالة الرئيسية", 1.02, 5.58, 11.25, 0.34,
         15, "78D0CB", True)
add_text(
    slide,
    "استخدموا التوقعات لترتيب مراجعة الشراء، مع التحقق من المخزون والوصفات "
    "ومتابعة الطلب الفعلي قبل تثبيت كميات المواد الخام.",
    1.02, 5.98, 11.25, 0.75, 17, WHITE,
)
add_text(
    slide,
    "المصادر: README.md؛ دفتر التحليل س1–س2؛ دفتر التنبؤ، مقارنة النماذج.",
    1.02, 7.05, 11.25, 0.22, 9.5, "AFC2D4",
)

# 2. Weekly demand
slide = content_slide(
    "س1 | كيف يتحرك الطلب أسبوعياً؟",
    "المصدر: notebooks/02_analysis_and_kpis.ipynb، س1.",
    "الإجماليات الأسبوعية في الأسابيع المرصودة",
)
add_chart(slide, "weekly_demand_trend.png")
side_panel(slide, "إشارات تشغيلية")
metric(slide, 8.55, 2.34, 4.02, 1.02, "824,534.38",
       "متوسط الطلب الأسبوعي المرصود")
metric(slide, 8.55, 3.55, 1.92, 1.12, "1,303,457",
       "الذروة\nالأسبوع 48", PALE_GOLD, "9B6B13", 17, 11)
metric(slide, 10.64, 3.55, 1.93, 1.12, "380,065",
       "القاع\nالأسبوع 62", PALE_CORAL, CORAL, 19, 11)
add_text(
    slide,
    "تُظهر السلسلة تفاوتاً بين الأسابيع. لا تُنسب القمم أو الانخفاضات "
    "إلى موسم أو عطلة؛ لا تتوفر تواريخ تقويمية حقيقية للتحليل.",
    8.58, 4.94, 3.94, 1.30, 13,
)

# 3. Pareto categories and meals
slide = content_slide(
    "س2 | أين يتركز الطلب؟",
    "المصدر: notebooks/02_analysis_and_kpis.ipynb، س2.",
    "حصة من إجمالي عدد الطلبات، وليست حصة من الإيرادات",
)
add_chart(slide, "category_pareto_80.png")
side_panel(slide, "تركيز الطلب")
metric(slide, 8.55, 2.34, 4.02, 1.02, "5 فئات | 81.40%",
       "بلغت الفئات الخمس الأولى عتبة 80%", PALE_TEAL, TEAL, 21, 12)
metric(slide, 8.55, 3.55, 4.02, 1.02, "22 وجبة | 81.18%",
       "وصلت 22 وجبة إلى عتبة 80%", PALE_GOLD, "9B6B13", 21, 12)
add_text(
    slide,
    "الفئات الخمس: Beverages، Rice Bowl، Sandwich، Salad، وPizza.\n\n"
    "يمكن استخدام هذا الترتيب لتوجيه مراجعة التوفر، مع متابعة الهدر لكل فئة.",
    8.58, 4.86, 3.94, 1.55, 13.5, line_spacing=1.13,
)

# 4. Centers
slide = content_slide(
    "س3 | اختلاف الأداء بين مراكز التجهيز",
    "المصدر: notebooks/02_analysis_and_kpis.ipynb، س3.",
    "متوسطات TYPE_A/B/C هي متوسطات المراكز داخل كل نوع",
)
add_chart(slide, "center_type_weekly_orders_boxplot.png")
side_panel(slide, "ما ترصده البيانات")
add_text(slide, "أعلى إجمالي مرصود: مركز التجهيز 13\n4,296,545 طلباً",
         8.57, 2.34, 3.96, 0.85, 16, TEAL, True)
add_text(
    slide,
    "متوسط الطلب الأسبوعي للمركز حسب النوع:\n"
    "TYPE_B   13,982.632701\n"
    "TYPE_A   11,063.114194\n"
    "TYPE_C     7,471.105263",
    8.57, 3.30, 3.96, 1.58, 14.5,
)
metric(slide, 8.55, 5.10, 1.92, 1.12, "r = 0.721",
       "Pearson: op_area\nوالطلب الأسبوعي", PALE_TEAL, TEAL, 18, 10.5)
metric(slide, 10.64, 5.10, 1.93, 1.12, "ρ = 0.684",
       "Spearman: op_area\nوالطلب الأسبوعي", PALE_GOLD, "9B6B13", 18, 10.5)
add_text(slide, "الارتباط على مستوى المراكز ولا يثبت تفسيراً سببياً.",
         8.57, 6.42, 3.95, 0.35, 11.5, MUTED)

# 5. Promotions
slide = content_slide(
    "س4 | فروق الطلب المرصودة مع العروض",
    "المصدر: notebooks/02_analysis_and_kpis.ipynb، س4.",
    "المقارنة داخل أزواج الوجبة ومركز التجهيز التي ظهرت في الحالتين",
)
add_chart(slide, "promotion_matched_comparison.png")
side_panel(slide, "مقارنة الأزواج المؤهلة")
add_text(
    slide,
    "عرض البريد | 2,830 زوجاً\n"
    "فرق متوسط: +391.891964 طلباً/زوج\n"
    "متوسط النسبة داخل الأزواج: +167.093473%",
    8.57, 2.30, 3.96, 1.12, 13.2, line_spacing=1.10,
)
rectangle(slide, 8.62, 3.50, 3.78, 0.012, LINE)
add_text(
    slide,
    "تمييز الصفحة | 2,928 زوجاً\n"
    "فرق متوسط: +356.352650 طلباً/زوج\n"
    "متوسط النسبة داخل الأزواج: +149.114734%",
    8.57, 3.67, 3.96, 1.12, 13.2, line_spacing=1.10,
)
rectangle(slide, 8.62, 4.88, 3.78, 0.012, LINE)
add_text(
    slide,
    "العرضان معاً (11 مقابل 00) | 2,489 زوجاً\n"
    "متوسط النسبة داخل الأزواج: +245.178561%\n"
    "نسبة المتوسطين المجمّعين: +233.90%",
    8.57, 5.06, 3.96, 1.15, 12.8, TEAL, True, line_spacing=1.08,
)
add_text(slide, "فروق وصفية؛ لا تثبت السببية.",
         8.57, 6.43, 3.95, 0.30, 11.5, MUTED)

# 6. Discounts
slide = content_slide(
    "س5 | الخصم والطلب: ارتباط أضعف بلا عروض",
    "المصدر: notebooks/02_analysis_and_kpis.ipynb، س5.",
    "معاملات ارتباط وصفية وليست تقديراً مستقلاً لعلاقة الخصم بالطلب",
)
add_chart(slide, "discount_vs_demand_scatter.png")
side_panel(slide, "Pearson r | Spearman ρ")
add_text(
    slide,
    "جميع الصفوف المؤهلة\n456,548 صفاً\nPearson  0.205188\nSpearman 0.121813",
    8.57, 2.36, 3.95, 1.35, 15.5, NAVY, True, line_spacing=1.10,
)
rectangle(slide, 8.62, 3.92, 3.78, 0.012, LINE)
add_text(
    slide,
    "بلا عرض بريد ولا تمييز للصفحة\n388,874 صفاً\nPearson  0.025801\nSpearman 0.022589",
    8.57, 4.18, 3.95, 1.35, 15.5, TEAL, True, line_spacing=1.10,
)
add_text(
    slide,
    "ارتباطات المجموعة بلا عروض أضعف بكثير من الارتباطات الإجمالية.",
    8.57, 5.88, 3.95, 0.72, 12.5,
)

# 7. Buffer-stock priorities
slide = content_slide(
    "س6 | أولويات مراجعة المخزون الاحتياطي",
    "المصدر: notebooks/02_analysis_and_kpis.ipynb، س6.",
    "الترتيب يجمع متوسط رتبة حجم الطلب ومتوسط رتبة التذبذب؛ وليس كمية احتياطي",
)
add_chart(slide, "meal_buffer_stock_priorities.png")
side_panel(slide, "أعلى خمس أولويات")
priority_rows = [
    "1 | وجبة 2290: 67,381.400 طلباً/أسبوع؛ CV 0.899980",
    "2 | وجبة 1971: 39,507.724138؛ CV 1.103721",
    "3 | وجبة 1754: 47,021.096552؛ CV 0.886794",
    "4 | وجبة 2490: 29,673.000؛ CV 0.942248 (125 أسبوعاً)",
    "5 | وجبة 1727: 32,661.979310؛ CV 0.804441",
]
for index, row in enumerate(priority_rows):
    y = 2.28 + index * 0.75
    panel(slide, 8.55, y, 4.02, 0.63, PALE_TEAL if index == 0 else WHITE)
    add_text(slide, row, 8.70, y + 0.10, 3.70, 0.43,
             11.4 if index != 3 else 10.7, INK, index == 0, line_spacing=1.0)
add_text(
    slide,
    "الأولوية توجه المراجعة؛ يلزم التحقق من مستويات المخزون والوصفات "
    "قبل تحويلها إلى كميات شراء.",
    8.58, 6.20, 3.94, 0.55, 11.5, MUTED,
)

# 8. Forecast and action plan
slide = content_slide(
    "من التنبؤ الأسبوعي إلى قرار الشراء",
    "المصدر: notebooks/03_ml_forecasting.ipynb؛ README.md، التنبؤ والتوصيات.",
    "توقعات لدعم القرار؛ تُراجع مع بيانات المخزون والتشغيل قبل تنفيذ الشراء",
)
metric(slide, 0.55, 1.48, 3.90, 1.08, "65.475",
       "MAE | Random Forest", PALE_TEAL, TEAL, 24, 12)
metric(slide, 4.72, 1.48, 3.90, 1.08, "81.783",
       "MAE | خط الأساس lag_1", PALE_GOLD, "9B6B13", 24, 12)
metric(slide, 8.89, 1.48, 3.90, 1.08, "+19.94%",
       "تحسن عن خط الأساس وفق التقرير", PALE_CORAL, CORAL, 24, 12)

panel(slide, 0.55, 2.78, 5.95, 2.18)
add_text(slide, "توقعات test.csv", 0.82, 3.02, 5.38, 0.42, 19, NAVY, True)
add_text(slide, "6,787,236 طلباً إجمالياً\n32,573 سجلاً | الأسابيع 146–155",
         0.82, 3.53, 5.38, 0.80, 18, TEAL, True, line_spacing=1.12)
add_text(
    slide,
    "راجعي توقعات كل أسبوع ووجبة، قارنيها بالمخزون، ثم حوّليها للمواد "
    "الخام عبر الوصفات وأزمنة التوريد.",
    0.82, 4.38, 5.38, 0.48, 11, INK,
)

panel(slide, 6.78, 2.78, 6.01, 2.18)
add_text(slide, "ثلاثة قرارات قابلة للمتابعة", 7.05, 3.02, 5.47, 0.42, 18, NAVY, True)
add_text(
    slide,
    "• راجعوا توافر الفئات الخمس الأعلى (81.40%)؛ KPI: التوفر، النفاد، والهدر.\n"
    "• ابدؤوا مراجعة الاحتياطي من الوجبات الأعلى رتبة؛ KPI: النفاد والهدر لكل وجبة.\n"
    "• قارنوا التوقع بالطلب الفعلي أسبوعياً؛ KPI: MAE بعد ظهور النتائج.",
    7.05, 3.51, 5.45, 1.25, 12.2, INK, line_spacing=1.05,
)

panel(slide, 0.55, 5.18, 12.24, 1.48, "EAF0F5")
add_text(slide, "حدود مهمة", 0.82, 5.39, 11.70, 0.34, 15, NAVY, True)
add_text(
    slide,
    "لا توجد تواريخ تقويمية حقيقية؛ رموز المدن مشفّرة؛ الارتباط لا يثبت "
    "السببية؛ ولا تتضمن البيانات طلباً فعلياً لفترة الاختبار أو وصفات المواد "
    "الخام ومستويات المخزون وأزمنة التوريد.",
    0.82, 5.82, 11.70, 0.60, 12.5, INK,
)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUTPUT)

# Reopen the package and verify slide, chart, and Arabic-text counts.
check = Presentation(OUTPUT)
slides_text = [
    shape.text_frame.text
    for slide in check.slides
    for shape in slide.shapes
    if getattr(shape, "has_text_frame", False)
]
arabic_count = sum(
    1 for value in slides_text for character in value
    if "\u0600" <= character <= "\u06ff"
)
picture_count = sum(
    1 for slide in check.slides for shape in slide.shapes
    if shape.shape_type == 13
)
if len(check.slides) != 8 or picture_count != 6 or arabic_count == 0:
    raise RuntimeError(
        f"Validation failed: slides={len(check.slides)}, "
        f"pictures={picture_count}, Arabic chars={arabic_count}"
    )
print(f"Created: {OUTPUT}")
print(f"Slides: {len(check.slides)}; charts: {picture_count}; Arabic chars: {arabic_count}")

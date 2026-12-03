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
OUTPUT = Path(os.environ.get("PRESENTATION_OUTPUT", ROOT / "reports" / "presentation.pptx"))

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
prs.core_properties.title = "تحليل الطلب على الوجبات | عرض تنفيذي"
prs.core_properties.subject = "دعم التخطيط الأسبوعي للطلب والمخزون"
prs.core_properties.author = "Food Demand Analysis"


def rgb(value):
    return RGBColor.from_string(value)


def background(slide, value=BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(value)


def shape(slide, x, y, width, height, fill, rounded=False, outline=None):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    item = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(width), Inches(height))
    item.fill.solid()
    item.fill.fore_color.rgb = rgb(fill)
    if outline:
        item.line.color.rgb = rgb(outline)
        item.line.width = Pt(0.7)
    else:
        item.line.fill.background()
    if rounded:
        item.adjustments[0] = 0.08
    return item


def text(slide, value, x, y, width, height, size=16, fill=INK,
         bold=False, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.TOP,
         margin=0.05, line_spacing=1.08):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(width), Inches(height))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    frame.vertical_anchor = valign

    for row_index, row in enumerate(str(value).split("\n")):
        paragraph = frame.paragraphs[0] if row_index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.line_spacing = line_spacing
        paragraph.space_after = Pt(3 if row_index else 0)
        paragraph._p.get_or_add_pPr().set("rtl", "1")
        # Keep numeric and Latin runs in an English locale while retaining Arabic RTL.
        tokens = re.split(r"([+-]?\d[\d,]*(?:\.\d+)?%?|[A-Za-z][A-Za-z0-9._/-]*)", row)
        for token in tokens:
            if not token:
                continue
            run = paragraph.add_run()
            run.text = token
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = rgb(fill)
            properties = run._r.get_or_add_rPr()
            is_latin = bool(re.fullmatch(r"[+-]?[A-Za-z0-9][A-Za-z0-9,._/%+-]*", token))
            properties.set("lang", "en-US" if is_latin else "ar-SA")
            complex_script = OxmlElement("a:cs")
            complex_script.set("typeface", FONT)
            properties.append(complex_script)
    return box


def card(slide, x, y, width, height, fill=WHITE):
    return shape(slide, x, y, width, height, fill, rounded=True, outline=LINE)


def header(slide, title, source, subtitle=None):
    shape(slide, 0, 0, 13.333, 0.08, TEAL)
    text(slide, title, 0.62, 0.24, 12.05, 0.58, 25, NAVY, True)
    if subtitle:
        text(slide, subtitle, 0.65, 0.84, 12.0, 0.34, 11.5, MUTED)
    shape(slide, 0.55, 7.03, 12.25, 0.012, LINE)
    text(slide, source, 0.65, 7.08, 12.0, 0.22, 9.2, MUTED)


def slide_with_header(title, source, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background(slide)
    header(slide, title, source, subtitle)
    return slide


def add_chart(slide, filename, x, y, width, height):
    path = FIGURES / filename
    if not path.is_file():
        raise FileNotFoundError(path)
    card(slide, x, y, width, height)
    with Image.open(path) as image:
        ratio = image.width / image.height
    max_width = width - 0.32
    max_height = height - 0.30
    draw_width = min(max_width, max_height * ratio)
    draw_height = draw_width / ratio
    draw_x = x + (width - draw_width) / 2
    draw_y = y + (height - draw_height) / 2
    return slide.shapes.add_picture(
        str(path), Inches(draw_x), Inches(draw_y),
        width=Inches(draw_width), height=Inches(draw_height),
    )


def metric(slide, x, y, width, height, value, label,
           tint=PALE_TEAL, value_color=TEAL, value_size=22, label_size=11):
    card(slide, x, y, width, height, tint)
    text(slide, value, x + 0.12, y + 0.10, width - 0.24, 0.43,
         value_size, value_color, True)
    text(slide, label, x + 0.14, y + 0.55, width - 0.28, height - 0.62,
         label_size, INK)


def add_panel_heading(slide, title, x, y, width):
    text(slide, title, x, y, width, 0.38, 17, NAVY, True)


# 1. Title and project scope
slide = prs.slides.add_slide(prs.slide_layouts[6])
background(slide, NAVY)
shape(slide, 12.95, 0, 0.38, 7.5, TEAL)
shape(slide, 0.65, 0.76, 0.10, 1.42, GOLD)
text(slide, "تحليل الطلب على الوجبات", 1.02, 0.72, 11.3, 0.82, 34, WHITE, True)
text(slide, "تقرير تنفيذي لدعم التخطيط الأسبوعي للطلب والمخزون",
     1.02, 1.62, 11.3, 0.46, 19, "D2DEE9")
text(
    slide,
    "الهدف: تحويل سجل الطلبات إلى مؤشرات عملية تساعد العمليات على مراجعة "
    "الشراء، ومخاطر النفاد والهدر، وقراءة ارتباط العروض بالطلب.",
    1.02, 2.30, 11.3, 0.78, 16, WHITE, line_spacing=1.12,
)
scope = [
    ("145", "أسبوعاً مرصوداً", TEAL),
    ("77", "مركز تجهيز", GOLD),
    ("51", "وجبة", CORAL),
]
for index, (value, label, accent) in enumerate(scope):
    x = 1.02 + index * 3.78
    card(slide, x, 3.65, 3.36, 1.48, "203A56")
    shape(slide, x + 3.12, 3.86, 0.07, 1.08, accent)
    text(slide, value, x + 0.18, 3.84, 2.72, 0.56, 29, WHITE, True)
    text(slide, label, x + 0.18, 4.48, 2.72, 0.38, 14, "D2DEE9")
text(slide, "ملخص النتائج والتوصيات العملية", 1.02, 5.85, 11.3, 0.42,
     16, "78D0CB", True)
text(slide, "المصادر: دفاتر التحليل والتنبؤ، README.md.",
     1.02, 7.05, 11.3, 0.20, 9.3, "B6C7D6")

# 2. Operational problems
slide = slide_with_header(
    "ما المشكلات التشغيلية التي يستهدفها التحليل؟",
    "المصدر: هدف المشروع في AGENTS.md وREADME.md؛ صياغة المشكلة ليست نتيجة سببية مقاسة.",
    "تحديات العمل المطروحة، ثم ما يمكن قياسه من البيانات",
)
card(slide, 0.65, 1.48, 5.92, 4.95, WHITE)
shape(slide, 6.32, 1.75, 0.08, 0.50, GOLD)
text(slide, "تقدير الشراء يدوياً", 0.98, 1.74, 5.03, 0.48, 20, NAVY, True)
text(
    slide,
    "الاعتماد على التقدير الشخصي في المراكز قد يرفع مخاطر:\n\n"
    "• فائض المواد سريعة التلف في الأسابيع الهادئة.\n"
    "• نفاد بعض الوجبات في الأسابيع ذات الطلب المرتفع.\n\n"
    "التحليل يوفّر مؤشرات طلب أسبوعية وأولويات مراجعة، لكنه لا يحسب "
    "كمية المواد الخام مباشرة.",
    0.98, 2.38, 5.03, 3.72, 16, INK, line_spacing=1.12,
)
card(slide, 6.78, 1.48, 5.92, 4.95, WHITE)
shape(slide, 12.42, 1.75, 0.08, 0.50, TEAL)
text(slide, "قياس التسويق والتسعير", 7.12, 1.74, 5.02, 0.48, 20, NAVY, True)
text(
    slide,
    "الحاجة إلى قراءة رقمية للارتباط بين الطلب وكل من:\n\n"
    "• البريد الترويجي.\n"
    "• إبراز الوجبة في الصفحة الرئيسية.\n"
    "• السعر المدفوع مقارنة بالسعر الأساسي.\n\n"
    "المقارنات في هذا التقرير وصفية؛ لا تثبت وحدها أن العرض أو السعر "
    "كان سبب اختلاف الطلب.",
    7.12, 2.38, 5.02, 3.72, 16, INK, line_spacing=1.12,
)

# 3. Method, data quality, tools and AI
slide = slide_with_header(
    "كيف أُنجز التحليل؟",
    "المصدر: notebooks/01_data_preparation.ipynb؛ docs/cleaning_decisions.md؛ README.md.",
    "مراجعة الجودة، ثم التحليل الإحصائي والتنبؤ مع تتبّع الصفوف ومجموع الطلبات",
)
metric(slide, 0.62, 1.36, 3.82, 0.94, "456,548", "سجل طلبات")
metric(slide, 4.76, 1.36, 3.82, 0.94, "0", "قيم مفقودة و0 صف مكرر", PALE_GOLD, "9B6B13")
metric(slide, 8.90, 1.36, 3.82, 0.94, "119,557,485", "مجموع الطلبات المحفوظ بعد الربط", PALE_CORAL, CORAL, 19)

card(slide, 0.62, 2.55, 6.00, 3.92)
add_panel_heading(slide, "فحوص الجودة وقرارات الإبقاء", 0.92, 2.80, 5.40)
text(
    slide,
    "• 116,101 صفاً فيها checkout_price أعلى من base_price؛ أُبقيت للتحقق من قواعد التسعير.\n"
    "• 32,937 قيمة طلب مرشحة للمراجعة وفق IQR؛ جميعها أعلى من الحد العلوي 729، ولم تُحذف آلياً.\n"
    "• 6 وجبات لها أسابيع غير ظاهرة؛ رُصدت 222 حالة غياب (وجبة، أسبوع) عبر المراكز، ولم تُستكمل آلياً.\n"
    "• طُبع عدد الصفوف ومجموع الطلبات قبل الربط والتصفية وبعدهما؛ حافظ الربط على الإجمالي.",
    0.92, 3.36, 5.42, 2.82, 13.1, INK, line_spacing=1.1,
)

card(slide, 6.78, 2.55, 5.94, 3.92)
add_panel_heading(slide, "الأدوات والذكاء الاصطناعي", 7.08, 2.80, 5.30)
text(
    slide,
    "Python: pandas وNumPy، الاختبارات الإحصائية، matplotlib وseaborn، وscikit-learn.\n\n"
    "قواعد المشروع: AGENTS.md يحدد قراءة البيانات الخام فقط، وتتبّع الصفوف ومجاميع الطلبات، "
    "وتجنب الادعاء السببي.\n\n"
    "دعم Copilot: Find Skills والمهارات المخصصة لتحليل البيانات، والتصوير، وكتابة التقرير، "
    "ومؤشرات الطلب، ومقارنات العروض.",
    7.08, 3.36, 5.30, 2.82, 13.5, INK, line_spacing=1.1,
)

# 4. Demand concentration and weekly range
slide = slide_with_header(
    "أين يتركز الطلب، وكيف يتغير أسبوعياً؟",
    "المصدر: notebooks/02_analysis_and_kpis.ipynb، س1 وس2؛ reports/figures/.",
    "الطلب مجمّع على الأسابيع المرصودة، وحصص الفئات من عدد الطلبات",
)
add_chart(slide, "weekly_demand_trend.png", 0.52, 1.42, 6.02, 3.80)
add_chart(slide, "category_pareto_80.png", 6.79, 1.42, 6.02, 3.80)
metric(slide, 0.65, 5.43, 3.78, 1.18, "1,303,457",
       "الذروة في الأسبوع 48", PALE_TEAL, TEAL, 23, 12)
metric(slide, 4.57, 5.43, 3.78, 1.18, "380,065",
       "القاع في الأسبوع 62", PALE_GOLD, "9B6B13", 23, 12)
metric(slide, 8.49, 5.43, 4.15, 1.18, "5 فئات | 81.40%",
       "Beverages وحدها 33.8586% (نحو 33.9%)", PALE_CORAL, CORAL, 20, 12)
text(slide, "بلغ متوسط الطلب الأسبوعي 824,534.38؛ والذروة تزيد على القاع بأكثر من 3.4 أضعاف.",
     0.72, 6.70, 11.9, 0.25, 11.3, MUTED)

# 5. Fulfilment-center performance
slide = slide_with_header(
    "أداء مراكز التجهيز يرتبط بالنوع والمساحة التشغيلية",
    "المصدر: notebooks/02_analysis_and_kpis.ipynb، س3؛ الرسم من reports/figures/.",
    "متوسطات TYPE_A/B/C هي متوسطات المراكز داخل كل نوع",
)
add_chart(slide, "center_type_weekly_orders_boxplot.png", 0.52, 1.43, 6.52, 5.30)
card(slide, 7.30, 1.43, 5.50, 5.30)
add_panel_heading(slide, "نتائج للمراجعة", 7.62, 1.76, 4.85)
text(slide, "أعلى إجمالي مرصود\nمركز 13 | 4,296,545 طلباً",
     7.62, 2.33, 4.82, 0.92, 17, TEAL, True)
text(
    slide,
    "متوسط الطلب الأسبوعي للمركز حسب النوع:\n"
    "TYPE_B  13,982.632701\n"
    "TYPE_A  11,063.114194\n"
    "TYPE_C    7,471.105263",
    7.62, 3.43, 4.82, 1.52, 15, INK, line_spacing=1.15,
)
metric(slide, 7.62, 5.28, 2.24, 1.02, "r = 0.721",
       "ارتباط Pearson مع op_area", PALE_TEAL, TEAL, 18, 10.5)
metric(slide, 10.03, 5.28, 2.42, 1.02, "ρ = 0.684",
       "ارتباط Spearman مع op_area", PALE_GOLD, "9B6B13", 18, 10.5)
text(slide, "ارتباط على مستوى المراكز؛ لا يثبت تفسيراً سببياً.",
     7.62, 6.42, 4.82, 0.25, 10.8, MUTED)

# 6. Promotions and discounts
slide = slide_with_header(
    "العروض تظهر فروقاً مرصودة؛ ارتباط الخصم أضعف عند عزلها",
    "المصدر: notebooks/02_analysis_and_kpis.ipynb، س4 وس5؛ reports/figures/.",
    "مقارنات وصفية، وليست قياساً سببياً",
)
add_chart(slide, "promotion_matched_comparison.png", 0.52, 1.40, 6.02, 3.82)
add_chart(slide, "discount_vs_demand_scatter.png", 6.79, 1.40, 6.02, 3.82)
card(slide, 0.52, 5.39, 6.02, 1.38)
add_panel_heading(slide, "مقارنة الوجبة والمركز نفسيهما", 0.78, 5.53, 5.48)
text(
    slide,
    "البريد: +391.891964 طلباً/زوج (2,830 زوجاً؛ +167.093473%).  "
    "الصفحة: +356.352650 (2,928 زوجاً؛ +149.114734%).",
    0.78, 5.98, 5.48, 0.63, 11.5, INK, line_spacing=1.08,
)
card(slide, 6.79, 5.39, 6.02, 1.38)
add_panel_heading(slide, "الارتباط بين الخصم والطلب | Pearson r", 7.05, 5.53, 5.48)
text(
    slide,
    "كل الصفوف: 0.205188. بلا عرض بريد ولا تمييز صفحة: 0.025801. "
    "ومع العرضين معاً، متوسط النسبة داخل الأزواج +245.178561%.",
    7.05, 5.98, 5.48, 0.63, 11.5, INK, line_spacing=1.08,
)

# 7. Reserve-stock priorities
slide = slide_with_header(
    "أولويات مراجعة المخزون الاحتياطي",
    "المصدر: notebooks/02_analysis_and_kpis.ipynb، س6؛ الرسم من reports/figures/.",
    "ترتيب يجمع متوسط رتبة حجم الطلب والتذبذب؛ لا يمثل كمية مخزون جاهزة",
)
add_chart(slide, "meal_buffer_stock_priorities.png", 0.52, 1.43, 6.10, 5.28)
card(slide, 6.88, 1.43, 5.92, 5.28)
add_panel_heading(slide, "الترتيب المقترح للمراجعة", 7.17, 1.73, 5.30)
priority_rows = [
    ("1", "2290", "67,381.400", "0.899980"),
    ("2", "1971", "39,507.724138", "1.103721"),
    ("3", "1754", "47,021.096552", "0.886794"),
    ("4", "2490", "29,673.000", "0.942248"),
    ("5", "1727", "32,661.979310", "0.804441"),
]
text(slide, "الترتيب   الوجبة   متوسط أسبوعي   معامل التذبذب",
     7.16, 2.18, 5.30, 0.38, 10.5, MUTED, True)
for index, (rank, meal, mean, cv) in enumerate(priority_rows):
    y = 2.63 + index * 0.62
    panel_fill = PALE_TEAL if index == 0 else WHITE
    card(slide, 7.14, y, 5.34, 0.52, panel_fill)
    text(slide, f"{rank}     {meal}       {mean}       {cv}",
         7.30, y + 0.09, 5.02, 0.31, 11.1, INK, index == 0)
text(slide, "الوجبة 2490 مرصودة في 125 أسبوعاً. راجعوا التوفر والوصفات قبل تحديد أي احتياطي.",
     7.17, 5.93, 5.25, 0.50, 11.2, MUTED)

# 8. Forecast, recommendations, limitations
slide = slide_with_header(
    "من التنبؤ إلى قرارات شراء قابلة للمتابعة",
    "المصدر: notebooks/03_ml_forecasting.ipynb وREADME.md؛ نتائج التوصيات من الدفاتر.",
    "التوقعات مدخل للتخطيط الأسبوعي، وليست أمراً تلقائياً بالشراء",
)
metric(slide, 0.58, 1.31, 3.90, 0.92, "65.475",
       "MAE | Random Forest", PALE_TEAL, TEAL, 22, 10.8)
metric(slide, 4.72, 1.31, 3.90, 0.92, "81.783",
       "MAE | خط الأساس للأسبوع السابق", PALE_GOLD, "9B6B13", 22, 10.8)
metric(slide, 8.86, 1.31, 3.90, 0.92, "+19.94%",
       "تحسن عن خط الأساس حسب README.md", PALE_CORAL, CORAL, 22, 10.8)
text(
    slide,
    "اختبار test.csv: 6,787,236 طلباً متوقعاً عبر 32,573 سجلاً، للأسابيع 146–155. "
    "استخدموا توقع الأسبوع والوجبة، قارِنوه بالمخزون، ثم حوّلوه لمواد خام بالاعتماد على الوصفات وأزمنة التوريد.",
    0.78, 2.39, 11.78, 0.70, 13.2, NAVY, True, line_spacing=1.1,
)

recommendations = [
    (
        "قرار | تخطيط الشراء",
        "الدليل: MAE 65.475 مقابل 81.783؛ مجموع test.csv هو 6,787,236.",
        "KPI: MAE بعد ظهور الطلب الفعلي، مع نفاد المخزون والهدر.",
        PALE_TEAL,
    ),
    (
        "قرار | مراجعة الاحتياطي",
        "الدليل: الوجبة 2290 متوسطها 67,381.400 أسبوعياً؛ والوجبة 1971 معامل تذبذبها 1.103721.",
        "KPI: حالات النفاد والهدر لكل وجبة ذات أولوية.",
        PALE_GOLD,
    ),
    (
        "قرار | تقييم العروض",
        "الدليل: فرق البريد +391.891964 طلباً/زوج؛ الصفحة +356.352650.",
        "KPI: فرق الطلب بين الأزواج المتطابقة، وتكلفة العرض أو الهامش عند توفرهما.",
        PALE_CORAL,
    ),
]
for index, (title, evidence, kpi, tint) in enumerate(recommendations):
    x = 0.58 + index * 4.14
    card(slide, x, 3.22, 3.90, 2.02, tint)
    text(slide, title, x + 0.16, 3.39, 3.56, 0.35, 14.2, NAVY, True)
    text(slide, evidence, x + 0.16, 3.84, 3.56, 0.70, 11.3, INK, line_spacing=1.05)
    text(slide, kpi, x + 0.16, 4.62, 3.56, 0.47, 10.8, INK, line_spacing=1.02)

card(slide, 0.58, 5.53, 12.18, 1.15, "EAF0F5")
text(slide, "حدود التحليل", 0.84, 5.68, 11.65, 0.29, 14, NAVY, True)
text(
    slide,
    "لا تتوفر تواريخ تقويمية حقيقية؛ رموز المدن (city_code) مشفّرة؛ الارتباط لا يثبت السببية. "
    "ولا تتضمن البيانات وصفات المواد الخام أو مستويات المخزون أو أزمنة التوريد، ولا طلباً فعلياً لفترة الاختبار.",
    0.84, 6.06, 11.65, 0.48, 11.2, INK,
)


def validate():
    if len(prs.slides) != 8:
        raise RuntimeError(f"Expected 8 slides, got {len(prs.slides)}")
    pictures = [
        item for current in prs.slides for item in current.shapes
        if item.shape_type == 13
    ]
    if len(pictures) != 6:
        raise RuntimeError(f"Expected 6 embedded figures, got {len(pictures)}")
    text_boxes = [
        (slide_index, item)
        for slide_index, current in enumerate(prs.slides, start=1)
        for item in current.shapes
        if getattr(item, "has_text_frame", False) and item.text_frame.text.strip()
    ]
    for slide_index, text_box in text_boxes:
        for picture in [
            item for item in prs.slides[slide_index - 1].shapes
            if item.shape_type == 13
        ]:
            overlaps = (
                text_box.left < picture.left + picture.width
                and text_box.left + text_box.width > picture.left
                and text_box.top < picture.top + picture.height
                and text_box.top + text_box.height > picture.top
            )
            if overlaps:
                raise RuntimeError(
                    f"Text overlaps a figure on slide {slide_index}: {text_box.name}"
                )
    extracted = "\n".join(
        item.text_frame.text for _, item in text_boxes
    )
    arabic_characters = sum(
        1 for character in extracted if "\u0600" <= character <= "\u06ff"
    )
    if arabic_characters == 0 or "?" in extracted:
        raise RuntimeError("Arabic text is missing or corrupted")
    if not all(
        number in extracted
        for number in (
            "456,548", "119,557,485", "116,101", "32,937",
            "81.40%", "33.8586%", "1,303,457", "380,065",
            "13,982.632701", "+391.891964", "+356.352650",
            "0.205188", "0.025801", "67,381.400",
            "65.475", "81.783", "+19.94%", "6,787,236",
        )
    ):
        raise RuntimeError("One or more required report metrics are missing")


OUTPUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUTPUT)
reopened = Presentation(OUTPUT)
validate()
print(f"Created: {OUTPUT}")
arabic_total = sum(
    1
    for current in reopened.slides
    for item in current.shapes
    if getattr(item, "has_text_frame", False)
    for character in item.text_frame.text
    if "\u0600" <= character <= "\u06ff"
)
print(
    f"Slides: {len(reopened.slides)}; figures: "
    f"{sum(1 for current in reopened.slides for item in current.shapes if item.shape_type == 13)}; "
    f"Arabic characters: {arabic_total}"
)

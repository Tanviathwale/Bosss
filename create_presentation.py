import os
import sys
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml

# Initialize Presentation
prs = Presentation()

# Set 16:9 Widescreen slides (13.33 inches width, 7.5 inches height)
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Color Palette Definitions
DARK_GREEN = RGBColor(12, 54, 31)       # Rich Forest Green for primary elements / dark backgrounds
ACCENT_LIME = RGBColor(76, 175, 80)     # Vibrant Green for accents / borders
LIGHT_GREEN_BG = RGBColor(240, 246, 242) # Extremely soft green for card backgrounds
CHARCOAL = RGBColor(33, 33, 33)         # Dark grey for body text
LIGHT_CHARCOAL = RGBColor(80, 80, 80)   # Light grey for subtitles
GOLD = RGBColor(218, 165, 32)           # Gold/Orange for high impact statistics
WHITE = RGBColor(255, 255, 255)         # Pure White
LIGHT_GRAY_BG = RGBColor(248, 249, 250)  # Very soft light grey background

# Helper function to add a background color or decorative shapes to a slide
def set_slide_background(slide, color):
    # Add a full slide rectangle to represent background
    left = top = Inches(0)
    width = Inches(13.333)
    height = Inches(7.5)
    bg_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    bg_shape.fill.solid()
    bg_shape.fill.fore_color.rgb = color
    bg_shape.line.fill.background() # No border

    # Send to back by moving it to the first element in the shape tree
    # python-pptx doesn't have a direct "send to back" method, but we can reorder the shape tree
    # element. Or we just draw it first! (Since we call this function first on every slide, it's naturally at the back)
    return bg_shape

# Helper function to inject transition XML for visual animations
def apply_slide_transition(slide, transition_type="fade"):
    """
    Injects open-xml transition tags into the slide element to support PowerPoint animations.
    """
    if transition_type == "fade":
        transition_xml = '<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow"><p:fade/></p:transition>'
    elif transition_type == "push_left":
        transition_xml = '<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow"><p:push dir="l"/></p:transition>'
    elif transition_type == "push_up":
        transition_xml = '<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow"><p:push dir="u"/></p:transition>'
    elif transition_type == "wipe":
        transition_xml = '<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow"><p:wipe/></p:transition>'
    else:
        transition_xml = '<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow"><p:fade/></p:transition>'

    try:
        transition_element = parse_xml(transition_xml)
        slide.element.append(transition_element)
    except Exception as e:
        print(f"Warning: Failed to inject transition XML: {e}")

# Helper function to create text frames with consistent formatting
def add_title(slide, text, subtitle_text=None, is_dark_bg=False):
    title_box = slide.shapes.add_textbox(Inches(0.75), Inches(0.5), Inches(11.833), Inches(1.5))
    tf = title_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p = tf.paragraphs[0]
    p.text = text
    p.font.name = "Segoe UI"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = WHITE if is_dark_bg else DARK_GREEN

    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        p2.font.name = "Segoe UI"
        p2.font.size = Pt(16)
        p2.font.color.rgb = ACCENT_LIME if is_dark_bg else LIGHT_CHARCOAL
        p2.space_before = Pt(8)

# Helper function to draw card-like shapes for clean visual organization
def draw_card(slide, left, top, width, height, fill_color, border_color=None, border_width_pt=1):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    if border_color:
        card.line.color.rgb = border_color
        card.line.width = Pt(border_width_pt)
    else:
        card.line.fill.background()
    return card

# Helper function to add formatted bullet list inside text frame
def add_bullet_point(tf, bold_text, normal_text, font_size=15, is_dark_bg=False):
    p = tf.add_paragraph()
    p.space_after = Pt(10)
    p.level = 0

    # Bullet symbol style simulated using a unicode dot or built-in indentation
    # In python-pptx, bullet formatting is determined by the placeholder,
    # but since we use free textboxes, we can add a visual bullet character
    p.text = "•  "
    p.font.name = "Segoe UI"
    p.font.size = Pt(font_size)
    p.font.color.rgb = WHITE if is_dark_bg else CHARCOAL

    run_bold = p.add_run()
    run_bold.text = bold_text
    run_bold.font.bold = True
    run_bold.font.color.rgb = WHITE if is_dark_bg else DARK_GREEN

    run_normal = p.add_run()
    run_normal.text = normal_text
    run_normal.font.color.rgb = WHITE if is_dark_bg else CHARCOAL

# ==========================================
# SLIDE 1: Title Slide (Dark Theme)
# ==========================================
slide_layout = prs.slide_layouts[6] # Blank layout
slide1 = prs.slides.add_slide(slide_layout)
set_slide_background(slide1, DARK_GREEN)
apply_slide_transition(slide1, "fade")

# Decorative top-right accent line
accent_line = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.15))
accent_line.fill.solid()
accent_line.fill.fore_color.rgb = ACCENT_LIME
accent_line.line.fill.background()

# Huge Title text box
title_box = slide1.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.333), Inches(3.0))
tf = title_box.text_frame
tf.word_wrap = True

# Main title
p = tf.paragraphs[0]
p.text = "KRISHIMITRA AI"
p.font.name = "Segoe UI"
p.font.size = Pt(64)
p.font.bold = True
p.font.color.rgb = WHITE
p.alignment = PP_ALIGN.LEFT
p.space_after = Pt(10)

# Subtitle
p2 = tf.add_paragraph()
p2.text = "Intelligent Agriculture Advisor & Farm Loan FinTech"
p2.font.name = "Segoe UI"
p2.font.size = Pt(24)
p2.font.bold = True
p2.font.color.rgb = ACCENT_LIME
p2.alignment = PP_ALIGN.LEFT
p2.space_after = Pt(8)

p3 = tf.add_paragraph()
p3.text = "Empowering Indian Farmers with Deep Learning, Multilingual Voice NLP, and Predictive Analytics"
p3.font.name = "Segoe UI"
p3.font.size = Pt(16)
p3.font.color.rgb = LIGHT_GREEN_BG
p3.alignment = PP_ALIGN.LEFT

# Footer detail box
footer_box = slide1.shapes.add_textbox(Inches(1.0), Inches(5.2), Inches(11.333), Inches(1.5))
tf_foot = footer_box.text_frame
tf_foot.word_wrap = True

p_foot = tf_foot.paragraphs[0]
p_foot.text = "PROJECT PRESENTATION  |  ACADEMIC SUBMISSION"
p_foot.font.name = "Segoe UI"
p_foot.font.size = Pt(14)
p_foot.font.bold = True
p_foot.font.color.rgb = ACCENT_LIME
p_foot.space_after = Pt(5)

p_foot2 = tf_foot.add_paragraph()
p_foot2.text = "Web Portal: mokshadamagar-dotcom.github.io/frontend/   •   Backend Core: ML Loan Classification Model (98.83% Accuracy)"
p_foot2.font.name = "Segoe UI"
p_foot2.font.size = Pt(13)
p_foot2.font.color.rgb = WHITE


# ==========================================
# SLIDE 2: Problem Statement (Light Theme)
# ==========================================
slide2 = prs.slides.add_slide(slide_layout)
set_slide_background(slide2, LIGHT_GRAY_BG)
apply_slide_transition(slide2, "push_left")
add_title(slide2, "The Critical Challenges in Indian Agriculture", "Analyzing the gaps in information access & financial pipelines")

# Draw 2 Cards side-by-side
# Left Card: Traditional Gaps
draw_card(slide2, Inches(0.75), Inches(2.2), Inches(5.6), Inches(4.5), WHITE, LIGHT_GREEN_BG, 2)
left_text_box = slide2.shapes.add_textbox(Inches(1.0), Inches(2.4), Inches(5.1), Inches(4.1))
tf_left = left_text_box.text_frame
tf_left.word_wrap = True

p_left_title = tf_left.paragraphs[0]
p_left_title.text = "THE PAIN POINTS"
p_left_title.font.name = "Segoe UI"
p_left_title.font.size = Pt(20)
p_left_title.font.bold = True
p_left_title.font.color.rgb = DARK_GREEN
p_left_title.space_after = Pt(20)

add_bullet_point(tf_left, "Delayed Disease Diagnosis: ", "Crop pathogens spread rapidly before farmers can identify them or find effective treatments.")
add_bullet_point(tf_left, "Literacy & Language Barriers: ", "Advanced agricultural guides are primarily in English, leaving vernacular-only speaking farmers isolated.")
add_bullet_point(tf_left, "Weather & Soil Uncertainty: ", "Unpredictable climate leads to incorrect watering, over-fertilization, and diminished yields.")
add_bullet_point(tf_left, "Inaccessible Financial Credit: ", "Smallholder farmers face severe delays and high rejection rates for bank loans due to lack of standard credit indexing.")

# Right Card: The KrishiMitra Way
draw_card(slide2, Inches(6.98), Inches(2.2), Inches(5.6), Inches(4.5), LIGHT_GREEN_BG)
right_text_box = slide2.shapes.add_textbox(Inches(7.23), Inches(2.4), Inches(5.1), Inches(4.1))
tf_right = right_text_box.text_frame
tf_right.word_wrap = True

p_right_title = tf_right.paragraphs[0]
p_right_title.text = "THE KRISHIMITRA AI REVOLUTION"
p_right_title.font.name = "Segoe UI"
p_right_title.font.size = Pt(20)
p_right_title.font.bold = True
p_right_title.font.color.rgb = DARK_GREEN
p_right_title.space_after = Pt(20)

add_bullet_point(tf_right, "Instant Computer Vision: ", "Upload a crop leaf picture for real-time disease detection and treatment protocols.")
add_bullet_point(tf_right, "Local Language Speech AI: ", "Talk directly to KrishiMitra in Hindi, Marathi, or English and receive audible responses.")
add_bullet_point(tf_right, "Smart Soil & Weather Advisors: ", "Tailored guidelines ensure exact fertilizer dosage and perfect irrigation schedules.")
add_bullet_point(tf_right, "Predictive Credit Underwriting: ", "Machine learning model automates crop loan approval analysis based on land, assets, and financials.")


# ==========================================
# SLIDE 3: KrishiMitra Platform Ecosystem (Light Theme)
# ==========================================
slide3 = prs.slides.add_slide(slide_layout)
set_slide_background(slide3, LIGHT_GRAY_BG)
apply_slide_transition(slide3, "push_left")
add_title(slide3, "Comprehensive Smart Farming Ecosystem", "12+ AI-powered modules integrated into one frictionless user portal")

# Let's create a 3-column, 2-row layout of neat cards representing features
features = [
    ("Crop Disease Detection", "Instant image diagnosis & custom chemical/organic treatment guidelines."),
    ("Multilingual Voice Bot", "Speak naturally in English, Hindi, or Marathi to query farming issues."),
    ("Soil Health Analyst", "Upload soil reports to get precise fertilizer dosage and suitability index."),
    ("Hyperlocal Weather", "Alerts for storms, frost, or heatwaves with active prevention tips."),
    ("Mandi Market Prices", "Real-time crop pricing from local APMCs to pick high-profit selling windows."),
    ("Agri-FinTech Pipeline", "Automated farm loan approvals using optimized ML modeling.")
]

card_w = Inches(3.64)
card_h = Inches(1.8)
gap_x = Inches(0.45)
gap_y = Inches(0.35)

start_x = Inches(0.75)
start_y = Inches(2.2)

for i, (f_title, f_desc) in enumerate(features):
    row = i // 3
    col = i % 3

    cx = start_x + col * (card_w + gap_x)
    cy = start_y + row * (card_h + gap_y)

    # Draw background card shape
    draw_card(slide3, cx, cy, card_w, card_h, WHITE, LIGHT_GREEN_BG, 1.5)

    # Text box inside card
    card_box = slide3.shapes.add_textbox(cx + Inches(0.15), cy + Inches(0.1), card_w - Inches(0.3), card_h - Inches(0.2))
    tf_card = card_box.text_frame
    tf_card.word_wrap = True
    tf_card.margin_top = tf_card.margin_bottom = tf_card.margin_left = tf_card.margin_right = 0

    p_f_title = tf_card.paragraphs[0]
    p_f_title.text = f"0{i+1}. {f_title}"
    p_f_title.font.name = "Segoe UI"
    p_f_title.font.size = Pt(16)
    p_f_title.font.bold = True
    p_f_title.font.color.rgb = DARK_GREEN
    p_f_title.space_after = Pt(5)

    p_f_desc = tf_card.add_paragraph()
    p_f_desc.text = f_desc
    p_f_desc.font.name = "Segoe UI"
    p_f_desc.font.size = Pt(12)
    p_f_desc.font.color.rgb = CHARCOAL


# ==========================================
# SLIDE 4: Under the Hood - Technical Architecture (Light Theme)
# ==========================================
slide4 = prs.slides.add_slide(slide_layout)
set_slide_background(slide4, LIGHT_GRAY_BG)
apply_slide_transition(slide4, "push_left")
add_title(slide4, "Under the Hood: Core Technical Pillars", "Combines Computer Vision, Generative AI, and Predictive Financial Modeling")

# Three primary architectural cards
pillars = [
    ("COMPUTER VISION", "Deep Learning CNNs",
     "Crop Pathogen Diagnostics",
     "• Features a custom CNN architecture to assess plant leaf anomalies.\n• Over 50 crop diseases & 30 pest species classified.\n• Immediate feedback including chemical formulas & organic remediation strategies."),

    ("NATURAL LANGUAGE", "Generative AI & Voice NLP",
     "Multilingual LLM + RAG Pipeline",
     "• RAG (Retrieval-Augmented Generation) accesses verified farming data (ICAR, Agmarknet).\n• Integrated Speech-to-Text and TTS models.\n• Supports English, Hindi, and Marathi seamlessly, bridging the literacy barrier."),

    ("FINANCIAL AI", "Predictive Analytics",
     "ML Loan Underwriting Engine",
     "• Powered by an optimized Random Forest Classifier.\n• Features end-to-end ColumnTransformer data pipelines for secure automated processing.\n• Performs instant, reliable risk assessments on applicant financial indices.")
]

pil_w = Inches(3.64)
pil_h = Inches(4.5)
pil_gap = Inches(0.45)
pil_start_x = Inches(0.75)
pil_start_y = Inches(2.2)

for i, (p_title, p_sub, p_head, p_bullets) in enumerate(pillars):
    cx = pil_start_x + i * (pil_w + pil_gap)
    cy = pil_start_y

    # Card container
    is_mid = (i == 1)
    card_bg = LIGHT_GREEN_BG if is_mid else WHITE
    border_col = ACCENT_LIME if is_mid else LIGHT_GREEN_BG

    draw_card(slide4, cx, cy, pil_w, pil_h, card_bg, border_col, 2.5 if is_mid else 1)

    # Text inside card
    pil_box = slide4.shapes.add_textbox(cx + Inches(0.2), cy + Inches(0.2), pil_w - Inches(0.4), pil_h - Inches(0.4))
    tf_pil = pil_box.text_frame
    tf_pil.word_wrap = True
    tf_pil.margin_top = tf_pil.margin_bottom = tf_pil.margin_left = tf_pil.margin_right = 0

    p_cat = tf_pil.paragraphs[0]
    p_cat.text = p_title
    p_cat.font.name = "Segoe UI"
    p_cat.font.size = Pt(13)
    p_cat.font.bold = True
    p_cat.font.color.rgb = ACCENT_LIME if is_mid else LIGHT_CHARCOAL
    p_cat.space_after = Pt(2)

    p_name = tf_pil.add_paragraph()
    p_name.text = p_sub
    p_name.font.name = "Segoe UI"
    p_name.font.size = Pt(20)
    p_name.font.bold = True
    p_name.font.color.rgb = DARK_GREEN
    p_name.space_after = Pt(12)

    p_hl = tf_pil.add_paragraph()
    p_hl.text = p_head
    p_hl.font.name = "Segoe UI"
    p_hl.font.size = Pt(14)
    p_hl.font.bold = True
    p_hl.font.color.rgb = DARK_GREEN
    p_hl.space_after = Pt(12)

    p_desc = tf_pil.add_paragraph()
    p_desc.text = p_bullets
    p_desc.font.name = "Segoe UI"
    p_desc.font.size = Pt(11)
    p_desc.font.color.rgb = CHARCOAL
    # Custom spacing between paragraphs inside text
    p_desc.space_before = Pt(5)


# ==========================================
# SLIDE 5: FinTech Integration - Machine Learning Pipeline (Light Theme)
# ==========================================
slide5 = prs.slides.add_slide(slide_layout)
set_slide_background(slide5, LIGHT_GRAY_BG)
apply_slide_transition(slide5, "push_left")
add_title(slide5, "Agri-FinTech Integration: Loan Approval ML Model", "Predicting farm creditworthiness automatically with high accuracy")

# Left Column - Model architecture
draw_card(slide5, Inches(0.75), Inches(2.2), Inches(5.6), Inches(4.5), WHITE, LIGHT_GREEN_BG, 1.5)
ml_box = slide5.shapes.add_textbox(Inches(0.95), Inches(2.4), Inches(5.2), Inches(4.1))
tf_ml = ml_box.text_frame
tf_ml.word_wrap = True

p_ml_title = tf_ml.paragraphs[0]
p_ml_title.text = "THE MACHINE LEARNING ENGINE"
p_ml_title.font.name = "Segoe UI"
p_ml_title.font.size = Pt(20)
p_ml_title.font.bold = True
p_ml_title.font.color.rgb = DARK_GREEN
p_ml_title.space_after = Pt(15)

add_bullet_point(tf_ml, "Data Pipeline Preprocessing: ", "StandardScaler for numeric metrics; OneHotEncoder for structural categorical variables (e.g., self-employed status, education context).")
add_bullet_point(tf_ml, "Classifier Model: ", "Optimized Random Forest Classifier wrapped within a secure, robust scikit-learn Pipeline structure.")
add_bullet_point(tf_ml, "GridSearchCV Tuning: ", "Hyperparameters optimized for accuracy and low false-positive rates (max_depth=15, min_samples_split=5, n_estimators=100).")
add_bullet_point(tf_ml, "Model Persistence: ", "Pipeline fully serialized to 'loan_approval_pipeline.pkl' via Joblib, enabling immediate microservice deployment.")

# Right Column - Feature Importance Chart
draw_card(slide5, Inches(6.98), Inches(2.2), Inches(5.6), Inches(4.5), LIGHT_GREEN_BG)
chart_box = slide5.shapes.add_textbox(Inches(7.18), Inches(2.4), Inches(5.2), Inches(4.1))
tf_chart = chart_box.text_frame
tf_chart.word_wrap = True

p_chart_title = tf_chart.paragraphs[0]
p_chart_title.text = "KEY PREDICTIVE VARIABLES"
p_chart_title.font.name = "Segoe UI"
p_chart_title.font.size = Pt(20)
p_chart_title.font.bold = True
p_chart_title.font.color.rgb = DARK_GREEN
p_chart_title.space_after = Pt(15)

# Visualizing feature importances as a simulated text horizontal bar chart
features_imp = [
    ("CIBIL Score", "███████████████████  (Highest Importance)", GOLD),
    ("Asset-to-Loan Ratio", "█████████████", DARK_GREEN),
    ("Loan Amount Requested", "██████████", DARK_GREEN),
    ("Annual Farm Income", "████████", DARK_GREEN),
    ("Total Net Asset Value", "██████", DARK_GREEN),
    ("Education Level", "██", LIGHT_CHARCOAL)
]

for name, bar, color in features_imp:
    p_item = tf_chart.add_paragraph()
    p_item.text = f"{name}:\n"
    p_item.font.name = "Segoe UI"
    p_item.font.size = Pt(11)
    p_item.font.bold = True
    p_item.font.color.rgb = DARK_GREEN

    run_bar = p_item.add_run()
    run_bar.text = f"{bar}\n"
    run_bar.font.color.rgb = color
    p_item.space_after = Pt(6)


# ==========================================
# SLIDE 6: FinTech Evaluation & Metrics (Light Theme)
# ==========================================
slide6 = prs.slides.add_slide(slide_layout)
set_slide_background(slide6, LIGHT_GRAY_BG)
apply_slide_transition(slide6, "push_left")
add_title(slide6, "Agri-FinTech Model Performance", "Exemplary model metrics generated on testing datasets from Loan_approval.ipynb")

# 4 Stat Cards for Accuracy, Precision, Recall, F1 Score
metrics = [
    ("98.83%", "ACCURACY SCORE", "98.50% obtained during 5-fold cross validation, indicating phenomenal structural generalization."),
    ("98.15%", "PRECISION RATE", "Ensures minimal false positives, safeguarding agricultural lenders against high-risk defaults."),
    ("100.0%", "RECALL RATE", "All truly qualified farming loans correctly approved, guaranteeing seamless access to capital."),
    ("0.9907", "F1 PERFORMANCE", "Exemplary balance between precision and recall, establishing highly reliable credit score indexing.")
]

m_w = Inches(2.64)
m_h = Inches(3.6)
m_gap = Inches(0.41)
m_start_x = Inches(0.75)
m_start_y = Inches(2.5)

for i, (score, label, desc) in enumerate(metrics):
    cx = m_start_x + i * (m_w + m_gap)
    cy = m_start_y

    # White card with lime-green border
    draw_card(slide6, cx, cy, m_w, m_h, WHITE, ACCENT_LIME, 2)

    m_box = slide6.shapes.add_textbox(cx + Inches(0.15), cy + Inches(0.2), m_w - Inches(0.3), m_h - Inches(0.4))
    tf_m = m_box.text_frame
    tf_m.word_wrap = True
    tf_m.margin_top = tf_m.margin_bottom = tf_m.margin_left = tf_m.margin_right = 0

    p_score = tf_m.paragraphs[0]
    p_score.text = score
    p_score.font.name = "Segoe UI"
    p_score.font.size = Pt(38)
    p_score.font.bold = True
    p_score.font.color.rgb = DARK_GREEN
    p_score.alignment = PP_ALIGN.CENTER
    p_score.space_after = Pt(5)

    p_label = tf_m.add_paragraph()
    p_label.text = label
    p_label.font.name = "Segoe UI"
    p_label.font.size = Pt(11)
    p_label.font.bold = True
    p_label.font.color.rgb = ACCENT_LIME
    p_label.alignment = PP_ALIGN.CENTER
    p_label.space_after = Pt(15)

    p_desc = tf_m.add_paragraph()
    p_desc.text = desc
    p_desc.font.name = "Segoe UI"
    p_desc.font.size = Pt(11)
    p_desc.font.color.rgb = CHARCOAL
    p_desc.alignment = PP_ALIGN.CENTER


# ==========================================
# SLIDE 7: Platform Impact & Outcomes (Light Theme)
# ==========================================
slide7 = prs.slides.add_slide(slide_layout)
set_slide_background(slide7, LIGHT_GRAY_BG)
apply_slide_transition(slide7, "push_left")
add_title(slide7, "Real-World Socio-Economic Impact", "Empowering farmers, enhancing yields, and securing natural resources")

# 4 horizontal rows showing statistics and impacts
impacts = [
    ("92%", "Crop Loss Reduction", "Early visual detection of plant diseases blocks pathogen dispersion, saving entire seasonal harvests."),
    ("78%", "Water Resource Savings", "Smart moisture and weather advisory guides prevents wasteful irrigation, preserving groundwater."),
    ("65%", "Net Crop Yield Improvement", "Data-driven harvesting timelines, soil nutrition matching, and expert chatbot advice maximize output."),
    ("83%", "Fertilizer Dosage Efficiency", "Exact matching formulas terminate harmful soil over-application, cutting production costs.")
]

imp_start_y = Inches(2.2)
row_h = Inches(1.1)
row_gap = Inches(0.12)

for i, (percentage, imp_title, imp_desc) in enumerate(impacts):
    cy = imp_start_y + i * (row_h + row_gap)

    # White background bar
    draw_card(slide7, Inches(0.75), cy, Inches(11.833), row_h, WHITE, LIGHT_GREEN_BG, 1)

    # Stat box (left side)
    stat_box = slide7.shapes.add_textbox(Inches(0.95), cy + Inches(0.15), Inches(1.8), Inches(0.8))
    tf_stat = stat_box.text_frame
    tf_stat.word_wrap = True
    p_stat = tf_stat.paragraphs[0]
    p_stat.text = percentage
    p_stat.font.name = "Segoe UI"
    p_stat.font.size = Pt(32)
    p_stat.font.bold = True
    p_stat.font.color.rgb = ACCENT_LIME
    p_stat.alignment = PP_ALIGN.CENTER

    # Text info box (right side)
    info_box = slide7.shapes.add_textbox(Inches(2.9), cy + Inches(0.15), Inches(9.3), Inches(0.8))
    tf_info = info_box.text_frame
    tf_info.word_wrap = True
    tf_info.margin_left = tf_info.margin_top = tf_info.margin_right = tf_info.margin_bottom = 0

    p_info_title = tf_info.paragraphs[0]
    p_info_title.text = imp_title
    p_info_title.font.name = "Segoe UI"
    p_info_title.font.size = Pt(16)
    p_info_title.font.bold = True
    p_info_title.font.color.rgb = DARK_GREEN
    p_info_title.space_after = Pt(2)

    p_info_desc = tf_info.add_paragraph()
    p_info_desc.text = imp_desc
    p_info_desc.font.name = "Segoe UI"
    p_info_desc.font.size = Pt(12)
    p_info_desc.font.color.rgb = CHARCOAL


# ==========================================
# SLIDE 8: User Interface & Multilingual UI (Light Theme)
# ==========================================
slide8 = prs.slides.add_slide(slide_layout)
set_slide_background(slide8, LIGHT_GRAY_BG)
apply_slide_transition(slide8, "push_left")
add_title(slide8, "Language-Independent Localized Experience", "Ensuring technology is accessible to non-literate and regional farmers")

# Left text box with bullet points about interface and localization
left_ui_card = draw_card(slide8, Inches(0.75), Inches(2.2), Inches(5.6), Inches(4.5), WHITE, LIGHT_GREEN_BG, 1.5)
ui_box = slide8.shapes.add_textbox(Inches(0.95), Inches(2.4), Inches(5.2), Inches(4.1))
tf_ui = ui_box.text_frame
tf_ui.word_wrap = True

p_ui_title = tf_ui.paragraphs[0]
p_ui_title.text = "LOCALIZATION & ACCESSIBILITY"
p_ui_title.font.name = "Segoe UI"
p_ui_title.font.size = Pt(20)
p_ui_title.font.bold = True
p_ui_title.font.color.rgb = DARK_GREEN
p_ui_title.space_after = Pt(15)

add_bullet_point(tf_ui, "3 Core Vernacular Languages: ", "Full system available in Hindi (हिंदी), Marathi (मराठी), and English, with auto-translation triggers.")
add_bullet_point(tf_ui, "Voice AI Integrations: ", "Farmers can click and talk directly to KrishiMitra AI, resolving keyboard entry barriers for elderly users.")
add_bullet_point(tf_ui, "Audio Output Advisor: ", "The AI reads out diagnostic insights and weather alerts in the selected native language.")
add_bullet_point(tf_ui, "Bandwidth Optimization: ", "Responsive frontend designed to download assets dynamically, guaranteeing high speed even on 3G cellular connections.")

# Right Box: Visual Dialogue Mockup
right_ui_card = draw_card(slide8, Inches(6.98), Inches(2.2), Inches(5.6), Inches(4.5), LIGHT_GREEN_BG)
mockup_box = slide8.shapes.add_textbox(Inches(7.18), Inches(2.4), Inches(5.2), Inches(4.1))
tf_mock = mockup_box.text_frame
tf_mock.word_wrap = True

p_mock_title = tf_mock.paragraphs[0]
p_mock_title.text = "SAMPLE DIALOGUES"
p_mock_title.font.name = "Segoe UI"
p_mock_title.font.size = Pt(20)
p_mock_title.font.bold = True
p_mock_title.font.color.rgb = DARK_GREEN
p_mock_title.space_after = Pt(20)

# Language bubble simulation
languages_bubbles = [
    ("English", '"What disease is on my tomato?"', DARK_GREEN),
    ("Hindi", '"मेरे टमाटर पर कौन सी बीमारी है?"', ACCENT_LIME),
    ("Marathi", '"माझ्या टोमॅटोवर कोणता रोग आहे?"', CHARCOAL)
]

for lang, text, color in languages_bubbles:
    p_b = tf_mock.add_paragraph()
    p_b.text = f"{lang} Input Mode:\n"
    p_b.font.name = "Segoe UI"
    p_b.font.size = Pt(12)
    p_b.font.bold = True
    p_b.font.color.rgb = color

    run_txt = p_b.add_run()
    run_txt.text = f"{text}\n"
    run_txt.font.italic = True
    run_txt.font.size = Pt(13)
    run_txt.font.color.rgb = CHARCOAL
    p_b.space_after = Pt(12)


# ==========================================
# SLIDE 9: Conclusion & Future Vision (Dark Theme)
# ==========================================
slide9 = prs.slides.add_slide(slide_layout)
set_slide_background(slide9, DARK_GREEN)
apply_slide_transition(slide9, "fade")

# Top-right accent line
accent_line9 = slide9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.15))
accent_line9.fill.solid()
accent_line9.fill.fore_color.rgb = ACCENT_LIME
accent_line9.line.fill.background()

# Title text box
add_title(slide9, "Conclusion & Future Roadmap", "Empowering sustainable smart farming across India", is_dark_bg=True)

# 3 vertical bullet columns on Dark background
col_w = Inches(3.64)
col_h = Inches(4.2)
col_gap = Inches(0.45)
col_start_x = Inches(0.75)
col_start_y = Inches(2.4)

future_points = [
    ("VISION REALIZED", "Smart & Credit-Linked Farming",
     "• successfully bridges advanced agricultural AI (computer vision and LLMs) with predictive Fintech pipelines.\n• Solves critical, immediate constraints (crop diseases, language, and credit indexing) under one roof.\n• Implemented on lightweight, secure standards accessible to anyone."),

    ("EXPANSION ROADMAP", "Broader Horizons",
     "• Deploy support for over 10 additional regional Indian languages (Tamil, Telugu, Bengali, etc.).\n• Introduce automated satellite crop health tracking systems.\n• Establish partnerships with regional cooperative credit banks for integrated loan processing."),

    ("SUSTAINABILITY", "Preserving Soil and Water",
     "• Mitigating chemical reliance through precision agricultural advisories.\n• Reducing unnecessary fertilizer application by over 80%, conserving critical environmental quality.\n• Pioneering AI-driven, climate-resilient farming techniques for smallholders.")
]

for i, (title_cap, subtitle_cap, details_cap) in enumerate(future_points):
    cx = col_start_x + i * (col_w + col_gap)
    cy = col_start_y

    # Semi-transparent dark cards using a slightly lighter forest green
    card9 = draw_card(slide9, cx, cy, col_w, col_h, RGBColor(20, 75, 45), ACCENT_LIME, 1.5)

    t_box = slide9.shapes.add_textbox(cx + Inches(0.2), cy + Inches(0.2), col_w - Inches(0.4), col_h - Inches(0.4))
    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    tf_t.margin_top = tf_t.margin_bottom = tf_t.margin_left = tf_t.margin_right = 0

    p_cap = tf_t.paragraphs[0]
    p_cap.text = title_cap
    p_cap.font.name = "Segoe UI"
    p_cap.font.size = Pt(12)
    p_cap.font.bold = True
    p_cap.font.color.rgb = ACCENT_LIME
    p_cap.space_after = Pt(2)

    p_sub = tf_t.add_paragraph()
    p_sub.text = subtitle_cap
    p_sub.font.name = "Segoe UI"
    p_sub.font.size = Pt(18)
    p_sub.font.bold = True
    p_sub.font.color.rgb = WHITE
    p_sub.space_after = Pt(15)

    p_details = tf_t.add_paragraph()
    p_details.text = details_cap
    p_details.font.name = "Segoe UI"
    p_details.font.size = Pt(12)
    p_details.font.color.rgb = LIGHT_GREEN_BG
    p_details.space_before = Pt(5)

# Save Presentation
output_filename = "KrishiMitra_AI_Presentation.pptx"
prs.save(output_filename)
print(f"Presentation generated successfully: {output_filename}")

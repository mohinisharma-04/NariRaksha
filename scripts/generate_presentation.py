from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE = Path(__file__).resolve().parent.parent
REPORTS = BASE / "reports"
OUTPUT = REPORTS / "NariRaksha_Final_Presentation.pptx"
REPORTS.mkdir(exist_ok=True)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

BG = RGBColor(16, 24, 40)
PANEL = RGBColor(30, 41, 59)
WHITE = RGBColor(245, 247, 250)
MUTED = RGBColor(190, 200, 215)
ACCENT = RGBColor(65, 170, 190)
GREEN = RGBColor(70, 180, 135)


def add_background(slide):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0,
        prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = BG
    shape.line.fill.background()
    slide.shapes._spTree.remove(shape._element)
    slide.shapes._spTree.insert(2, shape._element)


def add_text(slide, text, x, y, w, h, size=20,
             color=WHITE, bold=False, align=None):
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.04)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    p = tf.paragraphs[0]
    p.text = text
    p.font.name = "Aptos"
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color

    if align is not None:
        p.alignment = align

    return box


def add_header(slide, title, number):
    add_text(
        slide, title, 0.65, 0.35, 12, 0.65,
        28, WHITE, True
    )

    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0.7), Inches(1.13),
        Inches(1.4), Inches(0.045)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT
    line.line.fill.background()

    add_text(
        slide, f"NARIRAKSHA  |  {number:02d}",
        9.7, 7.05, 3, 0.2, 9, MUTED
    )


def new_slide(title, number):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_header(slide, title, number)
    return slide


def add_bullets(slide, items, x=0.9, y=1.55,
                w=11.5, h=4.9, size=21):
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.12)
    tf.margin_top = Inches(0.08)

    for index, item in enumerate(items):
        p = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        p.text = "•  " + item
        p.font.name = "Aptos"
        p.font.size = Pt(size)
        p.font.color.rgb = WHITE
        p.space_after = Pt(16)


def add_card(slide, title, body, x, y, w, h):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = PANEL
    shape.line.color.rgb = ACCENT

    add_text(
        slide, title, x + 0.15, y + 0.12,
        w - 0.3, 0.5, 19, ACCENT, True
    )

    add_text(
        slide, body, x + 0.15, y + 0.7,
        w - 0.3, h - 0.8, 15, WHITE
    )


# 1. Title
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide)

add_text(
    slide, "NariRaksha",
    1, 1.45, 11.3, 1.0,
    42, WHITE, True, PP_ALIGN.CENTER
)

add_text(
    slide,
    "A Hybrid Machine Learning and Rule-Based Framework\n"
    "for Online Women Safety Incident Detection and Correlation",
    1.2, 2.55, 10.9, 1.1, 22, MUTED,
    False, PP_ALIGN.CENTER
)

add_text(
    slide, "ACADEMIC RESEARCH & SOFTWARE PROTOTYPE",
    2, 4.05, 9.3, 0.45, 15, MUTED,
    True, PP_ALIGN.CENTER
)

add_text(
    slide,
    "Mohini Sharma  |  Arshil Noor  |  Javed Wasim\n"
    "Mangalayatan University, Aligarh",
    1.5, 5.1, 10.3, 0.8, 17, WHITE,
    False, PP_ALIGN.CENTER
)


# 2. Introduction
slide = new_slide("Introduction", 2)

add_bullets(slide, [
    "Online communication creates challenges involving harassment, threats and privacy violations.",
    "Individual message analysis may not reveal relationships across multiple incidents.",
    "NariRaksha explores hybrid text detection and graph-based incident correlation.",
    "The project is an academic research prototype."
])


# 3. Problem Statement
slide = new_slide("Problem Statement", 3)

add_bullets(slide, [
    "Keyword-only systems may miss variations in language and indirect expressions.",
    "Machine learning predictions can also produce false positives and false negatives.",
    "Separate incident records may hide repeated entities and connections.",
    "A unified interface is needed to explore detection and incident relationships."
])


# 4. Objectives
slide = new_slide("Project Objectives", 4)

add_bullets(slide, [
    "Build a hybrid ML and rule-based detection framework.",
    "Support seven message classification categories.",
    "Assign experimental risk levels.",
    "Correlate incidents and identify repeated entities.",
    "Visualize relationships using NetworkX.",
    "Provide dashboard analytics and downloadable reports."
])


# 5. Proposed System
slide = new_slide("Proposed System", 5)

add_card(
    slide, "Text Analysis",
    "Analyze submitted text using machine learning and rule-based patterns.",
    0.8, 1.7, 3.8, 1.7
)

add_card(
    slide, "Incident Correlation",
    "Identify relationships and repeated entities across incident records.",
    4.8, 1.7, 3.8, 1.7
)

add_card(
    slide, "Risk Graph",
    "Represent connected incidents and entities using NetworkX.",
    8.8, 1.7, 3.7, 1.7
)

add_card(
    slide, "Dashboard & Reports",
    "Display results and support JSON, CSV and PDF exports.",
    2.8, 4.1, 3.8, 1.7
)

add_card(
    slide, "Evaluation",
    "Explore classification performance through experimental metrics.",
    6.8, 4.1, 3.8, 1.7
)


# 6. Technology Stack
slide = new_slide("Technology Stack", 6)

add_bullets(slide, [
    "Frontend: HTML, CSS, JavaScript and SVG",
    "Backend: Python, FastAPI and Uvicorn",
    "Machine Learning: Scikit-learn, TF-IDF and Logistic Regression",
    "Graph Processing: NetworkX",
    "Data Processing: Pandas",
    "PDF Generation: ReportLab",
    "Testing: Pytest | Deployment: Render | Version Control: GitHub"
], size=19)


# 7. Detection Architecture
slide = new_slide("Hybrid Detection Methodology", 7)

add_card(
    slide, "Input",
    "User submits a text message for analysis.",
    0.8, 2.0, 2.7, 1.7
)

add_card(
    slide, "ML Engine",
    "TF-IDF features and Logistic Regression classification.",
    3.8, 2.0, 2.7, 1.7
)

add_card(
    slide, "Rule Fallback",
    "Predefined patterns are checked when ML returns no category.",
    6.8, 2.0, 2.7, 1.7
)

add_card(
    slide, "Output",
    "Selected categories and experimental risk level.",
    9.8, 2.0, 2.7, 1.7
)

add_text(
    slide,
    "ML-first decision logic  |  Multi-label classification  |  Experimental scoring",
    1.0, 4.6, 11.3, 0.6, 17, ACCENT, True,
    PP_ALIGN.CENTER
)


# 8. Categories
slide = new_slide("Supported Detection Categories", 8)

add_bullets(slide, [
    "Threat",
    "Harassment",
    "Blackmail",
    "Stalking",
    "Impersonation",
    "Privacy Violation",
    "Normal"
], size=21)


# 9. Incident Correlation
slide = new_slide("Incident Correlation & Risk Graph", 9)

add_bullets(slide, [
    "Incident records are processed by the backend.",
    "Repeated entities are identified across records.",
    "NetworkX represents relationships as graph nodes and edges.",
    "Graph information is made available to the dashboard.",
    "Graph connections represent recorded relationships, not proof of wrongdoing."
])


# 10. Fixed Test Dataset Evaluation
slide = new_slide("Fixed Test Dataset Evaluation", 10)

add_card(
    slide, "Accuracy", "74.00%",
    0.7, 1.7, 2.8, 1.8
)

add_card(
    slide, "Precision", "82.35%",
    3.7, 1.7, 2.8, 1.8
)

add_card(
    slide, "Recall", "84.00%",
    6.7, 1.7, 2.8, 1.8
)

add_card(
    slide, "F1 Score", "83.17%",
    9.7, 1.7, 2.8, 1.8
)

add_text(
    slide,
    "Evaluation Dataset: 50 manually prepared fixed test samples",
    1.0, 4.1, 11.3, 0.5, 17, WHITE,
    False, PP_ALIGN.CENTER
)

add_text(
    slide,
    "Training samples: 182 | Categories: 7",
    1.0, 4.8, 11.3, 0.4, 15, MUTED,
    False, PP_ALIGN.CENTER
)

add_text(
    slide,
    "Experimental classifier evaluation on a small manually prepared dataset. "
    "Threat detection recall requires further improvement. "
    "Results do not establish real-world detection reliability.",
    1.0, 5.5, 11.3, 0.9, 13, MUTED,
    False, PP_ALIGN.CENTER
)


# 11. Evaluation Graphs
slide = new_slide("Evaluation Visualizations", 11)

graph1 = REPORTS / "detection_performance.png"
graph2 = REPORTS / "category_wise_recall.png"

if graph1.exists():
    slide.shapes.add_picture(
        str(graph1), Inches(0.7), Inches(1.5),
        width=Inches(5.9), height=Inches(4.6)
    )
else:
    add_text(
        slide, "Detection graph not found.",
        1, 2, 5, 1, 18, MUTED
    )

if graph2.exists():
    slide.shapes.add_picture(
        str(graph2), Inches(6.8), Inches(1.5),
        width=Inches(5.8), height=Inches(4.6)
    )
else:
    add_text(
        slide, "Category graph not found.",
        7, 2, 5, 1, 18, MUTED
    )


# 12. API and Reports
slide = new_slide("Backend APIs & Reporting", 12)

add_bullets(slide, [
    "Message analysis: /analyze",
    "Evaluation: /model/evaluation",
    "Incident management: /incidents",
    "Correlation: /incidents/correlate",
    "Repeated entities: /incidents/repeated-entities",
    "Graph and dashboard: /graph and /dashboard/summary",
    "Exports: JSON, CSV and PDF"
], size=18)


# 13. Testing and Deployment
slide = new_slide("Testing & Deployment", 13)

add_bullets(slide, [
    "7 automated backend tests passed during documented development.",
    "Four additional local API scenarios were checked.",
    "Three live API scenarios were checked successfully.",
    "Backend deployed on Render.",
    "Live application: nariraksha.onrender.com",
    "API documentation: nariraksha.onrender.com/docs"
], size=19)


# 14. Limitations and Future Scope
slide = new_slide("Limitations & Future Scope", 14)

add_card(
    slide, "Current Limitations",
    "Limited datasets; exploratory evaluation; possible false positives "
    "and false negatives; uncalibrated model scores.",
    0.9, 1.8, 5.5, 3.5
)

add_card(
    slide, "Future Scope",
    "Independent validation; larger multilingual datasets; improved "
    "context understanding; stronger privacy and security testing.",
    6.9, 1.8, 5.5, 3.5
)


# 15. Conclusion
slide = new_slide("Conclusion", 15)

add_text(
    slide,
    "NariRaksha demonstrates a modular research prototype combining "
    "machine learning, rule-based detection, incident correlation "
    "and graph visualization.",
    1.0, 1.7, 11.3, 1.5, 24, WHITE,
    False, PP_ALIGN.CENTER
)

add_text(
    slide,
    "The exploratory results support further investigation. "
    "Independent evaluation and extensive safety testing are required "
    "before any real-world deployment.",
    1.0, 3.6, 11.3, 1.2, 19, MUTED,
    False, PP_ALIGN.CENTER
)

add_text(
    slide, "Thank You",
    2.0, 5.4, 9.3, 0.7, 30, ACCENT,
    True, PP_ALIGN.CENTER
)


# Save presentation
prs.save(OUTPUT)

print("Presentation generated successfully:")
print(OUTPUT)
print("Total slides:", len(prs.slides))
#!/usr/bin/env python3
"""
IAAC MaCAD Portfolio PDF — Sean Skelton
"THE ILLUSION GAP"

Generates a 20-page A4 portrait portfolio PDF using ReportLab.
Fully rerunnable. All image slots are placeholders with teal borders.

Output: portfolio.pdf (same directory as this script)

Author: Sean Skelton | SMS Architecture | Cape St Francis, South Africa
        SACAP ST 1897 | smsarchitecture@tiscali.co.za
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Flowable
)
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ---------------------------------------------------------------------------
# COLOURS
# ---------------------------------------------------------------------------
CHARCOAL = HexColor("#1E1C19")
ACCENT_TEAL = HexColor("#2EC4B6")
ACCENT_CORAL = HexColor("#E84855")
ACCENT_GOLD = HexColor("#C4A46B")
MID_GRAY = HexColor("#6a6560")
LIGHT_BG = HexColor("#F5F4F2")
WHITE = white

# ---------------------------------------------------------------------------
# PAGE DIMENSIONS
# ---------------------------------------------------------------------------
PAGE_W, PAGE_H = A4  # 210 x 297 mm
MARGIN_LEFT = 20 * mm
MARGIN_RIGHT = 20 * mm
MARGIN_TOP = 20 * mm
MARGIN_BOTTOM = 20 * mm
CONTENT_W = PAGE_W - MARGIN_LEFT - MARGIN_RIGHT

# ---------------------------------------------------------------------------
# FONT REGISTRATION
# ---------------------------------------------------------------------------
# ReportLab ships with Helvetica built-in. Century Gothic is a Windows font;
# we fall back to Helvetica for body if it is not available on the system.

HEADING_FONT = "Helvetica"
HEADING_FONT_BOLD = "Helvetica-Bold"
BODY_FONT = "Helvetica"  # Century Gothic fallback
BODY_FONT_BOLD = "Helvetica-Bold"

# Try to register Century Gothic if available
_century_paths = [
    "/usr/share/fonts/truetype/century-gothic/CenturyGothic.ttf",
    "/System/Library/Fonts/Supplemental/Century Gothic.ttf",
    "C:\\Windows\\Fonts\\GOTHIC.TTF",
]
for _p in _century_paths:
    if os.path.exists(_p):
        try:
            pdfmetrics.registerFont(TTFont("CenturyGothic", _p))
            BODY_FONT = "CenturyGothic"
            break
        except Exception:
            pass


# ---------------------------------------------------------------------------
# STYLES
# ---------------------------------------------------------------------------
def _style(name, **kw):
    defaults = dict(
        fontName=BODY_FONT,
        fontSize=10,
        leading=14,
        textColor=CHARCOAL,
        alignment=TA_LEFT,
    )
    defaults.update(kw)
    return ParagraphStyle(name, **defaults)


S_COVER_TITLE = _style(
    "CoverTitle",
    fontName=HEADING_FONT_BOLD,
    fontSize=42,
    leading=48,
    textColor=WHITE,
    alignment=TA_LEFT,
)
S_COVER_SUBTITLE = _style(
    "CoverSubtitle",
    fontName=BODY_FONT,
    fontSize=13,
    leading=18,
    textColor=ACCENT_TEAL,
    alignment=TA_LEFT,
)
S_COVER_DETAIL = _style(
    "CoverDetail",
    fontName=BODY_FONT,
    fontSize=10,
    leading=14,
    textColor=HexColor("#CCCCCC"),
    alignment=TA_LEFT,
)
S_SECTION_HEADER = _style(
    "SectionHeader",
    fontName=HEADING_FONT_BOLD,
    fontSize=24,
    leading=30,
    textColor=CHARCOAL,
    spaceBefore=0,
    spaceAfter=6 * mm,
)
S_SUBSECTION = _style(
    "Subsection",
    fontName=HEADING_FONT_BOLD,
    fontSize=14,
    leading=18,
    textColor=ACCENT_TEAL,
    spaceBefore=4 * mm,
    spaceAfter=2 * mm,
)
S_BODY = _style(
    "Body",
    fontName=BODY_FONT,
    fontSize=10,
    leading=15,
    alignment=TA_JUSTIFY,
    spaceAfter=3 * mm,
)
S_BODY_SMALL = _style(
    "BodySmall",
    fontName=BODY_FONT,
    fontSize=8.5,
    leading=12,
    alignment=TA_JUSTIFY,
    spaceAfter=2 * mm,
)
S_CAPTION = _style(
    "Caption",
    fontName=BODY_FONT,
    fontSize=8,
    leading=11,
    textColor=MID_GRAY,
    alignment=TA_CENTER,
    spaceBefore=2 * mm,
    spaceAfter=4 * mm,
)
S_CALLOUT = _style(
    "Callout",
    fontName=HEADING_FONT_BOLD,
    fontSize=10,
    leading=14,
    textColor=ACCENT_CORAL,
    alignment=TA_LEFT,
    spaceBefore=4 * mm,
    spaceAfter=4 * mm,
    leftIndent=8 * mm,
    borderColor=ACCENT_CORAL,
    borderWidth=0,
    borderPadding=0,
)
S_LABEL = _style(
    "Label",
    fontName=HEADING_FONT_BOLD,
    fontSize=9,
    leading=12,
    textColor=ACCENT_TEAL,
    alignment=TA_CENTER,
)
S_PAGE_NUM = _style(
    "PageNum",
    fontName=BODY_FONT,
    fontSize=7,
    leading=9,
    textColor=MID_GRAY,
    alignment=TA_RIGHT,
)
S_PROJECT_TITLE = _style(
    "ProjectTitle",
    fontName=HEADING_FONT_BOLD,
    fontSize=22,
    leading=26,
    textColor=CHARCOAL,
    spaceAfter=2 * mm,
)
S_PROJECT_META = _style(
    "ProjectMeta",
    fontName=BODY_FONT,
    fontSize=9,
    leading=13,
    textColor=MID_GRAY,
    spaceAfter=4 * mm,
)
S_SKILL_TAG = _style(
    "SkillTag",
    fontName=HEADING_FONT_BOLD,
    fontSize=8,
    leading=11,
    textColor=WHITE,
    alignment=TA_CENTER,
)
S_PHASE_TITLE = _style(
    "PhaseTitle",
    fontName=HEADING_FONT_BOLD,
    fontSize=13,
    leading=17,
    textColor=ACCENT_TEAL,
    spaceBefore=4 * mm,
    spaceAfter=2 * mm,
)


# ---------------------------------------------------------------------------
# CUSTOM FLOWABLES
# ---------------------------------------------------------------------------
class ImagePlaceholder(Flowable):
    """A placeholder box with teal border, caption, and filename hint."""

    def __init__(self, width, height, caption="", filename="", bg=LIGHT_BG):
        super().__init__()
        self.width = width
        self.height = height
        self.caption = caption
        self.filename = filename
        self.bg = bg

    def draw(self):
        c = self.canv
        # Background fill
        c.setFillColor(self.bg)
        c.setStrokeColor(ACCENT_TEAL)
        c.setLineWidth(1.5)
        c.roundRect(0, 0, self.width, self.height, 3 * mm, fill=1, stroke=1)

        # Filename hint
        if self.filename:
            c.setFont(HEADING_FONT_BOLD, 9)
            c.setFillColor(ACCENT_TEAL)
            c.drawCentredString(
                self.width / 2, self.height / 2 + 6,
                f"[ Place image at: {self.filename} ]"
            )

        # Caption inside
        if self.caption:
            c.setFont(BODY_FONT, 8)
            c.setFillColor(MID_GRAY)
            c.drawCentredString(
                self.width / 2, self.height / 2 - 10,
                self.caption
            )


class HorizontalRule(Flowable):
    """A thin horizontal line."""

    def __init__(self, width, color=ACCENT_TEAL, thickness=0.5):
        super().__init__()
        self.width = width
        self.color = color
        self.thickness = thickness
        self.height = 2 * mm

    def draw(self):
        self.canv.setStrokeColor(self.color)
        self.canv.setLineWidth(self.thickness)
        self.canv.line(0, 1 * mm, self.width, 1 * mm)


class CalloutBox(Flowable):
    """A callout box with a left accent bar."""

    def __init__(self, text, width, accent=ACCENT_CORAL, bg=LIGHT_BG):
        super().__init__()
        self.text = text
        self.box_width = width
        self.accent = accent
        self.bg = bg
        self._para = Paragraph(text, _style(
            "CalloutInner",
            fontName=HEADING_FONT_BOLD,
            fontSize=9.5,
            leading=14,
            textColor=CHARCOAL,
            alignment=TA_LEFT,
        ))
        pw, self.height = self._para.wrap(width - 14 * mm, 500)
        self.height += 8 * mm

    def draw(self):
        c = self.canv
        c.setFillColor(self.bg)
        c.roundRect(0, 0, self.box_width, self.height, 2 * mm, fill=1, stroke=0)
        c.setFillColor(self.accent)
        c.roundRect(0, 0, 3 * mm, self.height, 1.5 * mm, fill=1, stroke=0)
        self._para.drawOn(c, 8 * mm, 4 * mm)


class DiagramBox(Flowable):
    """Draws the Illusion Gap conceptual diagram."""

    def __init__(self, width, height):
        super().__init__()
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        box_w = 55 * mm
        box_h = 50 * mm
        gap_w = 30 * mm
        total = box_w * 2 + gap_w
        x_start = (self.width - total) / 2
        y_center = self.height / 2

        # Left box — AI IMAGE GENERATION
        lx = x_start
        ly = y_center - box_h / 2
        c.setFillColor(HexColor("#2A2826"))
        c.setStrokeColor(ACCENT_CORAL)
        c.setLineWidth(1.5)
        c.roundRect(lx, ly, box_w, box_h, 3 * mm, fill=1, stroke=1)
        c.setFillColor(WHITE)
        c.setFont(HEADING_FONT_BOLD, 9)
        c.drawCentredString(lx + box_w / 2, ly + box_h - 14, "AI IMAGE")
        c.drawCentredString(lx + box_w / 2, ly + box_h - 25, "GENERATION")
        c.setFont(BODY_FONT, 7.5)
        c.setFillColor(ACCENT_CORAL)
        c.drawCentredString(lx + box_w / 2, ly + box_h - 40, "Fast. Beautiful. Hollow.")

        # Annotation lines — left box
        annotations_left = [
            "No structural logic",
            "No material properties",
        ]
        c.setFont(BODY_FONT, 6.5)
        c.setFillColor(MID_GRAY)
        for i, ann in enumerate(annotations_left):
            c.drawCentredString(lx + box_w / 2, ly + 14 - i * 9, ann)

        # Gap
        gx = lx + box_w
        c.setStrokeColor(ACCENT_TEAL)
        c.setLineWidth(1)
        c.setDash(3, 3)
        arrow_y = y_center
        c.line(gx + 4, arrow_y, gx + gap_w - 4, arrow_y)
        # Arrowhead
        c.setDash()
        c.setFillColor(ACCENT_TEAL)
        c.line(gx + gap_w - 4, arrow_y, gx + gap_w - 10, arrow_y + 3)
        c.line(gx + gap_w - 4, arrow_y, gx + gap_w - 10, arrow_y - 3)
        # Gap label
        c.setFont(HEADING_FONT_BOLD, 7)
        c.setFillColor(ACCENT_GOLD)
        c.drawCentredString(gx + gap_w / 2, arrow_y + 12, "THE MISSING")
        c.drawCentredString(gx + gap_w / 2, arrow_y + 4, "LAYER")

        # Right box — CONSTRUCTABLE BUILDING
        rx = gx + gap_w
        c.setFillColor(HexColor("#2A2826"))
        c.setStrokeColor(ACCENT_TEAL)
        c.setLineWidth(1.5)
        c.roundRect(rx, ly, box_w, box_h, 3 * mm, fill=1, stroke=1)
        c.setFillColor(WHITE)
        c.setFont(HEADING_FONT_BOLD, 9)
        c.drawCentredString(rx + box_w / 2, ly + box_h - 14, "CONSTRUCTABLE")
        c.drawCentredString(rx + box_w / 2, ly + box_h - 25, "BUILDING")
        c.setFont(BODY_FONT, 7.5)
        c.setFillColor(ACCENT_TEAL)
        c.drawCentredString(rx + box_w / 2, ly + box_h - 40, "Slow. Intelligent. Real.")

        # Annotation lines — right box
        annotations_right = [
            "No regulatory compliance",
            "No cost intelligence",
        ]
        c.setFont(BODY_FONT, 6.5)
        c.setFillColor(MID_GRAY)
        for i, ann in enumerate(annotations_right):
            c.drawCentredString(rx + box_w / 2, ly + 14 - i * 9, ann)


class PipelineDiagram(Flowable):
    """Draws the Crest Pipeline architecture diagram styled as an
    architectural section drawing."""

    def __init__(self, width, height):
        super().__init__()
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        stages = [
            ("REVIT", "737\nElements", ACCENT_CORAL),
            ("SPECKLE", "4,300+\nObjects", ACCENT_GOLD),
            ("NEO4J", "746 Nodes\n1,264 Rels", ACCENT_TEAL),
            ("AI / LLM", "Natural\nLanguage", ACCENT_CORAL),
            ("DECISIONS", "Actionable\nIntelligence", ACCENT_GOLD),
        ]
        n = len(stages)
        box_w = 28 * mm
        box_h = 32 * mm
        spacing = (self.width - n * box_w) / (n + 1)
        y_base = (self.height - box_h) / 2

        for i, (label, data, color) in enumerate(stages):
            x = spacing + i * (box_w + spacing)
            y = y_base

            # Box
            c.setFillColor(CHARCOAL)
            c.setStrokeColor(color)
            c.setLineWidth(1.5)
            c.roundRect(x, y, box_w, box_h, 2 * mm, fill=1, stroke=1)

            # Label
            c.setFont(HEADING_FONT_BOLD, 8)
            c.setFillColor(color)
            c.drawCentredString(x + box_w / 2, y + box_h - 11, label)

            # Data
            c.setFont(BODY_FONT, 6.5)
            c.setFillColor(WHITE)
            lines = data.split("\n")
            for j, line in enumerate(lines):
                c.drawCentredString(
                    x + box_w / 2,
                    y + box_h - 22 - j * 8,
                    line
                )

            # Arrow to next
            if i < n - 1:
                ax1 = x + box_w + 2
                ax2 = x + box_w + spacing - 2
                ay = y + box_h / 2
                c.setStrokeColor(MID_GRAY)
                c.setLineWidth(0.8)
                c.setDash(2, 2)
                c.line(ax1, ay, ax2, ay)
                c.setDash()
                c.line(ax2, ay, ax2 - 4, ay + 2.5)
                c.line(ax2, ay, ax2 - 4, ay - 2.5)

        # Section-drawing baseline
        c.setStrokeColor(CHARCOAL)
        c.setLineWidth(0.3)
        c.line(0, y_base - 6, self.width, y_base - 6)
        c.setFont(BODY_FONT, 5.5)
        c.setFillColor(MID_GRAY)
        c.drawString(2, y_base - 12, "CREST HOUSE — DATA PIPELINE ARCHITECTURE (SECTION)")


# ---------------------------------------------------------------------------
# PAGE BACKGROUND & FOOTER
# ---------------------------------------------------------------------------
class _PageTemplate:
    """Draws background and page numbers on every page."""

    def __init__(self):
        self.page_count = 0

    def on_page(self, canvas_obj, doc):
        self.page_count += 1
        page_num = self.page_count
        canvas_obj.saveState()

        if page_num == 1:
            # Cover page — dark background
            canvas_obj.setFillColor(CHARCOAL)
            canvas_obj.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
        else:
            # White background
            canvas_obj.setFillColor(WHITE)
            canvas_obj.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

            # Footer line
            canvas_obj.setStrokeColor(ACCENT_TEAL)
            canvas_obj.setLineWidth(0.4)
            canvas_obj.line(
                MARGIN_LEFT, MARGIN_BOTTOM - 6 * mm,
                PAGE_W - MARGIN_RIGHT, MARGIN_BOTTOM - 6 * mm
            )

            # Page number
            canvas_obj.setFont(BODY_FONT, 7)
            canvas_obj.setFillColor(MID_GRAY)
            canvas_obj.drawRightString(
                PAGE_W - MARGIN_RIGHT,
                MARGIN_BOTTOM - 10 * mm,
                f"{page_num}"
            )

            # Footer left — name
            canvas_obj.setFont(BODY_FONT, 6)
            canvas_obj.setFillColor(MID_GRAY)
            canvas_obj.drawString(
                MARGIN_LEFT,
                MARGIN_BOTTOM - 10 * mm,
                "Sean Skelton  |  SMS Architecture  |  THE ILLUSION GAP"
            )

        canvas_obj.restoreState()


# ---------------------------------------------------------------------------
# DOCUMENT ASSEMBLY
# ---------------------------------------------------------------------------
def build_portfolio():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, "portfolio.pdf")

    tmpl = _PageTemplate()

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=MARGIN_LEFT,
        rightMargin=MARGIN_RIGHT,
        topMargin=MARGIN_TOP,
        bottomMargin=MARGIN_BOTTOM,
        title="THE ILLUSION GAP — Portfolio",
        author="Sean Skelton",
        subject="IAAC MaCAD Application Portfolio",
    )

    story = []

    # ===================================================================
    # PAGE 1 — COVER
    # ===================================================================
    story.append(Spacer(1, 30 * mm))

    # Placeholder for split image (full-bleed effect within margins)
    story.append(ImagePlaceholder(
        CONTENT_W, 90 * mm,
        caption="Left: AI render  |  Right: Neo4j knowledge graph",
        filename="cover_split.png",
        bg=HexColor("#2A2826"),
    ))

    story.append(Spacer(1, 15 * mm))

    story.append(Paragraph("THE ILLUSION GAP", S_COVER_TITLE))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "A Portfolio of Architectural Practice<br/>and Computational Research.",
        S_COVER_SUBTITLE
    ))
    story.append(Spacer(1, 12 * mm))

    cover_details = [
        "Sean Skelton",
        "SACAP ST 1897",
        "SMS Architecture",
        "Cape St Francis, South Africa",
    ]
    for d in cover_details:
        story.append(Paragraph(d, S_COVER_DETAIL))
        story.append(Spacer(1, 1 * mm))

    story.append(PageBreak())

    # ===================================================================
    # PAGE 2 — THESIS STATEMENT
    # ===================================================================
    story.append(Paragraph("THE ILLUSION GAP", S_SECTION_HEADER))
    story.append(HorizontalRule(CONTENT_W))
    story.append(Spacer(1, 4 * mm))

    thesis_text = (
        "Generative AI has made architectural imagery effortless. In seconds, tools like "
        "Midjourney and DALL·E produce photorealistic renders of buildings that will never exist — "
        "and cannot exist. They have no structural logic, no material specifications, no regulatory "
        "compliance, and no cost intelligence. They are beautiful illusions."
        "<br/><br/>"
        "Between the image and the building lies a gap — the Illusion Gap — where constructability, "
        "coordination, and cost converge. This is where architecture actually happens. And this is "
        "the layer that AI has not yet learned to see."
        "<br/><br/>"
        "Knowledge graphs are the missing infrastructure. By encoding BIM data as a graph — nodes "
        "for elements, edges for relationships — we create a queryable, intelligent twin that AI can "
        "reason over. Not to generate images, but to generate understanding."
        "<br/><br/>"
        "This portfolio documents the trajectory: 25 years building real buildings in South Africa, "
        "the discovery that coordination failures are information failures, the construction of a "
        "working knowledge-graph pipeline, and the research agenda that follows."
    )
    story.append(Paragraph(thesis_text, S_BODY))

    story.append(PageBreak())

    # ===================================================================
    # PAGE 3 — CONCEPTUAL DIAGRAM
    # ===================================================================
    story.append(Paragraph("THE GAP", S_SECTION_HEADER))
    story.append(Spacer(1, 6 * mm))

    story.append(DiagramBox(CONTENT_W, 70 * mm))
    story.append(Spacer(1, 8 * mm))

    story.append(Paragraph(
        "<i>The AI image is fast, beautiful, and hollow. The constructable building is slow, "
        "intelligent, and real. Between them lies the missing layer — the knowledge graph that "
        "encodes what AI cannot see: structure, material, regulation, cost.</i>",
        _style("DiagramCaption", fontName=BODY_FONT, fontSize=9, leading=13,
               textColor=MID_GRAY, alignment=TA_CENTER, spaceAfter=6 * mm)
    ))

    # Annotations list
    annotations = [
        "No structural logic",
        "No material properties",
        "No regulatory compliance",
        "No cost intelligence",
    ]
    ann_text = "&nbsp;&nbsp;·&nbsp;&nbsp;".join(
        [f'<font color="#{ACCENT_CORAL.hexval()[2:]}">{a}</font>' for a in annotations]
    )
    story.append(Paragraph(ann_text, _style(
        "AnnLine", fontName=BODY_FONT, fontSize=8, leading=12,
        textColor=ACCENT_CORAL, alignment=TA_CENTER, spaceAfter=4 * mm
    )))

    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(
        "The knowledge graph is the bridge. It transforms geometric data into queryable "
        "intelligence — connecting elements to materials, costs, and compliance in a single, "
        "traversable structure.",
        S_BODY
    ))

    story.append(PageBreak())

    # ===================================================================
    # PAGE 4 — CREST PIPELINE: Architecture Diagram
    # ===================================================================
    story.append(Paragraph("THE CREST PIPELINE", S_SECTION_HEADER))
    story.append(Paragraph("Pipeline Architecture", S_SUBSECTION))
    story.append(Spacer(1, 2 * mm))

    story.append(PipelineDiagram(CONTENT_W, 55 * mm))
    story.append(Spacer(1, 6 * mm))

    story.append(Paragraph(
        "The Crest House project served as the proof of concept for a complete data pipeline: "
        "from BIM authoring in Revit, through Speckle's interoperability layer, into a Neo4j "
        "knowledge graph, and finally to a natural-language query interface powered by Claude.",
        S_BODY
    ))
    story.append(Spacer(1, 3 * mm))

    pipeline_data = [
        ["STAGE", "TOOL", "DATA VOLUME"],
        ["BIM Authoring", "Autodesk Revit", "737 Elements"],
        ["Interoperability", "Speckle", "4,300+ Objects"],
        ["Knowledge Graph", "Neo4j", "746 Nodes / 1,264 Relationships"],
        ["Query Interface", "Flask + Claude API", "Natural Language Queries"],
        ["Output", "Actionable Intelligence", "Cost, Compliance, Coordination"],
    ]
    t = Table(pipeline_data, colWidths=[40 * mm, 45 * mm, 60 * mm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), HEADING_FONT_BOLD),
        ("FONTNAME", (0, 1), (-1, -1), BODY_FONT),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("TEXTCOLOR", (0, 0), (-1, 0), ACCENT_TEAL),
        ("TEXTCOLOR", (0, 1), (-1, -1), CHARCOAL),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, ACCENT_TEAL),
        ("LINEBELOW", (0, -1), (-1, -1), 0.3, MID_GRAY),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("ALIGN", (2, 0), (2, -1), "RIGHT"),
    ]))
    story.append(t)

    story.append(PageBreak())

    # ===================================================================
    # PAGE 5 — CREST: Neo4j Graph Screenshot
    # ===================================================================
    story.append(Paragraph("THE CREST PIPELINE", S_SECTION_HEADER))
    story.append(Paragraph("Knowledge Graph", S_SUBSECTION))
    story.append(Spacer(1, 4 * mm))

    story.append(ImagePlaceholder(
        CONTENT_W, 140 * mm,
        caption="Fig. 1 — Crest House knowledge graph: 746 nodes, 1,264 relationships",
        filename="neo4j_graph.png",
    ))
    story.append(Paragraph(
        "Fig. 1 — Crest House knowledge graph: 746 nodes, 1,264 relationships",
        S_CAPTION
    ))

    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "Every Revit element — wall, floor, window, door — becomes a node. Spatial, compositional, "
        "and material relationships become edges. The result is a queryable digital twin that "
        "encodes not just geometry, but constructability.",
        S_BODY
    ))

    story.append(PageBreak())

    # ===================================================================
    # PAGE 6 — CREST: Flask Chat Interface
    # ===================================================================
    story.append(Paragraph("THE CREST PIPELINE", S_SECTION_HEADER))
    story.append(Paragraph("Natural Language Query Interface", S_SUBSECTION))
    story.append(Spacer(1, 4 * mm))

    story.append(ImagePlaceholder(
        CONTENT_W, 130 * mm,
        caption="Fig. 2 — Natural language query interface: 'How many walls on the ground floor?' → '53 walls'",
        filename="chat_interface.png",
    ))
    story.append(Paragraph(
        "Fig. 2 — Natural language query interface: "
        "'How many walls on the ground floor?' → '53 walls'",
        S_CAPTION
    ))

    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "The Flask-based interface accepts natural language questions about the building. "
        "Claude translates the question into a Cypher query, executes it against the Neo4j graph, "
        "and returns an answer grounded in the actual BIM data — not hallucinated from training data.",
        S_BODY
    ))

    story.append(PageBreak())

    # ===================================================================
    # PAGE 7 — CREST: Speckle Viewer
    # ===================================================================
    story.append(Paragraph("THE CREST PIPELINE", S_SECTION_HEADER))
    story.append(Paragraph("BIM Interoperability", S_SUBSECTION))
    story.append(Spacer(1, 4 * mm))

    story.append(ImagePlaceholder(
        CONTENT_W, 130 * mm,
        caption="Fig. 3 — Crest House BIM model in Speckle: 737 Revit elements streamed to knowledge graph",
        filename="speckle_viewer.png",
    ))
    story.append(Paragraph(
        "Fig. 3 — Crest House BIM model in Speckle: "
        "737 Revit elements streamed to knowledge graph",
        S_CAPTION
    ))

    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "Speckle serves as the interoperability bridge — extracting structured data from Revit's "
        "proprietary format and exposing it via an open API. From Speckle, a Python ETL script "
        "transforms the data into graph-ready nodes and relationships for Neo4j ingestion.",
        S_BODY
    ))

    story.append(PageBreak())

    # ===================================================================
    # PAGES 8–9 — SOUTH AFRICAN COST INTELLIGENCE
    # ===================================================================
    story.append(Paragraph("CONSTRUCTION INTELLIGENCE IN CONTEXT", S_SECTION_HEADER))
    story.append(HorizontalRule(CONTENT_W))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph(
        "A knowledge graph is only as valuable as the intelligence it encodes. The Crest House "
        "graph was enriched with South African construction cost data — Rand-denominated material "
        "pricing drawn from local supplier databases and specification standards.",
        S_BODY
    ))
    story.append(Paragraph(
        "This enrichment transforms the graph from a geometric record into a decision-support "
        "tool. A query about a wall assembly returns not just dimensions and materials, but "
        "cost per square metre in ZAR, alternative specification options, and SANS 10400 "
        "compliance status.",
        S_BODY
    ))

    story.append(Spacer(1, 4 * mm))
    story.append(ImagePlaceholder(
        CONTENT_W, 80 * mm,
        caption="Cost query output — material specifications with ZAR pricing",
        filename="cost_query.png",
    ))
    story.append(Paragraph(
        "Fig. 4 — Cost intelligence query: material specifications with Rand-denominated pricing",
        S_CAPTION
    ))

    story.append(Spacer(1, 4 * mm))
    story.append(CalloutBox(
        "A wall assembly query returns not just geometry — but material specifications, "
        "cost in ZAR, and regulatory compliance status.",
        CONTENT_W
    ))

    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph("Context Matters", S_SUBSECTION))
    story.append(Paragraph(
        "South African construction operates in a distinct regulatory and economic context. "
        "SANS 10400 governs building compliance. Material pricing fluctuates with local supply "
        "chains, import tariffs, and exchange rates. Labour rates reflect a developing economy. "
        "Any intelligent building system must encode this context — not assume North American "
        "or European defaults.",
        S_BODY
    ))
    story.append(Paragraph(
        "The knowledge graph makes this context explicit and queryable. It does not replace "
        "professional judgement — it augments it with structured, current, local intelligence.",
        S_BODY
    ))

    story.append(PageBreak())

    # ===================================================================
    # PAGE 9 — Cost Intelligence continued (second page of spread)
    # ===================================================================
    story.append(Paragraph("CONSTRUCTION INTELLIGENCE IN CONTEXT", S_SECTION_HEADER))
    story.append(Paragraph("Technical Implementation", S_SUBSECTION))
    story.append(Spacer(1, 3 * mm))

    story.append(Paragraph(
        "Cost data enrichment follows a structured ETL process. Material properties from the "
        "Speckle stream are matched against a local cost database. Each graph node representing "
        "a physical element receives additional properties: unit cost (ZAR/m²), specification "
        "reference, supplier source, and last-updated timestamp.",
        S_BODY
    ))

    cost_data = [
        ["PROPERTY", "SOURCE", "EXAMPLE"],
        ["Unit Cost", "Local supplier DB", "R 1,450 / m²"],
        ["Specification", "SANS 10400", "Part K: Walls"],
        ["Material Grade", "SABS standards", "NFP cement plaster"],
        ["Labour Rate", "Regional rates", "R 380 / day"],
        ["Compliance", "SANS 10400-XA", "Energy efficiency"],
    ]
    ct = Table(cost_data, colWidths=[40 * mm, 45 * mm, 55 * mm])
    ct.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), HEADING_FONT_BOLD),
        ("FONTNAME", (0, 1), (-1, -1), BODY_FONT),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("TEXTCOLOR", (0, 0), (-1, 0), ACCENT_TEAL),
        ("TEXTCOLOR", (0, 1), (-1, -1), CHARCOAL),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, ACCENT_TEAL),
        ("LINEBELOW", (0, -1), (-1, -1), 0.3, MID_GRAY),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(ct)

    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(
        "This approach produces a graph that is not merely descriptive but prescriptive — "
        "capable of answering questions like: <i>'What is the total external wall cost for the "
        "ground floor in ZAR?'</i> or <i>'Which elements do not meet SANS 10400-XA energy "
        "efficiency requirements?'</i>",
        S_BODY
    ))

    story.append(PageBreak())

    # ===================================================================
    # PAGES 10–13 — SELECTED BUILT WORK (4 pages, 1 per project)
    # ===================================================================
    projects = [
        {
            "name": "SFB HOTEL",
            "location": "St Francis Bay, Eastern Cape",
            "year": "2019–2021",
            "image": "sfb_hotel.png",
            "description": (
                "Eight luxury beachfront accommodation units designed in an Afro Zen aesthetic. "
                "Complex unit repetition with bespoke material scheduling across identical-but-"
                "different units exposed the limits of traditional coordination."
            ),
            "callout": (
                "Coordination challenge: 8 units × 40+ material variations = 320 unique "
                "specification decisions managed without a structured data layer."
            ),
        },
        {
            "name": "CREST HOUSE",
            "location": "Cape St Francis, Eastern Cape",
            "year": "2023–2024",
            "image": "crest_house.png",
            "description": (
                "Coastal residential project that became the pilot for the knowledge graph "
                "pipeline. Every element modelled in Revit, streamed through Speckle, and "
                "ingested into Neo4j — proving the concept at residential scale."
            ),
            "callout": (
                "Coordination challenge: This project proved that a single residential building "
                "generates 746 nodes and 1,264 relationships — enough complexity to validate "
                "the graph approach."
            ),
        },
        {
            "name": "RESIDENTIAL PROJECT A",
            "location": "Eastern Cape, South Africa",
            "year": "2022",
            "image": "residential_a.png",
            "description": (
                "[ Placeholder — insert project details. 40-word description of the project, "
                "its context, and its architectural intent. Focus on the coordination complexity "
                "that emerged during delivery. ]"
            ),
            "callout": (
                "Coordination challenge: [ Describe the specific coordination or information "
                "management challenge this project revealed. ]"
            ),
        },
        {
            "name": "RESIDENTIAL PROJECT B",
            "location": "Eastern Cape, South Africa",
            "year": "2021",
            "image": "residential_b.png",
            "description": (
                "[ Placeholder — insert project details. 40-word description of the project, "
                "its context, and its architectural intent. Focus on the coordination complexity "
                "that emerged during delivery. ]"
            ),
            "callout": (
                "Coordination challenge: [ Describe the specific coordination or information "
                "management challenge this project revealed. ]"
            ),
        },
    ]

    for proj in projects:
        story.append(Paragraph(proj["name"], S_PROJECT_TITLE))
        story.append(Paragraph(
            f'{proj["location"]}&nbsp;&nbsp;|&nbsp;&nbsp;{proj["year"]}',
            S_PROJECT_META
        ))
        story.append(ImagePlaceholder(
            CONTENT_W, 110 * mm,
            caption=proj["name"],
            filename=proj["image"],
        ))
        story.append(Spacer(1, 4 * mm))
        story.append(Paragraph(proj["description"], S_BODY))
        story.append(Spacer(1, 2 * mm))
        story.append(CalloutBox(proj["callout"], CONTENT_W))
        story.append(PageBreak())

    # ===================================================================
    # PAGES 14–15 — COMPUTATIONAL EXPERIMENTS
    # ===================================================================
    story.append(Paragraph("SELF-DIRECTED RESEARCH", S_SECTION_HEADER))
    story.append(HorizontalRule(CONTENT_W))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph(
        "Self-taught across the computational design stack — each tool a step toward "
        "building intelligence, not just building imagery.",
        _style("ExperimentIntro", fontName=BODY_FONT, fontSize=10, leading=14,
               textColor=MID_GRAY, alignment=TA_LEFT, spaceAfter=6 * mm)
    ))

    experiments = [
        ("Blender Geometry Nodes", "blender_geonodes.png",
         "Procedural geometry generation — exploring rule-based form as a precursor to graph-driven design."),
        ("Grasshopper Parametric", "grasshopper_definition.png",
         "Parametric definition studies — visual programming as a gateway to computational thinking."),
        ("AI-Generated Worlds", "ai_worlds.png",
         "Marble / WorldLabs experiments — testing the boundary between generative imagery and spatial logic."),
        ("RunChat Workflow", "runchat_canvas.png",
         "AI workflow orchestration — chaining LLM calls for structured architectural analysis."),
        ("Neo4j Spatial Queries", "neo4j_spatial.png",
         "Graph-based spatial queries — 'Which rooms are adjacent to the kitchen?' answered in milliseconds."),
        ("Skelmet Monitoring", "skelmet_interface.png",
         "Building monitoring interface — real-time environmental data as another layer of building intelligence."),
    ]

    # First 3 experiments
    row1_data = []
    for name, fname, caption in experiments[:3]:
        row1_data.append([
            ImagePlaceholder(50 * mm, 45 * mm, caption="", filename=fname),
        ])

    # Build as grid — 3 columns
    col_w = CONTENT_W / 3
    img_w = col_w - 6 * mm

    for row_start in [0, 3]:
        row_items = experiments[row_start:row_start + 3]
        img_cells = []
        cap_cells = []
        for name, fname, caption in row_items:
            img_cells.append(ImagePlaceholder(img_w, 48 * mm, caption="", filename=fname))
            cap_cells.append(Paragraph(
                f'<b>{name}</b><br/>{caption}',
                _style("GridCap", fontName=BODY_FONT, fontSize=7.5, leading=10,
                       textColor=CHARCOAL, alignment=TA_CENTER)
            ))

        grid = Table(
            [img_cells, cap_cells],
            colWidths=[col_w] * 3,
            rowHeights=[52 * mm, None],
        )
        grid.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3 * mm),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 2 * mm),
            ("BOTTOMPADDING", (0, 1), (-1, 1), 6 * mm),
        ]))
        story.append(grid)

    story.append(PageBreak())

    # PAGE 15 — Computational Experiments continued (narrative)
    story.append(Paragraph("SELF-DIRECTED RESEARCH", S_SECTION_HEADER))
    story.append(Paragraph("The Learning Trajectory", S_SUBSECTION))
    story.append(Spacer(1, 3 * mm))

    story.append(Paragraph(
        "Each of these experiments represents a self-directed investigation into a different "
        "layer of the computational design stack. None were undertaken as academic exercises — "
        "each addressed a specific question arising from practice:",
        S_BODY
    ))

    questions = [
        "<b>Blender Geometry Nodes:</b> Can procedural rules generate buildable geometry?",
        "<b>Grasshopper:</b> How does parametric variation map to construction variation?",
        "<b>AI Image Generation:</b> Where exactly does the gap between image and building occur?",
        "<b>RunChat / Claude API:</b> Can LLMs translate natural language into structured graph queries?",
        "<b>Neo4j:</b> Is a property graph the right data model for building intelligence?",
        "<b>Skelmet:</b> How does real-time sensor data integrate with the building knowledge layer?",
    ]
    for q in questions:
        story.append(Paragraph(f"·&nbsp;&nbsp;{q}", _style(
            "QItem", fontName=BODY_FONT, fontSize=9, leading=13,
            textColor=CHARCOAL, leftIndent=6 * mm, spaceAfter=2 * mm,
        )))

    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(
        "The answer, in every case, pointed toward the same conclusion: the missing layer "
        "between AI and architecture is not more computing power or better algorithms. "
        "It is structured knowledge — the kind that knowledge graphs provide.",
        S_BODY
    ))

    story.append(PageBreak())

    # ===================================================================
    # PAGES 16–17 — THE ILLUSION GAP IN THE FIELD
    # ===================================================================
    story.append(Paragraph("WHAT AI CANNOT SEE", S_SECTION_HEADER))
    story.append(HorizontalRule(CONTENT_W))
    story.append(Spacer(1, 4 * mm))

    # Two side-by-side placeholders
    side_w = (CONTENT_W - 6 * mm) / 2
    side_h = 90 * mm

    side_table = Table(
        [[
            ImagePlaceholder(side_w, side_h, caption="AI-generated architectural render",
                             filename="ai_render.png"),
            ImagePlaceholder(side_w, side_h, caption="Knowledge graph of the same building",
                             filename="graph_comparison.png"),
        ]],
        colWidths=[side_w + 3 * mm, side_w + 3 * mm],
    )
    side_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(side_table)

    cap_table = Table(
        [[
            Paragraph("AI-Generated Render", _style(
                "LeftCap", fontName=BODY_FONT, fontSize=8, leading=11,
                textColor=MID_GRAY, alignment=TA_CENTER)),
            Paragraph("Knowledge Graph of Same Building", _style(
                "RightCap", fontName=BODY_FONT, fontSize=8, leading=11,
                textColor=MID_GRAY, alignment=TA_CENTER)),
        ]],
        colWidths=[side_w + 3 * mm, side_w + 3 * mm],
    )
    cap_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2 * mm),
    ]))
    story.append(cap_table)

    story.append(Spacer(1, 6 * mm))

    story.append(Paragraph(
        "The image on the left is compelling. It suggests materiality, light, proportion, and "
        "place. But it encodes none of these. There is no wall assembly, no structural grid, "
        "no cost, no specification. It is a surface without substance.",
        S_BODY
    ))
    story.append(Paragraph(
        "The graph on the right is visually abstract. But it encodes everything the image cannot: "
        "every element, every relationship, every material property, every cost. It is substance "
        "without surface.",
        S_BODY
    ))
    story.append(Paragraph(
        "The thesis of this portfolio is that architecture needs both — and that the knowledge "
        "graph is the layer that connects them.",
        S_BODY
    ))

    story.append(PageBreak())

    # PAGE 17 — Illusion Gap continued
    story.append(Paragraph("WHAT AI CANNOT SEE", S_SECTION_HEADER))
    story.append(Paragraph("The Evidence", S_SUBSECTION))
    story.append(Spacer(1, 3 * mm))

    comparison_data = [
        ["ATTRIBUTE", "AI IMAGE", "KNOWLEDGE GRAPH"],
        ["Visual appeal", "✓  Photorealistic", "✗  Abstract nodes"],
        ["Structural logic", "✗  None", "✓  Full element hierarchy"],
        ["Material specs", "✗  Implied only", "✓  Explicit properties"],
        ["Cost data", "✗  Not available", "✓  ZAR per element"],
        ["Regulatory", "✗  No compliance", "✓  SANS 10400 mapped"],
        ["Queryable", "✗  Pixel data only", "✓  Cypher / NL queries"],
        ["Coordination", "✗  No relationships", "✓  1,264 edges"],
    ]
    comp_t = Table(comparison_data, colWidths=[35 * mm, 50 * mm, 60 * mm])
    comp_t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), HEADING_FONT_BOLD),
        ("FONTNAME", (0, 1), (-1, -1), BODY_FONT),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("TEXTCOLOR", (0, 0), (-1, 0), ACCENT_TEAL),
        ("TEXTCOLOR", (0, 1), (-1, -1), CHARCOAL),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, ACCENT_TEAL),
        ("LINEBELOW", (0, -1), (-1, -1), 0.3, MID_GRAY),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_BG]),
    ]))
    story.append(comp_t)

    story.append(Spacer(1, 8 * mm))
    story.append(CalloutBox(
        "The image generates desire. The graph generates decisions. Architecture requires both.",
        CONTENT_W,
        accent=ACCENT_TEAL,
    ))

    story.append(PageBreak())

    # ===================================================================
    # PAGES 18–19 — RESEARCH TRAJECTORY
    # ===================================================================
    story.append(Paragraph("WHERE THIS GOES", S_SECTION_HEADER))
    story.append(HorizontalRule(CONTENT_W))
    story.append(Spacer(1, 4 * mm))

    phases = [
        {
            "title": "Phase 1 — Automate the Graph",
            "body": (
                "The current pipeline is manual: Revit → Speckle → Python ETL → Neo4j. "
                "Phase 1 automates the ingestion — a Speckle webhook triggers graph updates "
                "whenever the BIM model changes. The goal is a live, always-current knowledge "
                "graph that mirrors the design model in real time."
            ),
        },
        {
            "title": "Phase 2 — Standardise the Ontology",
            "body": (
                "The Crest House graph uses a bespoke schema. Phase 2 develops a standardised "
                "ontology for residential buildings — a consistent node/edge vocabulary that "
                "works across projects, firms, and regulatory contexts. This is the foundation "
                "for interoperability and scale."
            ),
        },
        {
            "title": "Phase 3 — Constrained Generation",
            "body": (
                "With a standardised, automated graph, Phase 3 explores constrained generative "
                "design: AI that generates not images, but proposals — spatial configurations "
                "that satisfy structural, material, cost, and regulatory constraints encoded "
                "in the knowledge graph. Generation that is intelligent by construction."
            ),
        },
    ]

    for phase in phases:
        story.append(Paragraph(phase["title"], S_PHASE_TITLE))
        story.append(Paragraph(phase["body"], S_BODY))

    story.append(Spacer(1, 6 * mm))
    story.append(HorizontalRule(CONTENT_W, color=ACCENT_GOLD))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("MaCAD Alignment", S_SUBSECTION))
    story.append(Paragraph(
        "The MaCAD programme at IAAC provides the precise environment this research requires. "
        "Graph Machine Learning (Term 3) offers the mathematical foundations for learning over "
        "building graphs. The BIM &amp; Smart Construction studio (Term 2) connects directly to "
        "the Speckle-to-graph pipeline. Faculty alignment is strong: Alan Rynne brings Speckle "
        "expertise and open-source BIM interoperability; David Andrés León brings computational "
        "AI tools applied to architectural production.",
        S_BODY
    ))

    story.append(Spacer(1, 4 * mm))
    story.append(CalloutBox(
        "The research questions that remain are not about feasibility. "
        "They are about scale, standardisation, and integration.",
        CONTENT_W,
        accent=ACCENT_GOLD,
    ))

    story.append(PageBreak())

    # PAGE 19 — Research Trajectory continued
    story.append(Paragraph("WHERE THIS GOES", S_SECTION_HEADER))
    story.append(Paragraph("Research Questions", S_SUBSECTION))
    story.append(Spacer(1, 3 * mm))

    rqs = [
        "How can BIM-to-graph ingestion be fully automated via Speckle webhooks?",
        "What ontology best represents residential building elements, relationships, and constraints?",
        "Can graph neural networks learn to predict coordination conflicts before they occur?",
        "How should cost and compliance data be structured for real-time graph enrichment?",
        "What are the constraints for generative design that respects graph-encoded building logic?",
    ]
    for i, rq in enumerate(rqs, 1):
        story.append(Paragraph(
            f'<font color="#{ACCENT_TEAL.hexval()[2:]}">{i}.</font>&nbsp;&nbsp;{rq}',
            _style("RQ", fontName=BODY_FONT, fontSize=9.5, leading=14,
                   textColor=CHARCOAL, spaceAfter=3 * mm, leftIndent=4 * mm)
        ))

    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph("Timeline", S_SUBSECTION))

    timeline_data = [
        ["TERM", "FOCUS", "OUTPUT"],
        ["Term 1", "Foundations — computational methods, data structures", "Automated ingestion pipeline"],
        ["Term 2", "BIM & Smart Construction studio", "Standardised ontology v1"],
        ["Term 3", "Graph Machine Learning", "GNN conflict prediction prototype"],
        ["Thesis", "Constrained generation", "Published research + open-source toolkit"],
    ]
    tl = Table(timeline_data, colWidths=[22 * mm, 78 * mm, 70 * mm])
    tl.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), HEADING_FONT_BOLD),
        ("FONTNAME", (0, 1), (-1, -1), BODY_FONT),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("TEXTCOLOR", (0, 0), (-1, 0), ACCENT_TEAL),
        ("TEXTCOLOR", (0, 1), (0, -1), ACCENT_GOLD),
        ("TEXTCOLOR", (1, 1), (-1, -1), CHARCOAL),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, ACCENT_TEAL),
        ("LINEBELOW", (0, -1), (-1, -1), 0.3, MID_GRAY),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_BG]),
    ]))
    story.append(tl)

    story.append(PageBreak())

    # ===================================================================
    # PAGE 20 — PROFESSIONAL PROFILE
    # ===================================================================
    story.append(Paragraph("PROFESSIONAL PROFILE", S_SECTION_HEADER))
    story.append(HorizontalRule(CONTENT_W))
    story.append(Spacer(1, 4 * mm))

    # Education
    story.append(Paragraph("Education", S_SUBSECTION))
    story.append(Paragraph(
        "BTech Architectural Technology — Cape Peninsula University of Technology (CPUT), 1998",
        S_BODY
    ))

    # Registration
    story.append(Paragraph("Professional Registration", S_SUBSECTION))
    story.append(Paragraph(
        "South African Council for the Architectural Profession (SACAP)<br/>"
        "Registration: ST 1897 — Senior Architectural Technologist",
        S_BODY
    ))

    # Practice
    story.append(Paragraph("Practice", S_SUBSECTION))
    story.append(Paragraph(
        "<b>SMS Architecture</b> — Cape St Francis, South Africa<br/>"
        "500+ completed buildings across residential, hospitality, and commercial sectors.<br/>"
        "25 years of practice in the Eastern Cape coastal region.",
        S_BODY
    ))
    story.append(Paragraph(
        "<b>Skeleton Studio</b> — Computational design research practice, est. 2024<br/>"
        "Focused on knowledge graphs, BIM interoperability, and AI-augmented architectural intelligence.",
        S_BODY
    ))

    story.append(Spacer(1, 4 * mm))

    # Technical Skills Grid
    story.append(Paragraph("Technical Skills", S_SUBSECTION))

    skills = [
        "Revit", "Speckle", "Neo4j", "Python", "Cypher",
        "MCP", "Blender", "Grasshopper", "Flask", "Claude API",
    ]
    skill_cols = 5
    skill_rows = []
    for i in range(0, len(skills), skill_cols):
        skill_rows.append(skills[i:i + skill_cols])

    # Pad last row if needed
    while len(skill_rows[-1]) < skill_cols:
        skill_rows[-1].append("")

    skill_cell_w = CONTENT_W / skill_cols
    skill_table_data = []
    for row in skill_rows:
        cells = []
        for sk in row:
            if sk:
                cells.append(Paragraph(sk, _style(
                    "SkillCell", fontName=HEADING_FONT_BOLD, fontSize=8.5,
                    leading=11, textColor=WHITE, alignment=TA_CENTER,
                )))
            else:
                cells.append("")
        skill_table_data.append(cells)

    sk_table = Table(skill_table_data, colWidths=[skill_cell_w] * skill_cols,
                     rowHeights=[10 * mm] * len(skill_rows))
    sk_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CHARCOAL),
        ("ROUNDEDCORNERS", [3, 3, 3, 3]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, MID_GRAY),
        ("TOPPADDING", (0, 0), (-1, -1), 2 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2 * mm),
    ]))
    story.append(sk_table)

    story.append(Spacer(1, 8 * mm))

    # Contact
    story.append(Paragraph("Contact", S_SUBSECTION))
    story.append(Paragraph(
        "Sean Skelton<br/>"
        "SMS Architecture<br/>"
        "Cape St Francis, South Africa<br/>"
        "smsarchitecture@tiscali.co.za<br/>"
        "SACAP ST 1897",
        _style("Contact", fontName=BODY_FONT, fontSize=10, leading=15,
               textColor=CHARCOAL, spaceAfter=4 * mm)
    ))

    story.append(Spacer(1, 8 * mm))
    story.append(HorizontalRule(CONTENT_W, color=ACCENT_GOLD))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "<i>The Illusion Gap is not a critique of AI. It is an argument for completing it.</i>",
        _style("Closing", fontName=BODY_FONT, fontSize=10, leading=14,
               textColor=MID_GRAY, alignment=TA_CENTER)
    ))

    # ------------------------------------------------------------------
    # BUILD
    # ------------------------------------------------------------------
    doc.build(story, onFirstPage=tmpl.on_page, onLaterPages=tmpl.on_page)
    print(f"Portfolio generated: {output_path}")
    file_size = os.path.getsize(output_path)
    print(f"File size: {file_size / 1024:.0f} KB ({file_size / (1024*1024):.1f} MB)")
    print(f"Pages: {tmpl.page_count}")


if __name__ == "__main__":
    build_portfolio()

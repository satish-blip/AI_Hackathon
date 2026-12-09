#!/usr/bin/env python3
"""Generate the editable McKinsey-style 16:9 Executive & Technical Appendix Deck
for Project 01 — Actuarial Skill-Augmented RAG Assistant (v2.3).

Design grammar adapted from likaku/Mck-ppt-design-skill:
  - Pure flat aesthetic (zero shadows, zero 3D, zero gradients, zero connectors)
  - Strict NAVY (#051C2C) + WHITE + DARK_GRAY + 4 semantic accents
  - Georgia serif titles + Arial sans-serif body + Courier New inline formulas
  - _clean_shape() strips <p:style> on every shape for zero PowerPoint repair warnings
  - 100% native editable shapes, tables, and clustered column chart
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Sequence, Tuple

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

# Paths
PREWORK_DIR = Path(__file__).resolve().parent.parent
OUT_PPTX = PREWORK_DIR / "docs" / "Actuarial-Skill-RAG-Executive-Deck.pptx"

# Canvas & Grid Constants (16:9 Widescreen)
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
LM = Inches(0.65)
CW = Inches(12.033)  # Right margin at 12.683"

# McKinsey Flat Palette (No Cyan, No Gradients, No Shadows)
NAVY = RGBColor(0x05, 0x1C, 0x2C)
NAVY_SOFT = RGBColor(0x16, 0x35, 0x4D)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)
DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
MED_GRAY = RGBColor(0x66, 0x66, 0x66)
LINE_GRAY = RGBColor(0xCC, 0xCC, 0xCC)
BG_GRAY = RGBColor(0xF2, 0xF2, 0xF2)
ROW_ALT = RGBColor(0xF7, 0xF9, 0xFB)

ACCENT_BLUE = RGBColor(0x00, 0x6B, 0xA6)
TINT_BLUE = RGBColor(0xE3, 0xF2, 0xFD)
ACCENT_GREEN = RGBColor(0x00, 0x7A, 0x53)
TINT_GREEN = RGBColor(0xE8, 0xF5, 0xE9)
ACCENT_ORANGE = RGBColor(0xD4, 0x6A, 0x00)
TINT_ORANGE = RGBColor(0xFF, 0xF3, 0xE0)
ACCENT_RED = RGBColor(0xC6, 0x28, 0x28)
TINT_RED = RGBColor(0xFF, 0xEB, 0xEE)

LIGHT_ICE = RGBColor(0xD6, 0xE4, 0xF0)
MUTED_ICE = RGBColor(0xA9, 0xC6, 0xDC)
RULE_NAVY = RGBColor(0x2A, 0x4B, 0x66)

FONT_TITLE = "Georgia"
FONT_BODY = "Arial"
FONT_MONO = "Courier New"


def clean_shape(shape) -> None:
    """Remove <p:style> to prevent PowerPoint repair warnings and shadow drift."""
    el = shape._element
    for child in list(el):
        if child.tag.endswith("}style"):
            el.remove(child)


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    left,
    top,
    width,
    height,
    fill_color: Optional[RGBColor] = None,
    border_color: Optional[RGBColor] = None,
    border_pt: float = 0.75,
):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, int(left), int(top), int(width), int(height))
    if fill_color is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_color
    else:
        sh.fill.background()
    if border_color is not None:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    clean_shape(sh)
    return sh


def add_hline(slide, left, top, width, color: RGBColor = LINE_GRAY, thickness_pt: float = 1.25):
    return add_rect(slide, left, top, width, Pt(thickness_pt), fill_color=color, border_color=None)


def add_arrow(slide, left, top, width, height, color: RGBColor = MED_GRAY):
    sh = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, int(left), int(top), int(width), int(height))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    clean_shape(sh)
    return sh


def add_textbox(
    slide,
    left,
    top,
    width,
    height,
    text: str = "",
    font_name: str = FONT_BODY,
    font_size: float = 12,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = DARK_GRAY,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    margin_lr: float = 0.04,
    margin_tb: float = 0.02,
):
    tb = slide.shapes.add_textbox(int(left), int(top), int(width), int(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin_lr)
    tf.margin_right = Inches(margin_lr)
    tf.margin_top = Inches(margin_tb)
    tf.margin_bottom = Inches(margin_tb)
    p = tf.paragraphs[0]
    p.alignment = align
    if text:
        r = p.add_run()
        r.text = text
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    clean_shape(tb)
    return tb


def add_bullets(
    slide,
    left,
    top,
    width,
    height,
    items: Sequence[Tuple[str, str]],
    font_size: float = 10.5,
    space_after: float = 4.5,
    bullet_char: str = "• ",
    lead_color: RGBColor = NAVY,
    body_color: RGBColor = DARK_GRAY,
    font_name: str = FONT_BODY,
):
    """Add structured bold-lead + body bullet list inside a single clean textbox."""
    tb = slide.shapes.add_textbox(int(left), int(top), int(width), int(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for i, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if lead:
            r0 = p.add_run()
            r0.text = f"{bullet_char}{lead} "
            r0.font.name = font_name
            r0.font.size = Pt(font_size)
            r0.font.bold = True
            r0.font.color.rgb = lead_color
            r1 = p.add_run()
            r1.text = body
            r1.font.name = font_name
            r1.font.size = Pt(font_size)
            r1.font.bold = False
            r1.font.color.rgb = body_color
        else:
            r1 = p.add_run()
            r1.text = f"{bullet_char}{body}"
            r1.font.name = font_name
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = body_color
    clean_shape(tb)
    return tb


def add_action_title(slide, title: str, kicker: str = "") -> None:
    """Standard McKinsey white-background action title with thin bottom rule."""
    set_slide_bg(slide, WHITE)
    if kicker:
        add_textbox(
            slide, LM, Inches(0.16), CW, Inches(0.20),
            text=kicker.upper(), font_name=FONT_BODY, font_size=9,
            bold=True, color=ACCENT_BLUE, margin_lr=0.0, margin_tb=0.0,
        )
        add_textbox(
            slide, LM, Inches(0.38), CW, Inches(0.70),
            text=title, font_name=FONT_TITLE, font_size=19.5,
            bold=True, color=NAVY, margin_lr=0.0, margin_tb=0.0,
        )
    else:
        add_textbox(
            slide, LM, Inches(0.28), CW, Inches(0.76),
            text=title, font_name=FONT_TITLE, font_size=20.5,
            bold=True, color=NAVY, margin_lr=0.0, margin_tb=0.0,
        )
    add_hline(slide, LM, Inches(1.12), CW, color=NAVY, thickness_pt=1.5)


def add_takeaway_bar(slide, lead: str, text: str, y_in: float = 6.32, h_in: float = 0.56) -> None:
    add_rect(slide, LM, Inches(y_in), CW, Inches(h_in), fill_color=BG_GRAY, border_color=None)
    add_rect(slide, LM, Inches(y_in), Inches(0.08), Inches(h_in), fill_color=NAVY, border_color=None)
    tb = slide.shapes.add_textbox(LM + Inches(0.18), Inches(y_in + 0.06), CW - Inches(0.26), Inches(h_in - 0.12))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    r0 = p.add_run()
    r0.text = f"{lead} "
    r0.font.name = FONT_BODY
    r0.font.size = Pt(11.5)
    r0.font.bold = True
    r0.font.color.rgb = NAVY
    r1 = p.add_run()
    r1.text = text
    r1.font.name = FONT_BODY
    r1.font.size = Pt(11.5)
    r1.font.color.rgb = DARK_GRAY
    clean_shape(tb)


def add_footer(slide, source_text: str, slide_num: int, total_slides: int) -> None:
    add_hline(slide, LM, Inches(6.98), CW, color=LINE_GRAY, thickness_pt=0.75)
    add_textbox(
        slide, LM, Inches(7.04), Inches(10.6), Inches(0.30),
        text=source_text, font_name=FONT_BODY, font_size=9,
        color=MED_GRAY, margin_lr=0.0, margin_tb=0.0,
    )
    add_textbox(
        slide, LM + Inches(10.7), Inches(7.04), Inches(1.333), Inches(0.30),
        text=f"{slide_num} / {total_slides}", font_name=FONT_BODY, font_size=9,
        bold=True, color=MED_GRAY, align=PP_ALIGN.RIGHT, margin_lr=0.0, margin_tb=0.0,
    )


def style_table_cell(
    cell,
    text: str,
    font_size: float = 9.5,
    bold: bool = False,
    color: RGBColor = DARK_GRAY,
    fill_color: Optional[RGBColor] = None,
    align=PP_ALIGN.LEFT,
    font_name: str = FONT_BODY,
) -> None:
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.04)
    cell.margin_bottom = Inches(0.04)
    if fill_color is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill_color
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color


def set_cell_borders(cell, color_hex: str = "CCCCCC", sz: str = "6") -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        for existing in list(tcPr.findall(qn(f"a:{edge}"))):
            tcPr.remove(existing)
        ln = tcPr.makeelement(qn(f"a:{edge}"), {"w": str(int(sz) * 1270), "cap": "flat", "cmpd": "sng"})
        solid = ln.makeelement(qn("a:solidFill"), {})
        srgb = solid.makeelement(qn("a:srgbClr"), {"val": color_hex})
        solid.append(srgb)
        ln.append(solid)
        tcPr.append(ln)


# =============================================================================
# SLIDE 1 — DECK COVER
# =============================================================================
def build_slide_1_cover(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, NAVY)

    # Flat geometric left accent bar
    add_rect(slide, Inches(0.0), Inches(0.0), Inches(0.24), Inches(4.5), fill_color=ACCENT_BLUE)
    add_rect(slide, Inches(0.0), Inches(4.5), Inches(0.24), Inches(3.0), fill_color=ACCENT_GREEN)

    # Top kicker
    add_textbox(
        slide, Inches(0.95), Inches(1.15), Inches(11.4), Inches(0.35),
        text="OFFICE AI HACKATHON  |  PROJECT 01",
        font_name=FONT_BODY, font_size=12, bold=True, color=MUTED_ICE,
    )

    # Main Cover Title
    add_textbox(
        slide, Inches(0.95), Inches(1.65), Inches(11.4), Inches(1.55),
        text="Actuarial Skill-Augmented\nRAG Assistant",
        font_name=FONT_TITLE, font_size=42, bold=True, color=WHITE,
    )

    # Subtitle
    add_textbox(
        slide, Inches(0.95), Inches(3.40), Inches(11.0), Inches(0.85),
        text="Governed, Audit-Ready AI for General Insurance Pricing, Reserving,\nReinsurance & Valuation Workflows (v2.3)",
        font_name=FONT_BODY, font_size=18, color=LIGHT_ICE,
    )

    # Divider rule
    add_hline(slide, Inches(0.95), Inches(4.60), Inches(11.4), color=RULE_NAVY, thickness_pt=1.5)

    # 3 flat metadata callout tiles
    cards = [
        ("16 GOVERNED SKILLS", "Pricing, Reserving, Cat PML, IFRS 17, ASOP 23 & Comms"),
        ("4-STAGE HYBRID PIPELINE", "Lexical + Dense RRF Fusion + Pre-Flight Router Gate"),
        ("HUMAN-LED EVALUATION", "Zero-Leak Blind Arena + 19/19 Worked Math Checks"),
    ]
    gap = Inches(0.28)
    card_w = (Inches(11.4) - gap * 2) / 3
    for idx, (head, desc) in enumerate(cards):
        cx = Inches(0.95) + idx * (card_w + gap)
        add_rect(slide, cx, Inches(4.92), card_w, Inches(1.25), fill_color=NAVY_SOFT, border_color=RULE_NAVY, border_pt=0.75)
        add_textbox(
            slide, cx + Inches(0.16), Inches(5.06), card_w - Inches(0.32), Inches(0.30),
            text=head, font_name=FONT_BODY, font_size=11, bold=True, color=MUTED_ICE,
        )
        add_textbox(
            slide, cx + Inches(0.16), Inches(5.38), card_w - Inches(0.32), Inches(0.66),
            text=desc, font_name=FONT_BODY, font_size=11.5, color=WHITE,
        )

    # Bottom date / repo metadata
    add_textbox(
        slide, Inches(0.95), Inches(6.65), Inches(8.0), Inches(0.35),
        text="Repository: satish-blip/AI_Hackathon  •  01-actuarial-skill-rag-assistant",
        font_name=FONT_BODY, font_size=10, color=MUTED_ICE,
    )
    add_textbox(
        slide, Inches(9.2), Inches(6.65), Inches(3.15), Inches(0.35),
        text="December 2026", font_name=FONT_BODY, font_size=10,
        bold=True, color=LIGHT_ICE, align=PP_ALIGN.RIGHT,
    )


# =============================================================================
# SLIDE 2 — THE PROBLEM WE ARE SOLVING
# =============================================================================
def build_slide_2_problem(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_action_title(
        slide,
        "Generic LLMs fail P&C actuarial peer review due to silent assumptions, context dilution, and template hijacking",
        kicker="01 | The Problem We Are Solving",
    )

    # Top 3 Problem Pillars
    pillars = [
        (
            "1. Unverified 'Black-Box' Outputs",
            ACCENT_RED,
            TINT_RED,
            [
                ("Silent assumptions:", "Guesses trend, capping, LDFs, or expense loads without asking for sign-off."),
                ("Hardcoded numbers:", "Outputs static totals or unrequested Python/HTML scripts instead of live Excel formulas."),
                ("No audit trail:", "Lacks PASS/FAIL tie-outs, ASOP 23/41/56 checks, or worked numerical spot-checks."),
            ],
        ),
        (
            "2. Context-Stuffing Dilution",
            ACCENT_ORANGE,
            TINT_ORANGE,
            [
                ("Prompt bloat:", "Stuffing all 16 actuarial playbooks (~15,000+ tokens) into every call inflates cost and latency."),
                ("Instruction drift:", "Competing reserving, pricing, cat, and IFRS 17 rules dilute model attention."),
                ("Hard to govern:", "Monolithic mega-prompts cannot be peer-reviewed or versioned by domain owners."),
            ],
        ),
        (
            "3. Template Hijacking ('When Skills Harm')",
            ACCENT_BLUE,
            TINT_BLUE,
            [
                ("Over-triggering:", "Naïve RAG forces multi-tab workbook templates onto conceptual Q&A or onboarding queries."),
                ("Wrong modality:", "Asking 'how to understand a rater' triggers an unrequested HTML app or script dump."),
                ("Erodes trust:", "Actuaries abandon AI tools that ignore simple questions in favor of rigid boilerplate."),
            ],
        ),
    ]
    gap = Inches(0.24)
    col_w = (CW - gap * 2) / 3
    for i, (title, accent, tint, bullets) in enumerate(pillars):
        x = LM + i * (col_w + gap)
        add_rect(slide, x, Inches(1.28), col_w, Inches(2.45), fill_color=WHITE, border_color=LINE_GRAY, border_pt=0.75)
        add_rect(slide, x, Inches(1.28), col_w, Inches(0.08), fill_color=accent)
        add_rect(slide, x, Inches(1.36), col_w, Inches(0.40), fill_color=tint)
        add_textbox(
            slide, x + Inches(0.12), Inches(1.42), col_w - Inches(0.24), Inches(0.30),
            text=title, font_name=FONT_BODY, font_size=11.0, bold=True, color=NAVY,
        )
        add_bullets(
            slide, x + Inches(0.12), Inches(1.82), col_w - Inches(0.24), Inches(1.82),
            bullets, font_size=10, space_after=4.0,
        )

    # Comparison Matrix Table
    add_textbox(
        slide, LM, Inches(3.86), CW, Inches(0.26),
        text="Why Existing AI Approaches Fall Short for Practicing Actuaries",
        font_name=FONT_BODY, font_size=12, bold=True, color=NAVY, margin_lr=0.0,
    )

    headers = ["Governance Dimension", "Raw Unassisted LLM", "All-Skills Stuffed Prompt", "Naïve Vector RAG", "Skill-RAG Target State"]
    rows_data = [
        ["Formula & Audit Rigor", "Ad-hoc; silent guesses & static totals", "Diluted across 16 competing specs", "Good on builds; leaks into Q&A", "100% live formulas + PASS/FAIL checks"],
        ["Prompt Focus & Cost", "Low tokens; high manual rework", "~15k+ tokens every turn", "1 matched skill (~850–1,100 tok)", "1 matched skill + Stage-1 gate (~75% save)"],
        ["Exploratory / Q&A Fit", "Concise, but lacks P&C rigor", "Verbose & template-heavy", "Hijacks Q&A with workbook specs", "Pre-Flight Router isolates Q&A & onboarding"],
        ["Peer Review & Control", "No versioned skill ownership", "Monolithic; hard to maintain", "No math verification on skills", "v2.3 YAML owners + 19/19 math CI checks"],
    ]
    tbl_shape = slide.shapes.add_table(5, 5, int(LM), int(Inches(4.16)), int(CW), int(Inches(2.00)))
    tbl = tbl_shape.table
    col_widths = [Inches(2.15), Inches(2.35), Inches(2.35), Inches(2.40), Inches(2.783)]
    for idx, w in enumerate(col_widths):
        tbl.columns[idx].width = w

    for c, h in enumerate(headers):
        fill = ACCENT_GREEN if c == 4 else NAVY
        style_table_cell(tbl.cell(0, c), h, font_size=9.5, bold=True, color=WHITE, fill_color=fill)
        set_cell_borders(tbl.cell(0, c), "051C2C", "6")

    for r_idx, row_vals in enumerate(rows_data, start=1):
        bg = WHITE if r_idx % 2 == 1 else ROW_ALT
        for c, val in enumerate(row_vals):
            cell_bg = TINT_GREEN if c == 4 else bg
            style_table_cell(
                tbl.cell(r_idx, c), val, font_size=9.2,
                bold=(c == 0 or c == 4), color=NAVY if c in (0, 4) else DARK_GRAY, fill_color=cell_bg,
            )
            set_cell_borders(tbl.cell(r_idx, c), "CCCCCC", "4")

    add_takeaway_bar(
        slide,
        "Core Objective:",
        "Deliver institutional P&C rigor automatically when building deliverables — while staying concise and non-intrusive on advisory and onboarding questions.",
    )
    add_footer(slide, "Source: Project 01 Architecture Analysis (TECHNICAL_ARCHITECTURE.md, SKILL_SCHEMA_SPEC.md v2.3)", 2, total)


# =============================================================================
# SLIDE 3 — SOLUTION & PROPOSED 4-STAGE PIPELINE
# =============================================================================
def build_slide_3_solution(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_action_title(
        slide,
        "A 4-stage Hybrid Skill-RAG and Pre-Flight Router delivers governed actuarial outputs without hijacking",
        kicker="02 | Solution & Proposed Pipeline",
    )

    # Upper 4-Stage Pipeline Flow
    stages = [
        (
            "STAGE 0",
            "Offline Skill Indexing",
            NAVY,
            "$0 • <70 ms",
            "ingest.py parses 16 skills (YAML <= 440, Stg1 <= 320, Tot <= 1,100 tok) into skill_index.json.",
        ),
        (
            "STAGE 1",
            "Hybrid Retrieval (RRF)",
            ACCENT_BLUE,
            "<2 ms + RRF",
            "Merges $0 Sparse Lexical (IDF + neg triggers + anchors) with Dense Cosine via k=60 RRF.",
        ),
        (
            "STAGE 2",
            "Pre-Flight Router Gate",
            ACCENT_ORANGE,
            "~350 ms + Veto",
            "Fast LLM evaluates Top-3 (or All-16) + deterministic regex guard prevents template hijacking.",
        ),
        (
            "STAGE 3",
            "2-Stage Execution",
            ACCENT_GREEN,
            "LLM + JS Files",
            "Confirms Stage-1 assumptions first, then builds Stage-2 blueprint + on-demand .xlsx/.pptx/SVG.",
        ),
    ]
    arrow_w = Inches(0.28)
    arrow_gap = Inches(0.08)
    box_w = (CW - 3 * (arrow_w + 2 * arrow_gap)) / 4
    y_flow = Inches(1.30)
    h_flow = Inches(1.85)

    for i, (tag, name, accent, badge, desc) in enumerate(stages):
        x = LM + i * (box_w + arrow_w + 2 * arrow_gap)
        add_rect(slide, x, y_flow, box_w, h_flow, fill_color=WHITE, border_color=LINE_GRAY, border_pt=0.75)
        add_rect(slide, x, y_flow, box_w, Inches(0.32), fill_color=accent)
        add_textbox(
            slide, x + Inches(0.10), y_flow + Inches(0.04), box_w - Inches(0.20), Inches(0.24),
            text=f"{tag}  •  {badge}", font_name=FONT_BODY, font_size=8.8, bold=True, color=WHITE,
        )
        add_textbox(
            slide, x + Inches(0.10), y_flow + Inches(0.40), box_w - Inches(0.20), Inches(0.28),
            text=name, font_name=FONT_BODY, font_size=11.5, bold=True, color=NAVY,
        )
        add_textbox(
            slide, x + Inches(0.10), y_flow + Inches(0.72), box_w - Inches(0.20), Inches(1.05),
            text=desc, font_name=FONT_BODY, font_size=9.6, color=DARK_GRAY,
        )
        if i < 3:
            ax = x + box_w + arrow_gap
            add_arrow(slide, ax, y_flow + Inches(0.76), arrow_w, Inches(0.30), color=MED_GRAY)

    # Lower Left: 3-Lane Anti-Hijacking Router Contract
    left_w = Inches(5.80)
    right_x = LM + left_w + Inches(0.28)
    right_w = CW - left_w - Inches(0.28)

    add_textbox(
        slide, LM, Inches(3.32), left_w, Inches(0.28),
        text="3-Lane Anti-Hijacking Router Contract",
        font_name=FONT_BODY, font_size=12, bold=True, color=NAVY, margin_lr=0.0,
    )
    lanes = [
        (
            "ENFORCE_SKILL",
            ACCENT_GREEN,
            TINT_GREEN,
            "Explicit build/extract request (e.g., 'Build incurred loss triangle with LDFs & BF IBNR') -> Stage-1 intake gate -> Stage-2 formulas & PASS/FAIL checks.",
        ),
        (
            "REFERENCE_ONLY",
            ACCENT_BLUE,
            TINT_BLUE,
            "Onboarding, audit, or sign-off query (e.g., 'How do I understand our new rater model?') -> Borrows domain concepts only; suppresses rigid templates.",
        ),
        (
            "NO_SKILL_NEEDED",
            ACCENT_ORANGE,
            TINT_ORANGE,
            "Pure conceptual or formula Q&A (e.g., 'When to use Bornhuetter-Ferguson vs. Chain-Ladder?') -> Direct single-turn actuarial answer with formula & check.",
        ),
    ]
    for idx, (label, accent, tint, desc) in enumerate(lanes):
        ly = Inches(3.62) + idx * Inches(0.86)
        add_rect(slide, LM, ly, left_w, Inches(0.80), fill_color=tint, border_color=accent, border_pt=0.75)
        add_rect(slide, LM, ly, Inches(0.10), Inches(0.80), fill_color=accent)
        add_textbox(
            slide, LM + Inches(0.16), ly + Inches(0.04), left_w - Inches(0.24), Inches(0.20),
            text=label, font_name=FONT_MONO, font_size=9.2, bold=True, color=NAVY,
        )
        add_textbox(
            slide, LM + Inches(0.16), ly + Inches(0.24), left_w - Inches(0.24), Inches(0.52),
            text=desc, font_name=FONT_BODY, font_size=8.8, color=DARK_GRAY,
        )

    # Lower Right: 16 Governed P&C Skills Domain Map
    add_textbox(
        slide, right_x, Inches(3.32), right_w, Inches(0.28),
        text="16 Governed P&C Actuarial Skills (v2.3)",
        font_name=FONT_BODY, font_size=12, bold=True, color=NAVY, margin_lr=0.0,
    )
    clusters = [
        ("Pricing, Raters & GLMs (5)", "01 Account Excel • 03 Spliced Web Tool • 06 Rater Lineage • 09 Rate Indication • 11 GLM & Retention"),
        ("Reserving, Cat & IFRS 17 (3)", "08 Loss Triangles & IBNR • 13 Nat Cat OEP/AEP PML • 14 IFRS 17 LRC/LIC & RA"),
        ("Slips, Loss Runs & Data QA (3)", "04 Policy Slip & Tower • 05 Loss Run Tie-Out • 15 ASOP 23 Policy-Claims Reconciliation"),
        ("Treaty, AvE & Advisory (5)", "02 Executive PPT • 07 Domain Q&A • 10 Reinsurance XoL • 12 RARC & AvE • 16 Non-Tech Comms"),
    ]
    for idx, (chead, cbody) in enumerate(clusters):
        cy = Inches(3.62) + idx * Inches(0.65)
        add_rect(slide, right_x, cy, right_w, Inches(0.60), fill_color=WHITE, border_color=LINE_GRAY, border_pt=0.75)
        add_rect(slide, right_x, cy, Inches(0.08), Inches(0.60), fill_color=NAVY)
        add_textbox(
            slide, right_x + Inches(0.14), cy + Inches(0.03), right_w - Inches(0.20), Inches(0.19),
            text=chead, font_name=FONT_BODY, font_size=9.2, bold=True, color=NAVY,
        )
        add_textbox(
            slide, right_x + Inches(0.14), cy + Inches(0.22), right_w - Inches(0.20), Inches(0.36),
            text=cbody, font_name=FONT_BODY, font_size=8.6, color=DARK_GRAY,
        )

    add_takeaway_bar(
        slide,
        "Zero-Backend Deployment:",
        "Identical Python engine and single-file browser Studio (standalone_studio.html) supporting 8 LLM providers with API keys isolated in browser sessionStorage.",
    )
    add_footer(slide, "Source: pre-work/app/rag_engine.py, pre-work/app/ingest.py, pre-work/SKILL_SCHEMA_SPEC.md (v2.3)", 3, total)


# =============================================================================
# SLIDE 4 — BLIND TEST OUTPUTS & RECOMMENDATION
# =============================================================================
def build_slide_4_blind_results(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_action_title(
        slide,
        "Skill-RAG won 12 of 15 blind screening queries (+0.57 pts); recommend human-actuary blind pilot and v2.3 rollout",
        kicker="03 | Blind Test Outputs & Recommendation",
    )

    left_w = Inches(6.55)
    right_x = LM + left_w + Inches(0.28)
    right_w = CW - left_w - Inches(0.28)

    # Top-left 3 KPI Tiles
    kpis = [
        ("12 / 15", "Blind Screening Wins (80%)", ACCENT_GREEN, TINT_GREEN),
        ("+0.57 pts", "Avg Uplift (4.56 vs. 3.99)", ACCENT_BLUE, TINT_BLUE),
        ("100%", "CI Gates: 77/77 • 25/25 • 19/19", NAVY, BG_GRAY),
    ]
    kgap = Inches(0.14)
    kw = (left_w - 2 * kgap) / 3
    for i, (val, lbl, accent, tint) in enumerate(kpis):
        kx = LM + i * (kw + kgap)
        add_rect(slide, kx, Inches(1.28), kw, Inches(0.84), fill_color=tint, border_color=accent, border_pt=0.75)
        add_textbox(
            slide, kx + Inches(0.08), Inches(1.33), kw - Inches(0.16), Inches(0.38),
            text=val, font_name=FONT_TITLE, font_size=19, bold=True, color=NAVY, align=PP_ALIGN.CENTER,
        )
        add_textbox(
            slide, kx + Inches(0.06), Inches(1.74), kw - Inches(0.12), Inches(0.32),
            text=lbl, font_name=FONT_BODY, font_size=8.6, bold=True, color=DARK_GRAY, align=PP_ALIGN.CENTER,
        )

    # Native Editable Clustered Column Chart
    chart_data = CategoryChartData()
    chart_data.categories = ["Analyst (n=5)", "Mid-Level (n=5)", "Senior (n=5)", "Overall (n=15)"]
    chart_data.add_series("Without RAG (Raw)", (3.90, 3.90, 4.16, 3.99))
    chart_data.add_series("With Skill-RAG + Router", (4.44, 4.68, 4.56, 4.56))

    chart_shape = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, int(LM), int(Inches(2.24)), int(left_w), int(Inches(3.22)), chart_data
    )
    chart = chart_shape.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    chart.legend.font.name = FONT_BODY
    chart.legend.font.size = Pt(9.5)

    plot = chart.plots[0]
    plot.gap_width = 90
    plot.has_data_labels = True
    data_labels = plot.data_labels
    data_labels.font.name = FONT_BODY
    data_labels.font.size = Pt(9)
    data_labels.font.bold = True
    data_labels.font.color.rgb = DARK_GRAY
    data_labels.number_format = "0.00"

    plot.series[0].format.fill.solid()
    plot.series[0].format.fill.fore_color.rgb = ACCENT_ORANGE
    plot.series[1].format.fill.solid()
    plot.series[1].format.fill.fore_color.rgb = ACCENT_GREEN

    val_axis = chart.value_axis
    val_axis.minimum_scale = 0.0
    val_axis.maximum_scale = 5.0
    val_axis.major_unit = 1.0
    val_axis.tick_labels.font.name = FONT_BODY
    val_axis.tick_labels.font.size = Pt(9)
    cat_axis = chart.category_axis
    cat_axis.tick_labels.font.name = FONT_BODY
    cat_axis.tick_labels.font.size = Pt(9.5)

    # Governance note below chart
    add_textbox(
        slide, LM, Inches(5.52), left_w, Inches(0.68),
        text=(
            "Screening Ref Only (RAG_vs_Raw_Benchmark.xlsx, 1–5 scale): Largest uplift on build tasks "
            "(ENFORCE_SKILL: 4.51 vs. 3.67, +0.84; REFERENCE_ONLY: 2/2 wins). Chart is natively editable — "
            "replace with live human actuary scores exported from Zero-Leak Blind Arena."
        ),
        font_name=FONT_BODY, font_size=8.8, italic=True, color=MED_GRAY, margin_lr=0.0,
    )

    # Right Top: Diagnostic Learning (2 Raw Wins Fixed)
    add_rect(slide, right_x, Inches(1.28), right_w, Inches(1.88), fill_color=TINT_ORANGE, border_color=ACCENT_ORANGE, border_pt=0.75)
    add_rect(slide, right_x, Inches(1.28), right_w, Inches(0.07), fill_color=ACCENT_ORANGE)
    add_textbox(
        slide, right_x + Inches(0.14), Inches(1.40), right_w - Inches(0.28), Inches(0.26),
        text="What the 2 Raw Wins Taught Us (Fixed in v2.3)",
        font_name=FONT_BODY, font_size=11.5, bold=True, color=NAVY,
    )
    add_bullets(
        slide, right_x + Inches(0.12), Inches(1.70), right_w - Inches(0.24), Inches(1.40),
        [
            ("Q5 (Loss Development, 3.5 vs. 4.5):", "Generic Excel skill lacked triangle LDFs -> fixed by adding dedicated Skill 08 (loss_reserving_triangle_ibnr)."),
            ("Q12 (Bühlmann-Straub, 4.6 vs. 4.8):", "Old Q&A skill truncated estimators -> fixed with explicit v-hat/a-hat formulas & 2,800-token budget."),
        ],
        font_size=9.5, space_after=4.5,
    )

    # Right Bottom: 3-Step Recommendation
    add_rect(slide, right_x, Inches(3.30), right_w, Inches(2.88), fill_color=TINT_BLUE, border_color=NAVY, border_pt=0.75)
    add_rect(slide, right_x, Inches(3.30), right_w, Inches(0.07), fill_color=NAVY)
    add_textbox(
        slide, right_x + Inches(0.14), Inches(3.42), right_w - Inches(0.28), Inches(0.26),
        text="3-Step Implementation Recommendation",
        font_name=FONT_BODY, font_size=11.5, bold=True, color=NAVY,
    )
    add_bullets(
        slide, right_x + Inches(0.12), Inches(3.74), right_w - Inches(0.24), Inches(2.38),
        [
            ("1. Run 2-Week Blind Human Pilot:", "Have Pricing, Reserving & Reinsurance actuaries score live queries in Zero-Leak Blind Arena and export Human Database (.xlsx/.jsonl)."),
            ("2. Operationalize Skill Governance:", "Assign named YAML owners & quarterly peer-review dates across all 16 skills; enforce verify_skills_and_tokens.py CI gate."),
            ("3. Adopt as Team Co-Pilot Standard:", "Deploy zero-backend Studio with mandatory Stage-1 assumption sign-off and on-demand .xlsx/.pptx/SVG builders."),
        ],
        font_size=9.6, space_after=5.0, bullet_char="",
    )

    add_takeaway_bar(
        slide,
        "Decision Ask:",
        "Approve a 2-week blind human-actuary evaluation cohort and designate domain skill owners across the 16 P&C workflows.",
    )
    add_footer(slide, "Source: pre-work/RAG_vs_Raw_Benchmark (1).xlsx (15-query blind screening) & verify_skills_and_tokens.py (v2.3)", 4, total)


# =============================================================================
# SLIDE 5 — APPENDIX DIVIDER
# =============================================================================
def build_slide_5_appendix_divider(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, NAVY)

    add_rect(slide, Inches(0.0), Inches(0.0), Inches(0.24), Inches(7.5), fill_color=ACCENT_BLUE)
    add_textbox(
        slide, Inches(0.95), Inches(0.90), Inches(11.4), Inches(0.32),
        text="TECHNICAL APPENDIX", font_name=FONT_BODY, font_size=12, bold=True, color=MUTED_ICE,
    )
    add_textbox(
        slide, Inches(0.95), Inches(1.30), Inches(11.4), Inches(0.85),
        text="Pipeline Architecture Deep-Dive",
        font_name=FONT_TITLE, font_size=36, bold=True, color=WHITE,
    )
    add_textbox(
        slide, Inches(0.95), Inches(2.15), Inches(11.2), Inches(0.55),
        text="Intuitive Approach, Mathematical Formulation, Implementation Details & Design Rationale for Every Pipeline Stage",
        font_name=FONT_BODY, font_size=15, color=LIGHT_ICE,
    )
    add_hline(slide, Inches(0.95), Inches(2.85), Inches(11.4), color=RULE_NAVY, thickness_pt=1.5)

    roadmap = [
        ("A1", "Stage 0 — 3-Block Skill Schema, Token Budgets & Offline Indexing (ingest.py)"),
        ("A2", "Stage 1A — Sparse Lexical Retrieval ($0 TF-IDF, Asymmetric Sim, Negative Triggers & Anchors)"),
        ("A3", "Stage 1B & 1C — Dense Semantic Embeddings, Calibration & Hybrid RRF Fusion"),
        ("A4", "Stage 2 — Pre-Flight Skill-Need Router & Dual Deterministic Regex Guards"),
        ("A5", "Stage 3 — Two-Stage Execution, Browser-Native Builders & Zero-Leak Blind Arena"),
        ("A6", "Complete 16-Skill Actuarial Registry (v2.3) & Automated Verification Scorecard"),
    ]
    for idx, (code, label) in enumerate(roadmap):
        ry = Inches(3.15) + idx * Inches(0.62)
        add_rect(slide, Inches(0.95), ry, Inches(0.65), Inches(0.46), fill_color=ACCENT_BLUE)
        add_textbox(
            slide, Inches(0.95), ry + Inches(0.06), Inches(0.65), Inches(0.34),
            text=code, font_name=FONT_BODY, font_size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
        )
        add_rect(slide, Inches(1.72), ry, Inches(10.63), Inches(0.46), fill_color=NAVY_SOFT, border_color=RULE_NAVY, border_pt=0.5)
        add_textbox(
            slide, Inches(1.88), ry + Inches(0.07), Inches(10.3), Inches(0.34),
            text=label, font_name=FONT_BODY, font_size=12, color=WHITE,
        )


# =============================================================================
# SHARED 4-QUADRANT APPENDIX HELPER (A1–A5)
# =============================================================================
def build_appendix_quadrant_slide(
    prs: Presentation,
    slide_num: int,
    total: int,
    kicker: str,
    action_title: str,
    intuitive: Sequence[Tuple[str, str]],
    math_lines: Sequence[Tuple[str, str]],
    implementation: Sequence[Tuple[str, str]],
    reasoning: Sequence[Tuple[str, str]],
    takeaway_lead: str,
    takeaway_text: str,
    source_text: str,
) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_action_title(slide, action_title, kicker=kicker)

    gap_x = Inches(0.24)
    gap_y = Inches(0.18)
    qw = (CW - gap_x) / 2
    qh = Inches(2.36)
    y_top = Inches(1.26)
    y_bot = y_top + qh + gap_y

    quads = [
        (LM, y_top, "1. Intuitive Approach", ACCENT_BLUE, TINT_BLUE, intuitive, FONT_BODY),
        (LM + qw + gap_x, y_top, "2. Mathematical Approach", NAVY, BG_GRAY, math_lines, FONT_BODY),
        (LM, y_bot, "3. Implementation Details", ACCENT_GREEN, TINT_GREEN, implementation, FONT_BODY),
        (LM + qw + gap_x, y_bot, "4. Reasoning for Selection", ACCENT_ORANGE, TINT_ORANGE, reasoning, FONT_BODY),
    ]
    for qx, qy, qtitle, accent, tint, items, fname in quads:
        add_rect(slide, qx, qy, qw, qh, fill_color=WHITE, border_color=LINE_GRAY, border_pt=0.75)
        add_rect(slide, qx, qy, qw, Inches(0.06), fill_color=accent)
        add_rect(slide, qx, qy + Inches(0.06), qw, Inches(0.32), fill_color=tint)
        add_textbox(
            slide, qx + Inches(0.12), qy + Inches(0.10), qw - Inches(0.24), Inches(0.24),
            text=qtitle, font_name=FONT_BODY, font_size=11, bold=True, color=NAVY,
        )
        add_bullets(
            slide, qx + Inches(0.10), qy + Inches(0.44), qw - Inches(0.20), qh - Inches(0.50),
            items, font_size=9.5, space_after=3.5, font_name=fname,
        )

    add_takeaway_bar(slide, takeaway_lead, takeaway_text)
    add_footer(slide, source_text, slide_num, total)


# =============================================================================
# SLIDE 11 — APPENDIX A6: COMPLETE 16-SKILL REGISTRY & VERIFICATION SCORECARD
# =============================================================================
def build_slide_11_registry(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_action_title(
        slide,
        "All 16 v2.3 actuarial skills pass schema, token-budget, routing, and worked-example arithmetic gates",
        kicker="Appendix A6 | Complete 16-Skill Registry & Verification Scorecard",
    )

    left_skills = [
        ("01", "Account Excel Pricing", "On-level exp, trend, basic-limit cap + ILF, (1-V-Q)", "409 / 879"),
        ("02", "Executive PPT Planner", "Pyramid storyline, zero-plug rate-change waterfalls", "390 / 809"),
        ("03", "Governed Web Tool", "Lognormal MLE/MoM, Hill SE, S(x)=p_u(u/x)^a, VaR/TVaR", "435 / 872"),
        ("04", "Policy Slip & Tower", "Peril x Region deductibles, continuity check, ROL", "434 / 867"),
        ("05", "Loss Run Extractor", "Carrier tie-out, Ex-CWOP severity, SUMIFS tabs", "419 / 751"),
        ("06", "Excel Rater Lineage", "Quote chain, magic-constant flags, arc elasticity", "430 / 665"),
        ("07", "P&C Domain Q&A", "Front-loaded BF/CL, Bühlmann-Straub v-hat/a-hat", "402 / 609"),
        ("08", "Loss Triangles & IBNR", "Vol-weighted INDEX LDFs, CL / BF / Cape Cod IBNR", "403 / 1060"),
    ]
    right_skills = [
        ("09", "Portfolio Rate Indication", "Parallelogram CRLF, W&M R_comp, Var Perm & PLR", "397 / 1069"),
        ("10", "Reinsurance XoL Treaty", "Leveraged ground-up burn (+65.0%), ILF, reinst ROL", "418 / 1093"),
        ("11", "GLM & Retention Opt", "Log-link exp(beta), Double-Lift, OB, logit margin", "415 / 1046"),
        ("12", "Portfolio RARC & AvE", "Lloyd's RARC bridge, centered mix-shift, AvE", "420 / 1093"),
        ("13", "Nat Cat OEP/AEP PML", "10k-yr YLT OEP/AEP, TVaR sub-additivity, Net Loss", "394 / 1097"),
        ("14", "IFRS 17 PAA/GMM Val", "LRC, onerous LC, discounted LIC BEL, Lognormal RA", "436 / 851"),
        ("15", "ASOP 23 Data Audit", "Pro-rata day-count earned exp, orphan & GL tie-out", "422 / 1023"),
        ("16", "Non-Tech Stakeholder", "Headline-first, jargon table, range & after-tax", "409 / 955"),
    ]

    gap = Inches(0.22)
    tw = (CW - gap) / 2

    for col_idx, data in enumerate((left_skills, right_skills)):
        tx = LM + col_idx * (tw + gap)
        tshape = slide.shapes.add_table(9, 4, int(tx), int(Inches(1.28)), int(tw), int(Inches(4.02)))
        tbl = tshape.table
        widths = [Inches(0.42), Inches(1.65), Inches(2.94), Inches(0.896)]
        for ci, w in enumerate(widths):
            tbl.columns[ci].width = w
        for ci, hdr in enumerate(["#", "Skill Name", "Core Encoded Actuarial Math", "Hdr / Tot"]):
            style_table_cell(tbl.cell(0, ci), hdr, font_size=8.8, bold=True, color=WHITE, fill_color=NAVY)
            set_cell_borders(tbl.cell(0, ci), "051C2C", "6")
        for ri, (num, name, math_s, tok) in enumerate(data, start=1):
            bg = WHITE if ri % 2 == 1 else ROW_ALT
            style_table_cell(tbl.cell(ri, 0), num, font_size=8.5, bold=True, color=NAVY, fill_color=bg, align=PP_ALIGN.CENTER)
            style_table_cell(tbl.cell(ri, 1), name, font_size=8.5, bold=True, color=NAVY, fill_color=bg)
            style_table_cell(tbl.cell(ri, 2), math_s, font_size=8.3, color=DARK_GRAY, fill_color=bg)
            style_table_cell(tbl.cell(ri, 3), tok, font_size=8.2, color=MED_GRAY, fill_color=bg, align=PP_ALIGN.RIGHT, font_name=FONT_MONO)
            for ci in range(4):
                set_cell_borders(tbl.cell(ri, ci), "CCCCCC", "4")

    # Verification Scorecard Strip (5 KPI Pills)
    pills = [
        ("16 / 16", "Schemas & Caps Pass\n(<=440 / <=1,100 tok)"),
        ("77 / 77", "Top-1 Disambiguation\n(100.0% Accuracy)"),
        ("25 / 25", "Pre-Flight Router Gates\n(100.0% Accuracy)"),
        ("5 / 5", "Hybrid RRF Unit Tests\n(Synonym & OOD)"),
        ("19 / 19", "Worked-Example Math\nChecks Verified"),
    ]
    pgap = Inches(0.14)
    pw = (CW - 4 * pgap) / 5
    for i, (big, sub) in enumerate(pills):
        px = LM + i * (pw + pgap)
        add_rect(slide, px, Inches(5.46), pw, Inches(0.74), fill_color=TINT_GREEN, border_color=ACCENT_GREEN, border_pt=0.75)
        add_textbox(
            slide, px + Inches(0.06), Inches(5.49), pw - Inches(0.12), Inches(0.28),
            text=big, font_name=FONT_TITLE, font_size=15, bold=True, color=ACCENT_GREEN, align=PP_ALIGN.CENTER,
        )
        add_textbox(
            slide, px + Inches(0.06), Inches(5.78), pw - Inches(0.12), Inches(0.38),
            text=sub, font_name=FONT_BODY, font_size=8.2, bold=True, color=NAVY, align=PP_ALIGN.CENTER,
        )

    add_takeaway_bar(
        slide,
        "Zero-Cost CI Governance:",
        "Every PR runs verify_skills_and_tokens.py at $0 API cost — blocking formula regressions, token-budget bloat, or routing drift before merge.",
    )
    add_footer(slide, "Source: pre-work/scripts/verify_skills_and_tokens.py (v2.3) & pre-work/skills/01..16_*.md", 11, total)


def build_deck() -> Path:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    total = 11

    # Main 4 Executive Slides
    build_slide_1_cover(prs)
    build_slide_2_problem(prs, total)
    build_slide_3_solution(prs, total)
    build_slide_4_blind_results(prs, total)

    # Appendix Divider + 6 Technical Deep-Dive Slides
    build_slide_5_appendix_divider(prs)

    # Slide 6 — A1: Stage 0 Offline Indexing
    build_appendix_quadrant_slide(
        prs, 6, total,
        kicker="Appendix A1 | Stage 0: Skill Library & Offline Indexing",
        action_title="Stage 0 compiles 16 versioned Markdown skills into a $0 static JSON index with strict token hygiene",
        intuitive=[
            ("Handbook metaphor:", "Instead of stuffing 16 manuals into every prompt, the assistant opens only the single chapter needed."),
            ("3-Block progressive layout:", "YAML Index Header (routing metadata) -> Stage 1 Intake Gate (questions) -> Stage 2 Blueprint (formulas & checks)."),
            ("Human-readable governance:", "Each skill is plain Markdown with named owner, peer-review date, and ASOP/CAS sources."),
        ],
        math_lines=[
            ("Smoothed IDF (N = 16 skills):", "IDF(t) = ln((1 + 16) / (1 + df(t))) + 1.0"),
            ("BPE Token Estimator:", "tok(x) = max(round(1.33 * words), round(chars / 4.2))"),
            ("Hard Hygiene Caps:", "YAML Header <= 440 tok; Stage 1 <= 320 tok; Stage 1 + 2 <= 1,100 tok."),
            ("Turn-1 Context Savings:", "71%–88% smaller prompt on Turn 1 vs. loading full Stage 1+2 payload."),
        ],
        implementation=[
            ("Indexer (ingest.py):", "Parses skills/01..16_*.md + prompts/00_common_orchestrator.md -> app/index/skill_index.json (< 70 ms, $0)."),
            ("CI Verifier:", "verify_skills_and_tokens.py enforces schema keys, no-code hygiene, token caps, and 19/19 worked-example math checks."),
            ("Dual-Parity Runtime:", "Identical JSON index powers both Python server (rag_engine.py) and browser Studio (standalone_studio.html)."),
        ],
        reasoning=[
            ("Beats hosted vector DBs at 16–50 skills:", "Eliminates ChromaDB/Pinecone servers, Docker drift, and cold-start failures."),
            ("Deterministic Git PR review:", "Actuaries review skill formula edits directly in Git diffs; CI blocks math or budget regressions."),
            ("Portable & air-gap safe:", "Static JSON embeds directly into a single HTML file that runs offline in any corporate browser."),
        ],
        takeaway_lead="Why Stage 0 Matters:",
        takeaway_text="Strict 3-block token caps and automated worked-example math checks turn institutional actuarial standards into version-controlled software.",
        source_text="Source: pre-work/app/ingest.py, pre-work/SKILL_SCHEMA_SPEC.md, pre-work/scripts/verify_skills_and_tokens.py",
    )

    # Slide 7 — A2: Stage 1A Sparse Lexical Retrieval
    build_appendix_quadrant_slide(
        prs, 7, total,
        kicker="Appendix A2 | Stage 1A: Sparse Lexical Retrieval ($0 Tier)",
        action_title="Stage 1A delivers < 2 ms acronym precision using asymmetric TF-IDF, negative triggers, and domain anchors",
        intuitive=[
            ("Exact actuarial vocabulary:", "Catches specialist terms (IBNR, CRLF, XoL, RARC, OEP/AEP, IFRS 17, ASOP 23) that generic embeddings blur."),
            ("Contrastive guardrails:", "Each skill lists negative_triggers so look-alike terms (e.g., 'Excel') do not collide across pricing, reserving, and rater audits."),
            ("Short-query fairness:", "Asymmetric length damping prevents concise 8-word user queries from losing score against detailed headers."),
        ],
        math_lines=[
            ("TF-IDF Feature Weight:", "w(t) = (1 + ln(tf(t))) * IDF(t) over stemmed unigrams + adjacent bigrams."),
            ("Asymmetric Containment:", "asym(q, d) = (q . d) / (||q||_2 * ||d||_2^0.55)  [0.55 damped doc norm]."),
            ("Contrastive Lexical Score:", "S_lex = clip((asym_pos - 0.30 * asym_neg) * 0.72 + AnchorBoost, 0, 0.98)."),
            ("Anchor Boosts:", "AnchorBoost = 0.38 + 0.08 * min(2, hits - 1); +0.36 pure-theory Q&A boost."),
        ],
        implementation=[
            ("Dual-Parity Code:", "Implemented identically in SkillRAGEngine.evaluate_query() (Python) and routeQueryLocally() (JS)."),
            ("Performance:", "< 2 ms execution latency, $0 API cost, 100% deterministic across runs."),
            ("Deferral Rules:", "Generic Excel modeling defers when specialized anchors (e.g., triangle, XoL, IFRS 17, GLM) fire."),
        ],
        reasoning=[
            ("Why asymmetric norm (0.55)?", "Standard cosine normalizes by ||d||_2^1.0, unfairly penalizing rich skill headers vs. short queries."),
            ("Why negative triggers?", "Reduces false positives by 0.30 * asym_neg when two skills share high-frequency words like 'Excel' or 'loss'."),
            ("Why keep a $0 lexical tier?", "Guarantees instant offline routing and anchors hybrid fusion when dense embeddings are unavailable."),
        ],
        takeaway_lead="Why Stage 1A Matters:",
        takeaway_text="Achieves 77/77 (100%) Top-1 disambiguation at $0 API cost and < 2 ms latency before any embedding or router LLM is called.",
        source_text="Source: pre-work/app/rag_engine.py, pre-work/app/build_standalone.py, pre-work/docs/TECHNICAL_ARCHITECTURE.md Sec 4",
    )

    # Slide 8 — A3: Stage 1B & 1C Dense Embeddings & Hybrid RRF Fusion
    build_appendix_quadrant_slide(
        prs, 8, total,
        kicker="Appendix A3 | Stage 1B & 1C: Dense Embeddings & Hybrid RRF Fusion",
        action_title="Stage 1B/1C rescues zero-keyword paraphrases via calibrated cosine similarity, k=60 RRF, and a 0.32 floor",
        intuitive=[
            ("Meaning over exact words:", "Dense embeddings match paraphrases with zero shared terms (e.g., 'retention & exclusions' -> Policy Slip Analyzer)."),
            ("Rank + score consensus:", "Reciprocal Rank Fusion (RRF) rewards skills ranked high by BOTH lexical and semantic engines."),
            ("Confidence floor safety:", "Weak matches below 0.32 fall back to general Q&A unless the top skill clearly dominates #2 by >= 1.75x."),
        ],
        math_lines=[
            ("Calibrated Dense Cosine:", "S_sem = clip((cos(q, d) - 0.35) / 0.55, 0.0, 0.98)."),
            ("Weighted RRF (k = 60):", "RRF_norm = min(1.0, 61 * [0.45/(60 + r_lex) + 0.55/(60 + r_sem)])."),
            ("Hybrid Linear Fusion:", "S_hybrid = min(0.98, 0.40*S_lex + 0.40*S_sem + 0.20*RRF_norm)."),
            ("Fallback Floor & Dominance:", "Route to Q&A if top < 0.32 AND NOT (top >= 0.18 and top >= 1.75 * runner_up)."),
        ],
        implementation=[
            ("Lazy Session Cache:", "Batches 16 skill summaries once; each live query sends 1 vector request (8s timeout) across 5 supported endpoints."),
            ("4 Selectable Modes:", "hybrid_rrf (default), lexical_only, semantic_only, llm_full_catalog — plus live weight presets in UI."),
            ("Graceful Auto-Fallback:", "Providers without browser embeddings (Anthropic, Groq, DeepSeek) auto-route via Lexical + Full-Catalog (All-16) Router."),
        ],
        reasoning=[
            ("Why hybrid over single-mode?", "Pure embeddings blur actuarial acronyms; pure lexical misses paraphrases — fusion captures both."),
            ("Why k = 60 RRF + linear blend?", "RRF stabilizes score-scale differences across Gemini/OpenAI/Mistral embeddings while linear blend preserves confidence margins."),
            ("Why 0.32 floor + 1.75x rule?", "Prevents weak noise matches from forcing a builder skill on out-of-domain or conceptual prompts."),
        ],
        takeaway_lead="Why Stage 1B/1C Matters:",
        takeaway_text="Combines exact P&C acronym precision with paraphrase recall, verified 5/5 on synonym rescue, acronym precision, and OOD rejection.",
        source_text="Source: pre-work/app/rag_engine.py (compute_hybrid_fusion), pre-work/docs/TECHNICAL_ARCHITECTURE.md Sec 5–6",
    )

    # Slide 9 — A4: Stage 2 Pre-Flight Skill-Need Router & Dual Regex Guards
    build_appendix_quadrant_slide(
        prs, 9, total,
        kicker="Appendix A4 | Stage 2: Pre-Flight Skill-Need Router & Safety Guards",
        action_title="Stage 2 pairs a fast Router LLM with deterministic regex vetoes to eliminate 'When Skills Harm' hijacking",
        intuitive=[
            ("Senior actuary triage desk:", "Decides BEFORE generation whether a prompt wants a built file, onboarding guidance, or pure theory Q&A."),
            ("Prevents template hijacking:", "'How do I understand our new rater?' gets REFERENCE_ONLY advice instead of an unrequested HTML app."),
            ("Full UI transparency:", "Every verdict exposes the exact router prompt, raw LLM JSON output, and active regex flags in the Studio."),
        ],
        math_lines=[
            ("Step 1 — Router LLM Verdict:", "Evaluates Top-3 (or All-16) Purpose + When NOT to enforce -> JSON {decision, skill_id, reason}."),
            ("Step 2 — Deterministic Veto:", "IF decision == ENFORCE_SKILL AND (ONBOARD_OR_GOV OR PURE_THEORY_QA) AND NOT EXPLICIT_DELIVERABLE -> override."),
            ("Step 3 — Target Normalization:", "NO_SKILL_NEEDED -> actuarial_domain_qa; REFERENCE_ONLY -> top non-Q&A builder skill."),
            ("Step 4 — Timeout Fallback:", "On 10s timeout or non-JSON output -> deterministic classifySkillNeedLocally()."),
        ],
        implementation=[
            ("Fast Router Budget:", "runPreFlightRouterLLM() uses maxOutputTokens: 350 and 10s AbortController timeout (~250–600 ms)."),
            ("3 Regex Guard Sets:", "ONBOARD_OR_GOVERNANCE_REGEX, PURE_THEORY_QA_REGEX, and EXPLICIT_DELIVERABLE_REGEX (synced Python/JS)."),
            ("Verified Accuracy:", "25/25 (100%) Pre-Flight Router gate tests pass across all 3 lanes (ENFORCE / REFERENCE / NO_SKILL)."),
        ],
        reasoning=[
            ("Why not LLM-only router?", "Fast LLMs occasionally over-trigger ENFORCE_SKILL on exploratory prompts containing words like 'rater' or 'IFRS 17'."),
            ("Why not regex-only router?", "Regex alone misses nuanced user intent and multi-clause requests across 16 specialized domains."),
            ("Why LLM + deterministic veto?", "Combines semantic nuance with hard safety bounds — zero false-positive template hijacks in testing."),
        ],
        takeaway_lead="Why Stage 2 Matters:",
        takeaway_text="Solves the #1 production failure mode of skill-based RAG ('When Skills Harm') with 100% verified routing precision.",
        source_text="Source: pre-work/app/rag_engine.py, pre-work/app/build_standalone.py, pre-work/docs/TECHNICAL_ARCHITECTURE.md Sec 7",
    )

    # Slide 10 — A5: Stage 3 Two-Stage Execution, Native Builders & Blind Arena
    build_appendix_quadrant_slide(
        prs, 10, total,
        kicker="Appendix A5 | Stage 3: Progressive Execution, Builders & Blind Arena",
        action_title="Stage 3 enforces upfront assumption sign-off, client-side OOXML/SVG builds, and zero-leak blind testing",
        intuitive=[
            ("No silent actuarial guesses:", "Stage 1 pauses to confirm key assumptions (or flags defaults explicitly if the user asks to proceed immediately)."),
            ("Real files, not code dumps:", "On-demand builders compile strict JSON into downloadable .xlsx, .pptx, and interactive SVG dependency graphs."),
            ("Unbiased human validation:", "Zero-Leak Blind Mode hides lane colors, model names, timing, and router badges until the actuary votes."),
        ],
        math_lines=[
            ("Generation Budgets:", "2,800 tok chat response (prevents mid-formula truncation); 5,200 tok on-demand JSON artifact build."),
            ("Zero-Leak Randomization:", "P(Skill-RAG = Slot A) = 0.50 per run; identities locked until vote submission."),
            ("Orchestrator v1.2 Rules:", "No unrequested code + Proceed-with-defaults + Jurisdiction/reporting basis confirmation."),
            ("Worked-Example CI:", "19/19 arithmetic checks recompute skill spot-checks in Python (tol <= 0.01–0.1)."),
        ],
        implementation=[
            ("Single-File Browser Studio:", "standalone_studio.html runs 8 LLM providers directly from browser (sessionStorage keys, shared Stop button)."),
            ("Pure-JS Native Builders:", "Zero-CDN OOXML .xlsx (live <f> formulas), 16:9 .pptx, and interactive SVG Ceteris Paribus graph."),
            ("Human Preference DB:", "Saves {question, both outputs, winner, notes} to localStorage + JSONL/CSV/Excel export & team merge."),
        ],
        reasoning=[
            ("Why zero-backend browser app?", "Eliminates server hosting, IT procurement delays, and corporate API-key storage liability."),
            ("Why human blind scoring?", "Automated LLM judges exhibit formatting/length bias; practicing actuaries must validate ASOP & filing rigor."),
            ("Why on-demand builders?", "Keeps side-by-side comparison fast and readable while still producing audit-ready Excel/PPT deliverables on click."),
        ],
        takeaway_lead="Why Stage 3 Matters:",
        takeaway_text="Bridges the gap from AI chat to peer-reviewable actuarial deliverables while giving teams an auditable human-preference test harness.",
        source_text="Source: pre-work/prompts/00_common_orchestrator.md (v1.2), pre-work/app/build_standalone.py, TECHNICAL_ARCHITECTURE.md Sec 8–9",
    )

    # Slide 11 — A6: Complete 16-Skill Registry & Verification Scorecard
    build_slide_11_registry(prs, total)

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"Generated {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")
    return OUT_PPTX


if __name__ == "__main__":
    build_deck()

#!/usr/bin/env python3
"""Generate the concise, light-mode, 100% editable McKinsey-style 16:9 Executive
& Technical Appendix Deck for Project 01 — Actuarial Skill-Augmented RAG Assistant (v2.3).

Design grammar adapted from likaku/Mck-ppt-design-skill:
  - Consistent pure-white (#FFFFFF) light background across ALL 11 slides
  - Pure flat aesthetic (zero shadows, zero 3D, zero gradients, zero connectors)
  - Executive conciseness: short scannable lines, generous whitespace, 10.5–12.5pt body
  - Highlighted amber [UPDATE] / [TBD] placeholders for uncollected human blind-test data
  - _clean_shape() strips <p:style> on every shape for zero PowerPoint repair warnings
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Sequence, Tuple

from pptx import Presentation
from pptx.dml.color import RGBColor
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

# McKinsey Flat Light-Mode Palette
NAVY = RGBColor(0x05, 0x1C, 0x2C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
MED_GRAY = RGBColor(0x66, 0x66, 0x66)
LINE_GRAY = RGBColor(0xD0, 0xD7, 0xDE)
BG_GRAY = RGBColor(0xF4, 0xF6, 0xF8)
ROW_ALT = RGBColor(0xF8, 0xFA, 0xFC)

ACCENT_BLUE = RGBColor(0x00, 0x6B, 0xA6)
TINT_BLUE = RGBColor(0xEA, 0xF4, 0xFB)
ACCENT_GREEN = RGBColor(0x00, 0x7A, 0x53)
TINT_GREEN = RGBColor(0xEA, 0xF6, 0xF0)
ACCENT_ORANGE = RGBColor(0xD4, 0x6A, 0x00)
TINT_ORANGE = RGBColor(0xFF, 0xF4, 0xE5)
ACCENT_RED = RGBColor(0xC6, 0x28, 0x28)
TINT_RED = RGBColor(0xFD, 0xEE, 0xEE)

# Explicit User-Update Placeholder Highlight
PLACEHOLDER_BG = RGBColor(0xFF, 0xF8, 0xDC)
PLACEHOLDER_BORDER = ACCENT_ORANGE

FONT_TITLE = "Georgia"
FONT_BODY = "Arial"
FONT_MONO = "Courier New"


def clean_shape(shape) -> None:
    """Remove <p:style> to prevent PowerPoint repair warnings and shadow drift."""
    el = shape._element
    for child in list(el):
        if child.tag.endswith("}style"):
            el.remove(child)


def set_slide_bg(slide, color: RGBColor = WHITE) -> None:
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
    font_size: float = 11.0,
    space_after: float = 6.0,
    bullet_char: str = "• ",
    lead_color: RGBColor = NAVY,
    body_color: RGBColor = DARK_GRAY,
    font_name: str = FONT_BODY,
):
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
    set_slide_bg(slide, WHITE)
    if kicker:
        add_textbox(
            slide, LM, Inches(0.18), CW, Inches(0.20),
            text=kicker.upper(), font_name=FONT_BODY, font_size=9.5,
            bold=True, color=ACCENT_BLUE, margin_lr=0.0, margin_tb=0.0,
        )
        add_textbox(
            slide, LM, Inches(0.40), CW, Inches(0.68),
            text=title, font_name=FONT_TITLE, font_size=20.0,
            bold=True, color=NAVY, margin_lr=0.0, margin_tb=0.0,
        )
    else:
        add_textbox(
            slide, LM, Inches(0.28), CW, Inches(0.76),
            text=title, font_name=FONT_TITLE, font_size=21.0,
            bold=True, color=NAVY, margin_lr=0.0, margin_tb=0.0,
        )
    add_hline(slide, LM, Inches(1.14), CW, color=NAVY, thickness_pt=1.5)


def add_takeaway_bar(slide, lead: str, text: str, y_in: float = 6.32, h_in: float = 0.54) -> None:
    add_rect(slide, LM, Inches(y_in), CW, Inches(h_in), fill_color=BG_GRAY)
    add_rect(slide, LM, Inches(y_in), Inches(0.08), Inches(h_in), fill_color=NAVY)
    tb = slide.shapes.add_textbox(int(LM + Inches(0.18)), int(Inches(y_in + 0.05)), int(CW - Inches(0.26)), int(Inches(h_in - 0.10)))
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
        slide, LM, Inches(7.04), Inches(10.6), Inches(0.28),
        text=source_text, font_name=FONT_BODY, font_size=9,
        color=MED_GRAY, margin_lr=0.0, margin_tb=0.0,
    )
    add_textbox(
        slide, LM + Inches(10.7), Inches(7.04), Inches(1.333), Inches(0.28),
        text=f"{slide_num} / {total_slides}", font_name=FONT_BODY, font_size=9,
        bold=True, color=MED_GRAY, align=PP_ALIGN.RIGHT, margin_lr=0.0, margin_tb=0.0,
    )


def style_table_cell(
    cell,
    text: str,
    font_size: float = 10.0,
    bold: bool = False,
    color: RGBColor = DARK_GRAY,
    fill_color: Optional[RGBColor] = None,
    align=PP_ALIGN.LEFT,
    font_name: str = FONT_BODY,
) -> None:
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.05)
    cell.margin_bottom = Inches(0.05)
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


def set_cell_borders(cell, color_hex: str = "D0D7DE", sz: str = "6") -> None:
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
# SLIDE 1 — LIGHT-MODE DECK COVER
# =============================================================================
def build_slide_1_cover(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)

    # Clean left vertical accent bar
    add_rect(slide, Inches(0.0), Inches(0.0), Inches(0.20), Inches(4.6), fill_color=NAVY)
    add_rect(slide, Inches(0.0), Inches(4.6), Inches(0.20), Inches(2.9), fill_color=ACCENT_BLUE)

    # Kicker
    add_textbox(
        slide, Inches(0.95), Inches(1.20), Inches(11.4), Inches(0.32),
        text="OFFICE AI HACKATHON  |  PROJECT 01",
        font_name=FONT_BODY, font_size=12, bold=True, color=ACCENT_BLUE,
    )

    # Title
    add_textbox(
        slide, Inches(0.95), Inches(1.65), Inches(11.4), Inches(1.55),
        text="Actuarial Skill-Augmented\nRAG Assistant",
        font_name=FONT_TITLE, font_size=42, bold=True, color=NAVY,
    )

    # Subtitle
    add_textbox(
        slide, Inches(0.95), Inches(3.38), Inches(10.8), Inches(0.70),
        text="Governed, audit-ready AI for P&C pricing, reserving, reinsurance & valuation (v2.3)",
        font_name=FONT_BODY, font_size=17, color=DARK_GRAY,
    )

    add_hline(slide, Inches(0.95), Inches(4.42), Inches(11.4), color=NAVY, thickness_pt=1.5)

    # 3 Clean Light Callout Tiles
    cards = [
        ("16 P&C Actuarial Skills", "Pricing, reserving, cat PML, IFRS 17, ASOP 23 & comms"),
        ("4-Stage Hybrid Pipeline", "Lexical + Dense RRF fusion + Pre-Flight Router gate"),
        ("Human-Led Evaluation", "Zero-leak Blind Arena + 19/19 worked math CI checks"),
    ]
    gap = Inches(0.28)
    card_w = (Inches(11.4) - gap * 2) / 3
    for idx, (head, desc) in enumerate(cards):
        cx = Inches(0.95) + idx * (card_w + gap)
        add_rect(slide, cx, Inches(4.78), card_w, Inches(1.22), fill_color=BG_GRAY, border_color=LINE_GRAY, border_pt=0.75)
        add_rect(slide, cx, Inches(4.78), card_w, Inches(0.06), fill_color=NAVY)
        add_textbox(
            slide, cx + Inches(0.16), Inches(4.94), card_w - Inches(0.32), Inches(0.30),
            text=head, font_name=FONT_BODY, font_size=12, bold=True, color=NAVY,
        )
        add_textbox(
            slide, cx + Inches(0.16), Inches(5.28), card_w - Inches(0.32), Inches(0.60),
            text=desc, font_name=FONT_BODY, font_size=11, color=DARK_GRAY,
        )

    add_textbox(
        slide, Inches(0.95), Inches(6.65), Inches(8.0), Inches(0.30),
        text="satish-blip/AI_Hackathon  •  01-actuarial-skill-rag-assistant",
        font_name=FONT_BODY, font_size=10, color=MED_GRAY,
    )
    add_textbox(
        slide, Inches(9.2), Inches(6.65), Inches(3.15), Inches(0.30),
        text="December 2026", font_name=FONT_BODY, font_size=10,
        bold=True, color=NAVY, align=PP_ALIGN.RIGHT,
    )


# =============================================================================
# SLIDE 2 — THE PROBLEM WE ARE SOLVING
# =============================================================================
def build_slide_2_problem(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_action_title(
        slide,
        "Generic LLMs fail actuarial peer review due to silent assumptions, context dilution, and template hijacking",
        kicker="01 | The Problem We Are Solving",
    )

    pillars = [
        (
            "1. Black-Box Outputs",
            ACCENT_RED,
            TINT_RED,
            [
                ("Silent guesses:", "Invents trend, capping, or LDF assumptions without sign-off."),
                ("Un-auditable:", "Outputs hardcoded totals or unrequested code instead of live Excel formulas."),
            ],
        ),
        (
            "2. Context Dilution",
            ACCENT_ORANGE,
            TINT_ORANGE,
            [
                ("Prompt bloat:", "Stuffing 16 playbooks (~15k tokens) slows runs and dilutes attention."),
                ("No ownership:", "Monolithic prompts cannot be versioned or peer-reviewed by domain."),
            ],
        ),
        (
            "3. Template Hijacking",
            ACCENT_BLUE,
            TINT_BLUE,
            [
                ("Over-triggering:", "Naïve RAG forces workbook templates onto simple Q&A or onboarding."),
                ("Erodes trust:", "Actuaries abandon tools that ignore direct questions."),
            ],
        ),
    ]
    gap = Inches(0.26)
    col_w = (CW - gap * 2) / 3
    for i, (title, accent, tint, bullets) in enumerate(pillars):
        x = LM + i * (col_w + gap)
        add_rect(slide, x, Inches(1.34), col_w, Inches(2.22), fill_color=WHITE, border_color=LINE_GRAY, border_pt=0.75)
        add_rect(slide, x, Inches(1.34), col_w, Inches(0.07), fill_color=accent)
        add_rect(slide, x, Inches(1.41), col_w, Inches(0.38), fill_color=tint)
        add_textbox(
            slide, x + Inches(0.14), Inches(1.47), col_w - Inches(0.28), Inches(0.28),
            text=title, font_name=FONT_BODY, font_size=12.5, bold=True, color=NAVY,
        )
        add_bullets(
            slide, x + Inches(0.14), Inches(1.90), col_w - Inches(0.28), Inches(1.55),
            bullets, font_size=11.0, space_after=7.0,
        )

    # Compact 4-Column Comparison Table
    headers = ["Dimension", "Raw LLM", "Stuffed Prompt / Naïve RAG", "Target Actuarial Standard"]
    rows_data = [
        ["Formula Rigor", "Ad-hoc; silent assumptions", "Diluted or forced templates", "Live Excel formulas + PASS/FAIL checks"],
        ["Prompt Focus", "Short, but high rework", "~15k tok or noisy retrieval", "1 matched skill + Stage-1 gate"],
        ["Q&A / Onboarding", "Concise, lacks P&C depth", "Hijacked by build templates", "Router isolates Q&A & onboarding"],
        ["Governance", "No versioned ownership", "No automated math checks", "YAML owners + 19/19 math CI gates"],
    ]
    tbl_shape = slide.shapes.add_table(5, 4, int(LM), int(Inches(3.84)), int(CW), int(Inches(2.24)))
    tbl = tbl_shape.table
    for idx, w in enumerate([Inches(2.15), Inches(2.85), Inches(3.25), Inches(3.783)]):
        tbl.columns[idx].width = w

    for c, h in enumerate(headers):
        fill = ACCENT_GREEN if c == 3 else NAVY
        style_table_cell(tbl.cell(0, c), h, font_size=10.5, bold=True, color=WHITE, fill_color=fill)
        set_cell_borders(tbl.cell(0, c), "051C2C", "6")

    for r_idx, row_vals in enumerate(rows_data, start=1):
        bg = WHITE if r_idx % 2 == 1 else ROW_ALT
        for c, val in enumerate(row_vals):
            cell_bg = TINT_GREEN if c == 3 else bg
            style_table_cell(
                tbl.cell(r_idx, c), val, font_size=10.2,
                bold=(c in (0, 3)), color=NAVY if c in (0, 3) else DARK_GRAY, fill_color=cell_bg,
            )
            set_cell_borders(tbl.cell(r_idx, c), "D0D7DE", "4")

    add_takeaway_bar(
        slide,
        "Goal:",
        "Enforce P&C actuarial governance automatically on build tasks — while staying concise and non-intrusive on Q&A and onboarding.",
    )
    add_footer(slide, "Source: Project 01 Architecture Analysis (TECHNICAL_ARCHITECTURE.md, SKILL_SCHEMA_SPEC.md v2.3)", 2, total)


# =============================================================================
# SLIDE 3 — SOLUTION & PROPOSED 4-STAGE PIPELINE
# =============================================================================
def build_slide_3_solution(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_action_title(
        slide,
        "A 4-stage Hybrid Skill-RAG and Pre-Flight Router delivers governed outputs without template hijacking",
        kicker="02 | Solution & Proposed Pipeline",
    )

    # Upper 4-Stage Visual Flow
    stages = [
        ("STAGE 0", "Offline Indexing", NAVY, "$0 • <70 ms", "Compiles 16 Markdown skills into a static JSON index with strict token caps."),
        ("STAGE 1", "Hybrid Retrieval", ACCENT_BLUE, "<2 ms + RRF", "Combines $0 Sparse Lexical + optional Dense Embeddings via k=60 RRF."),
        ("STAGE 2", "Pre-Flight Router", ACCENT_ORANGE, "~350 ms + Veto", "Fast LLM + deterministic regex guards separate builds from Q&A/onboarding."),
        ("STAGE 3", "2-Stage Execution", ACCENT_GREEN, "LLM + JS Files", "Confirms Stage-1 assumptions first, then builds formulas & .xlsx/.pptx/SVG."),
    ]
    arrow_w = Inches(0.28)
    arrow_gap = Inches(0.08)
    box_w = (CW - 3 * (arrow_w + 2 * arrow_gap)) / 4
    y_flow = Inches(1.36)
    h_flow = Inches(1.88)

    for i, (tag, name, accent, badge, desc) in enumerate(stages):
        x = LM + i * (box_w + arrow_w + 2 * arrow_gap)
        add_rect(slide, x, y_flow, box_w, h_flow, fill_color=WHITE, border_color=LINE_GRAY, border_pt=0.75)
        add_rect(slide, x, y_flow, box_w, Inches(0.34), fill_color=accent)
        add_textbox(
            slide, x + Inches(0.10), y_flow + Inches(0.05), box_w - Inches(0.20), Inches(0.24),
            text=f"{tag}  •  {badge}", font_name=FONT_BODY, font_size=9.2, bold=True, color=WHITE,
        )
        add_textbox(
            slide, x + Inches(0.12), y_flow + Inches(0.44), box_w - Inches(0.24), Inches(0.28),
            text=name, font_name=FONT_BODY, font_size=12.0, bold=True, color=NAVY,
        )
        add_textbox(
            slide, x + Inches(0.12), y_flow + Inches(0.78), box_w - Inches(0.24), Inches(1.00),
            text=desc, font_name=FONT_BODY, font_size=10.5, color=DARK_GRAY,
        )
        if i < 3:
            add_arrow(slide, x + box_w + arrow_gap, y_flow + Inches(0.78), arrow_w, Inches(0.30), color=MED_GRAY)

    # Lower Split: 3-Lane Router (Left) & 16-Skill Domains (Right)
    left_w = Inches(5.80)
    right_x = LM + left_w + Inches(0.30)
    right_w = CW - left_w - Inches(0.30)

    add_textbox(
        slide, LM, Inches(3.46), left_w, Inches(0.28),
        text="3-Lane Anti-Hijacking Router",
        font_name=FONT_BODY, font_size=12.5, bold=True, color=NAVY, margin_lr=0.0,
    )
    lanes = [
        ("ENFORCE_SKILL", ACCENT_GREEN, TINT_GREEN, "Explicit build/extract -> Stage-1 intake gate -> Stage-2 formulas & checks."),
        ("REFERENCE_ONLY", ACCENT_BLUE, TINT_BLUE, "Onboarding/sign-off -> Borrows domain concepts; suppresses build templates."),
        ("NO_SKILL_NEEDED", ACCENT_ORANGE, TINT_ORANGE, "Pure theory/formula Q&A -> Direct single-turn actuarial answer."),
    ]
    for idx, (label, accent, tint, desc) in enumerate(lanes):
        ly = Inches(3.82) + idx * Inches(0.78)
        add_rect(slide, LM, ly, left_w, Inches(0.68), fill_color=tint, border_color=accent, border_pt=0.75)
        add_rect(slide, LM, ly, Inches(0.10), Inches(0.68), fill_color=accent)
        add_textbox(
            slide, LM + Inches(0.18), ly + Inches(0.06), left_w - Inches(0.26), Inches(0.22),
            text=label, font_name=FONT_MONO, font_size=10.0, bold=True, color=NAVY,
        )
        add_textbox(
            slide, LM + Inches(0.18), ly + Inches(0.30), left_w - Inches(0.26), Inches(0.34),
            text=desc, font_name=FONT_BODY, font_size=10.0, color=DARK_GRAY,
        )

    add_textbox(
        slide, right_x, Inches(3.46), right_w, Inches(0.28),
        text="16 Governed P&C Skills (v2.3)",
        font_name=FONT_BODY, font_size=12.5, bold=True, color=NAVY, margin_lr=0.0,
    )
    clusters = [
        ("Pricing, Raters & GLMs (5)", "Account Excel • Web Tool • Rater Audit • Rate Indication • GLM"),
        ("Reserving, Cat & IFRS 17 (3)", "Loss Triangles & IBNR • Nat Cat PML • IFRS 17 LRC/LIC & RA"),
        ("Slips, Loss Runs & Data (3)", "Policy Slip Tower • Loss Run Tie-Out • ASOP 23 Data Audit"),
        ("Treaty, AvE & Advisory (5)", "Executive PPT • Domain Q&A • XoL Treaty • RARC/AvE • Non-Tech Comms"),
    ]
    for idx, (chead, cbody) in enumerate(clusters):
        cy = Inches(3.82) + idx * Inches(0.58)
        add_rect(slide, right_x, cy, right_w, Inches(0.52), fill_color=WHITE, border_color=LINE_GRAY, border_pt=0.75)
        add_rect(slide, right_x, cy, Inches(0.08), Inches(0.52), fill_color=NAVY)
        add_textbox(
            slide, right_x + Inches(0.16), cy + Inches(0.04), right_w - Inches(0.22), Inches(0.20),
            text=chead, font_name=FONT_BODY, font_size=10.0, bold=True, color=NAVY,
        )
        add_textbox(
            slide, right_x + Inches(0.16), cy + Inches(0.25), right_w - Inches(0.22), Inches(0.24),
            text=cbody, font_name=FONT_BODY, font_size=9.5, color=DARK_GRAY,
        )

    add_takeaway_bar(
        slide,
        "Zero-Backend Studio:",
        "Runs identically in Python and single-file browser HTML (8 LLM providers, keys isolated in browser sessionStorage).",
    )
    add_footer(slide, "Source: pre-work/app/rag_engine.py, pre-work/app/ingest.py, pre-work/SKILL_SCHEMA_SPEC.md (v2.3)", 3, total)


# =============================================================================
# SLIDE 4 — BLIND TEST OUTPUTS (HIGHLIGHTED PLACEHOLDERS) & RECOMMENDATION
# =============================================================================
def build_slide_4_blind_results(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_action_title(
        slide,
        "Blind human actuary test results [TO BE UPDATED] and recommended rollout path",
        kicker="03 | Blind Test Outputs & Recommendation",
    )

    left_w = Inches(6.55)
    right_x = LM + left_w + Inches(0.30)
    right_w = CW - left_w - Inches(0.30)

    # Highlighted Banner for User-Editable Blind Test Section
    add_rect(slide, LM, Inches(1.30), left_w, Inches(0.34), fill_color=PLACEHOLDER_BG, border_color=PLACEHOLDER_BORDER, border_pt=1.0)
    add_textbox(
        slide, LM + Inches(0.12), Inches(1.34), left_w - Inches(0.24), Inches(0.26),
        text="BLIND HUMAN TEST OUTPUTS  •  [USER UPDATE REQUIRED AFTER PILOT]",
        font_name=FONT_BODY, font_size=10.0, bold=True, color=ACCENT_ORANGE,
    )

    # 3 Highlighted Placeholder KPI Tiles (Zero Assumed Numbers)
    kpis = [
        ("[ XX / N ]", "Skill-RAG Blind Wins"),
        ("[ XX% / XX% ]", "Win Rate: RAG vs Raw"),
        ("[ X / X ]", "Ties / Both Weak"),
    ]
    kgap = Inches(0.14)
    kw = (left_w - 2 * kgap) / 3
    for i, (val, lbl) in enumerate(kpis):
        kx = LM + i * (kw + kgap)
        add_rect(slide, kx, Inches(1.76), kw, Inches(0.92), fill_color=PLACEHOLDER_BG, border_color=PLACEHOLDER_BORDER, border_pt=1.25)
        add_textbox(
            slide, kx + Inches(0.06), Inches(1.86), kw - Inches(0.12), Inches(0.38),
            text=val, font_name=FONT_TITLE, font_size=15.5, bold=True, color=ACCENT_ORANGE, align=PP_ALIGN.CENTER,
        )
        add_textbox(
            slide, kx + Inches(0.06), Inches(2.28), kw - Inches(0.12), Inches(0.32),
            text=lbl, font_name=FONT_BODY, font_size=9.5, bold=True, color=NAVY, align=PP_ALIGN.CENTER,
        )

    # Highlighted Editable Placeholder Table
    tbl_shape = slide.shapes.add_table(5, 5, int(LM), int(Inches(2.84)), int(left_w), int(Inches(2.70)))
    tbl = tbl_shape.table
    for ci, w in enumerate([Inches(1.50), Inches(1.05), Inches(1.25), Inches(1.10), Inches(1.65)]):
        tbl.columns[ci].width = w

    for ci, h in enumerate(["Cohort", "Queries (n)", "RAG Wins", "Raw Wins", "Ties / Notes"]):
        style_table_cell(tbl.cell(0, ci), h, font_size=10.0, bold=True, color=WHITE, fill_color=NAVY, align=PP_ALIGN.CENTER if ci > 0 else PP_ALIGN.LEFT)
        set_cell_borders(tbl.cell(0, ci), "051C2C", "6")

    cohorts = ["Analyst", "Mid-Level", "Senior", "Total / Overall"]
    for ri, coh in enumerate(cohorts, start=1):
        is_tot = (ri == 4)
        style_table_cell(tbl.cell(ri, 0), coh, font_size=10.0, bold=is_tot, color=NAVY, fill_color=BG_GRAY if is_tot else WHITE)
        set_cell_borders(tbl.cell(ri, 0), "D46A00", "6")
        for ci in range(1, 5):
            style_table_cell(
                tbl.cell(ri, ci), "[TBD]", font_size=10.0, bold=True,
                color=ACCENT_ORANGE, fill_color=PLACEHOLDER_BG, align=PP_ALIGN.CENTER,
            )
            set_cell_borders(tbl.cell(ri, ci), "D46A00", "6")

    add_textbox(
        slide, LM, Inches(5.64), left_w, Inches(0.50),
        text="How to update: Run queries in Zero-Leak Blind Arena -> Human Database -> Export Excel (.xlsx) and paste final counts above.",
        font_name=FONT_BODY, font_size=9.5, italic=True, color=MED_GRAY, margin_lr=0.0,
    )

    # Right Top: Already Verified Deterministic CI Gates (100% Real Data)
    add_rect(slide, right_x, Inches(1.30), right_w, Inches(1.32), fill_color=TINT_GREEN, border_color=ACCENT_GREEN, border_pt=0.75)
    add_rect(slide, right_x, Inches(1.30), right_w, Inches(0.06), fill_color=ACCENT_GREEN)
    add_textbox(
        slide, right_x + Inches(0.14), Inches(1.40), right_w - Inches(0.28), Inches(0.26),
        text="Already Verified ($0 Automated CI Gates)",
        font_name=FONT_BODY, font_size=11.5, bold=True, color=NAVY,
    )
    add_bullets(
        slide, right_x + Inches(0.12), Inches(1.70), right_w - Inches(0.24), Inches(0.86),
        [
            ("Routing:", "77/77 disambiguations & 25/25 router gates (100%)."),
            ("Math & Hygiene:", "16/16 schemas within cap; 19/19 worked math checks."),
        ],
        font_size=10.2, space_after=4.0,
    )

    # Right Middle: Highlighted Placeholder for Qualitative Actuary Feedback
    add_rect(slide, right_x, Inches(2.76), right_w, Inches(1.34), fill_color=PLACEHOLDER_BG, border_color=PLACEHOLDER_BORDER, border_pt=1.25)
    add_textbox(
        slide, right_x + Inches(0.14), Inches(2.84), right_w - Inches(0.28), Inches(0.26),
        text="Key Qualitative Findings  [UPDATE]",
        font_name=FONT_BODY, font_size=11.5, bold=True, color=ACCENT_ORANGE,
    )
    add_bullets(
        slide, right_x + Inches(0.12), Inches(3.14), right_w - Inches(0.24), Inches(0.88),
        [
            ("[TBD — Strengths]:", "Add top areas where actuaries preferred Skill-RAG."),
            ("[TBD — Gaps]:", "Add edge cases or skills needing refinement."),
        ],
        font_size=10.2, space_after=4.0, lead_color=ACCENT_ORANGE,
    )

    # Right Bottom: 3-Step Recommendation
    add_rect(slide, right_x, Inches(4.24), right_w, Inches(1.92), fill_color=TINT_BLUE, border_color=NAVY, border_pt=0.75)
    add_rect(slide, right_x, Inches(4.24), right_w, Inches(0.06), fill_color=NAVY)
    add_textbox(
        slide, right_x + Inches(0.14), Inches(4.34), right_w - Inches(0.28), Inches(0.26),
        text="Recommended Next Steps",
        font_name=FONT_BODY, font_size=11.5, bold=True, color=NAVY,
    )
    add_bullets(
        slide, right_x + Inches(0.12), Inches(4.64), right_w - Inches(0.24), Inches(1.44),
        [
            ("1. Complete Blind Pilot:", "Score live queries in Zero-Leak Studio Arena."),
            ("2. Assign Skill Owners:", "Populate YAML owner & review dates (16 skills)."),
            ("3. Roll Out Studio:", "Adopt zero-backend Studio with Stage-1 sign-off."),
        ],
        font_size=10.4, space_after=5.0, bullet_char="",
    )

    add_takeaway_bar(
        slide,
        "Decision Ask:",
        "Complete blind human-actuary testing, populate the highlighted metrics above, and confirm go-live skill owners.",
    )
    add_footer(slide, "Source: Zero-Leak Blind Arena (Human Database export pending) & verify_skills_and_tokens.py (v2.3)", 4, total)


# =============================================================================
# SLIDE 5 — LIGHT-MODE APPENDIX DIVIDER
# =============================================================================
def build_slide_5_appendix_divider(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)

    add_rect(slide, Inches(0.0), Inches(0.0), Inches(0.20), Inches(7.5), fill_color=NAVY)
    add_textbox(
        slide, Inches(0.95), Inches(0.85), Inches(11.4), Inches(0.30),
        text="TECHNICAL APPENDIX", font_name=FONT_BODY, font_size=12, bold=True, color=ACCENT_BLUE,
    )
    add_textbox(
        slide, Inches(0.95), Inches(1.22), Inches(11.4), Inches(0.75),
        text="Pipeline Architecture Deep-Dive",
        font_name=FONT_TITLE, font_size=34, bold=True, color=NAVY,
    )
    add_textbox(
        slide, Inches(0.95), Inches(2.00), Inches(11.2), Inches(0.45),
        text="Intuitive approach, mathematical formulation, implementation, and selection rationale for each stage",
        font_name=FONT_BODY, font_size=15, color=DARK_GRAY,
    )
    add_hline(slide, Inches(0.95), Inches(2.62), Inches(11.4), color=NAVY, thickness_pt=1.5)

    roadmap = [
        ("A1", "Stage 0 — 3-Block Skill Schema, Token Caps & Offline Indexing"),
        ("A2", "Stage 1A — Sparse Lexical Retrieval ($0 TF-IDF, Asymmetric Sim & Anchors)"),
        ("A3", "Stage 1B & 1C — Dense Semantic Embeddings & Hybrid RRF Fusion"),
        ("A4", "Stage 2 — Pre-Flight Skill-Need Router & Deterministic Regex Guards"),
        ("A5", "Stage 3 — Two-Stage Execution, Native Builders & Zero-Leak Blind Arena"),
        ("A6", "Complete 16-Skill Actuarial Registry (v2.3) & CI Verification Scorecard"),
    ]
    for idx, (code, label) in enumerate(roadmap):
        ry = Inches(2.96) + idx * Inches(0.64)
        add_rect(slide, Inches(0.95), ry, Inches(0.66), Inches(0.48), fill_color=NAVY)
        add_textbox(
            slide, Inches(0.95), ry + Inches(0.08), Inches(0.66), Inches(0.32),
            text=code, font_name=FONT_BODY, font_size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
        )
        add_rect(slide, Inches(1.74), ry, Inches(10.61), Inches(0.48), fill_color=BG_GRAY, border_color=LINE_GRAY, border_pt=0.75)
        add_textbox(
            slide, Inches(1.92), ry + Inches(0.09), Inches(10.2), Inches(0.32),
            text=label, font_name=FONT_BODY, font_size=12.5, bold=True, color=NAVY,
        )


# =============================================================================
# SHARED CONCISE 4-QUADRANT APPENDIX HELPER (A1–A5)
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

    gap_x = Inches(0.26)
    gap_y = Inches(0.20)
    qw = (CW - gap_x) / 2
    qh = Inches(2.32)
    y_top = Inches(1.30)
    y_bot = y_top + qh + gap_y

    quads = [
        (LM, y_top, "1. Intuitive Approach", ACCENT_BLUE, TINT_BLUE, intuitive),
        (LM + qw + gap_x, y_top, "2. Mathematical Approach", NAVY, BG_GRAY, math_lines),
        (LM, y_bot, "3. Implementation", ACCENT_GREEN, TINT_GREEN, implementation),
        (LM + qw + gap_x, y_bot, "4. Reasoning for Selection", ACCENT_ORANGE, TINT_ORANGE, reasoning),
    ]
    for qx, qy, qtitle, accent, tint, items in quads:
        add_rect(slide, qx, qy, qw, qh, fill_color=WHITE, border_color=LINE_GRAY, border_pt=0.75)
        add_rect(slide, qx, qy, qw, Inches(0.06), fill_color=accent)
        add_rect(slide, qx, qy + Inches(0.06), qw, Inches(0.34), fill_color=tint)
        add_textbox(
            slide, qx + Inches(0.14), qy + Inches(0.11), qw - Inches(0.28), Inches(0.24),
            text=qtitle, font_name=FONT_BODY, font_size=11.5, bold=True, color=NAVY,
        )
        add_bullets(
            slide, qx + Inches(0.12), qy + Inches(0.48), qw - Inches(0.24), qh - Inches(0.54),
            items, font_size=10.5, space_after=6.0,
        )

    add_takeaway_bar(slide, takeaway_lead, takeaway_text)
    add_footer(slide, source_text, slide_num, total)


# =============================================================================
# SLIDE 11 — APPENDIX A6: 16-SKILL REGISTRY & VERIFICATION SCORECARD
# =============================================================================
def build_slide_11_registry(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_action_title(
        slide,
        "All 16 v2.3 actuarial skills pass schema, budget, routing, and worked-example math gates",
        kicker="Appendix A6 | 16-Skill Registry & Verification Scorecard",
    )

    left_skills = [
        ("01", "Account Excel Pricing", "On-level exp, trend, cap + ILF, (1-V-Q)", "879"),
        ("02", "Executive PPT Planner", "Pyramid storyline, zero-plug waterfalls", "809"),
        ("03", "Governed Web Tool", "MLE/MoM, Hill SE, S(x)=p_u(u/x)^a", "872"),
        ("04", "Policy Slip & Tower", "Peril deductibles, continuity, ROL", "867"),
        ("05", "Loss Run Extractor", "Carrier tie-out, Ex-CWOP, SUMIFS", "751"),
        ("06", "Excel Rater Lineage", "Quote chain, magic flags, elasticity", "665"),
        ("07", "P&C Domain Q&A", "BF/CL, Bühlmann-Straub v-hat/a-hat", "609"),
        ("08", "Loss Triangles & IBNR", "INDEX LDFs, CL / BF / Cape Cod", "1060"),
    ]
    right_skills = [
        ("09", "Portfolio Rate Indication", "CRLF, W&M R_comp, Var Perm & PLR", "1069"),
        ("10", "Reinsurance XoL Treaty", "Leveraged burn (+65%), ILF, reinst ROL", "1093"),
        ("11", "GLM & Retention Opt", "Log-link, Double-Lift, OB, logit margin", "1046"),
        ("12", "Portfolio RARC & AvE", "Lloyd's RARC, centered mix-shift, AvE", "1093"),
        ("13", "Nat Cat OEP/AEP PML", "10k YLT, TVaR sub-additivity, Net Loss", "1097"),
        ("14", "IFRS 17 PAA/GMM Val", "LRC, onerous LC, BEL, Lognormal RA", "851"),
        ("15", "ASOP 23 Data Audit", "Day-count earned exp, orphan & GL", "1023"),
        ("16", "Non-Tech Stakeholder", "Headline-first, jargon table, after-tax", "955"),
    ]

    gap = Inches(0.24)
    tw = (CW - gap) / 2

    for col_idx, data in enumerate((left_skills, right_skills)):
        tx = LM + col_idx * (tw + gap)
        tshape = slide.shapes.add_table(9, 4, int(tx), int(Inches(1.30)), int(tw), int(Inches(3.96)))
        tbl = tshape.table
        for ci, w in enumerate([Inches(0.42), Inches(1.78), Inches(2.96), Inches(0.736)]):
            tbl.columns[ci].width = w
        for ci, hdr in enumerate(["#", "Skill Name", "Core Encoded Math", "Tokens"]):
            style_table_cell(tbl.cell(0, ci), hdr, font_size=9.5, bold=True, color=WHITE, fill_color=NAVY)
            set_cell_borders(tbl.cell(0, ci), "051C2C", "6")
        for ri, (num, name, math_s, tok) in enumerate(data, start=1):
            bg = WHITE if ri % 2 == 1 else ROW_ALT
            style_table_cell(tbl.cell(ri, 0), num, font_size=9.0, bold=True, color=NAVY, fill_color=bg, align=PP_ALIGN.CENTER)
            style_table_cell(tbl.cell(ri, 1), name, font_size=9.0, bold=True, color=NAVY, fill_color=bg)
            style_table_cell(tbl.cell(ri, 2), math_s, font_size=8.8, color=DARK_GRAY, fill_color=bg)
            style_table_cell(tbl.cell(ri, 3), tok, font_size=8.8, color=MED_GRAY, fill_color=bg, align=PP_ALIGN.RIGHT, font_name=FONT_MONO)
            for ci in range(4):
                set_cell_borders(tbl.cell(ri, ci), "D0D7DE", "4")

    # 5 Clean CI Verification Pills
    pills = [
        ("16 / 16", "Schemas & Caps Pass"),
        ("77 / 77", "Top-1 Disambiguation"),
        ("25 / 25", "Pre-Flight Router Gates"),
        ("5 / 5", "Hybrid RRF Unit Tests"),
        ("19 / 19", "Worked Math Checks"),
    ]
    pgap = Inches(0.16)
    pw = (CW - 4 * pgap) / 5
    for i, (big, sub) in enumerate(pills):
        px = LM + i * (pw + pgap)
        add_rect(slide, px, Inches(5.44), pw, Inches(0.72), fill_color=TINT_GREEN, border_color=ACCENT_GREEN, border_pt=0.75)
        add_textbox(
            slide, px + Inches(0.06), Inches(5.48), pw - Inches(0.12), Inches(0.32),
            text=big, font_name=FONT_TITLE, font_size=16, bold=True, color=ACCENT_GREEN, align=PP_ALIGN.CENTER,
        )
        add_textbox(
            slide, px + Inches(0.06), Inches(5.82), pw - Inches(0.12), Inches(0.28),
            text=sub, font_name=FONT_BODY, font_size=9.2, bold=True, color=NAVY, align=PP_ALIGN.CENTER,
        )

    add_takeaway_bar(
        slide,
        "Zero-Cost CI:",
        "Every PR runs verify_skills_and_tokens.py at $0 API cost — blocking formula, budget, or routing regressions before merge.",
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

    # Light-Mode Appendix Divider + 6 Concise Deep-Dive Slides
    build_slide_5_appendix_divider(prs)

    # Slide 6 — A1: Stage 0
    build_appendix_quadrant_slide(
        prs, 6, total,
        kicker="Appendix A1 | Stage 0: Skill Library & Offline Indexing",
        action_title="Stage 0 compiles 16 Markdown skills into a $0 static JSON index with strict token caps",
        intuitive=[
            ("One chapter at a time:", "Loads only the matched actuarial playbook instead of stuffing 16 manuals."),
            ("3-Block structure:", "YAML Header (routing) -> Stage 1 (intake gate) -> Stage 2 (formulas & checks)."),
        ],
        math_lines=[
            ("Smoothed IDF (N=16):", "IDF(t) = ln((1 + 16) / (1 + df(t))) + 1.0"),
            ("Token Estimator:", "tok(x) = max(round(1.33 * words), round(chars / 4.2))"),
            ("Hard Caps:", "YAML <= 440 | Stage 1 <= 320 | Stage 1+2 <= 1,100 tok."),
        ],
        implementation=[
            ("ingest.py:", "Builds app/index/skill_index.json offline in < 70 ms at $0 cost."),
            ("CI Verifier:", "Checks 16 schemas, no-code hygiene, budgets & 19 worked math examples."),
        ],
        reasoning=[
            ("Zero vector-DB ops:", "Static JSON avoids ChromaDB/Pinecone servers at 16–50 skills."),
            ("Git-native review:", "Actuaries review formula edits in PR diffs; runs offline in browsers."),
        ],
        takeaway_lead="Why Stage 0:",
        takeaway_text="Strict token caps and automated math checks turn actuarial standards into version-controlled software.",
        source_text="Source: pre-work/app/ingest.py, pre-work/SKILL_SCHEMA_SPEC.md, verify_skills_and_tokens.py",
    )

    # Slide 7 — A2: Stage 1A
    build_appendix_quadrant_slide(
        prs, 7, total,
        kicker="Appendix A2 | Stage 1A: Sparse Lexical Retrieval ($0 Tier)",
        action_title="Stage 1A achieves < 2 ms acronym precision via asymmetric TF-IDF, negative triggers, and anchors",
        intuitive=[
            ("Exact P&C terms:", "Matches specialist acronyms (IBNR, CRLF, XoL, RARC, IFRS 17, ASOP 23)."),
            ("Contrastive guardrails:", "Negative triggers prevent look-alike collisions (e.g., generic 'Excel')."),
        ],
        math_lines=[
            ("Asymmetric Sim:", "asym(q, d) = (q . d) / (||q||_2 * ||d||_2^0.55)  [damped doc norm]."),
            ("Contrastive Score:", "S_lex = clip((asym_pos - 0.30*asym_neg)*0.72 + AnchorBoost, 0, 0.98)."),
            ("Anchor Boost:", "+0.38 to +0.54 on domain anchors (+0.36 for pure theory Q&A)."),
        ],
        implementation=[
            ("Dual Parity:", "Identical logic in rag_engine.py (Python) and build_standalone.py (JS)."),
            ("Speed & Cost:", "< 2 ms latency, $0 API cost, 100% deterministic & air-gap safe."),
        ],
        reasoning=[
            ("Fixes short queries:", "0.55 norm damping stops 8-word prompts losing to long headers."),
            ("Blocks collisions:", "Negative triggers + anchors separate overlapping Excel/loss workflows."),
        ],
        takeaway_lead="Why Stage 1A:",
        takeaway_text="Delivers 77/77 (100%) Top-1 skill disambiguation at $0 cost before any LLM or embedding call.",
        source_text="Source: pre-work/app/rag_engine.py, pre-work/docs/TECHNICAL_ARCHITECTURE.md Sec 4",
    )

    # Slide 8 — A3: Stage 1B & 1C
    build_appendix_quadrant_slide(
        prs, 8, total,
        kicker="Appendix A3 | Stage 1B & 1C: Dense Embeddings & Hybrid RRF",
        action_title="Stage 1B/1C rescues zero-keyword paraphrases with calibrated cosine, k=60 RRF, and a 0.32 floor",
        intuitive=[
            ("Paraphrase rescue:", "Embeddings match meaning even when users share zero keywords with a skill."),
            ("Floor & dominance:", "Weak scores (< 0.32) fall back to Q&A unless #1 beats #2 by >= 1.75x."),
        ],
        math_lines=[
            ("Calibrated Cosine:", "S_sem = clip((cos(q, d) - 0.35) / 0.55, 0.0, 0.98)."),
            ("Weighted RRF (k=60):", "RRF_norm = min(1, 61 * [0.45/(60+r_lex) + 0.55/(60+r_sem)])."),
            ("Hybrid Fusion:", "S_hybrid = min(0.98, 0.40*S_lex + 0.40*S_sem + 0.20*RRF_norm)."),
        ],
        implementation=[
            ("Session Cache:", "Embeds 16 skills once; 1 query vector/run (8s timeout) across 5 APIs."),
            ("Auto-Fallback:", "Anthropic/Groq/DeepSeek auto-route via Lexical + All-16 Router."),
        ],
        reasoning=[
            ("Best of both:", "Lexical nails acronyms; dense embeddings rescue paraphrases."),
            ("Cross-model stability:", "k=60 RRF normalizes scale drift across Gemini, OpenAI & Mistral."),
        ],
        takeaway_lead="Why Stage 1B/1C:",
        takeaway_text="Balances acronym precision with semantic recall; verified 5/5 on synonym rescue and OOD rejection.",
        source_text="Source: pre-work/app/rag_engine.py (compute_hybrid_fusion), TECHNICAL_ARCHITECTURE.md Sec 5–6",
    )

    # Slide 9 — A4: Stage 2
    build_appendix_quadrant_slide(
        prs, 9, total,
        kicker="Appendix A4 | Stage 2: Pre-Flight Router & Safety Guards",
        action_title="Stage 2 pairs a fast Router LLM with deterministic regex vetoes to stop template hijacking",
        intuitive=[
            ("Triage before build:", "Separates build requests from onboarding/sign-off and pure theory Q&A."),
            ("Full trace in UI:", "Exposes exact router prompt, raw JSON verdict, and active regex flags."),
        ],
        math_lines=[
            ("1. LLM Verdict:", "Evaluates Top-3 (or All-16) Purpose + When NOT -> JSON decision."),
            ("2. Regex Veto:", "Overrides ENFORCE_SKILL if ONBOARD/THEORY matches without DELIVERABLE."),
            ("3. Safe Fallback:", "10s timeout or invalid JSON falls back to local deterministic rules."),
        ],
        implementation=[
            ("Fast Router:", "runPreFlightRouterLLM() — maxOutputTokens: 350, 10s timeout (~350 ms)."),
            ("Verified Gate:", "25/25 (100%) router-gate tests pass across all 3 lanes."),
        ],
        reasoning=[
            ("Beats LLM-only:", "Prevents fast models from over-triggering templates on exploratory asks."),
            ("Beats regex-only:", "Captures nuanced multi-clause intent while keeping a hard safety net."),
        ],
        takeaway_lead="Why Stage 2:",
        takeaway_text="Eliminates 'When Skills Harm' hijacking with 100% verified precision across 25 boundary tests.",
        source_text="Source: pre-work/app/rag_engine.py, pre-work/docs/TECHNICAL_ARCHITECTURE.md Sec 7",
    )

    # Slide 10 — A5: Stage 3
    build_appendix_quadrant_slide(
        prs, 10, total,
        kicker="Appendix A5 | Stage 3: Execution, Native Builders & Blind Arena",
        action_title="Stage 3 enforces assumption sign-off, client-side file builders, and zero-leak blind testing",
        intuitive=[
            ("Upfront sign-off:", "Confirms Stage-1 assumptions first (or flags defaults if asked to proceed)."),
            ("Zero-leak Arena:", "Hides lane colors, model, timing, and router badges until the actuary votes."),
        ],
        math_lines=[
            ("Output Budgets:", "2,800 tok chat (anti-truncation); 5,200 tok on-demand JSON build."),
            ("Blind Randomization:", "P(Skill-RAG = Slot A) = 0.50; locked until vote submission."),
            ("Orchestrator v1.2:", "No unrequested code + Proceed-with-defaults + Jurisdiction check."),
        ],
        implementation=[
            ("Browser Studio:", "Single-file standalone_studio.html; 8 providers; sessionStorage keys."),
            ("Pure-JS Builders:", "Generates real .xlsx (live formulas), .pptx & interactive SVG graphs."),
        ],
        reasoning=[
            ("Zero-backend:", "Removes server hosting and API-key liability for corporate IT approval."),
            ("Human-led KPI:", "Replaces biased LLM-as-a-Judge scores with auditable actuary votes."),
        ],
        takeaway_lead="Why Stage 3:",
        takeaway_text="Delivers peer-reviewable files client-side and gives teams an unbiased human-preference database.",
        source_text="Source: pre-work/prompts/00_common_orchestrator.md (v1.2), pre-work/app/build_standalone.py",
    )

    # Slide 11 — A6: 16-Skill Registry
    build_slide_11_registry(prs, total)

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"Generated {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")
    return OUT_PPTX


if __name__ == "__main__":
    build_deck()

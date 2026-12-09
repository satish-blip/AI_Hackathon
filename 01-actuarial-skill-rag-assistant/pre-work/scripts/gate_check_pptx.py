#!/usr/bin/env python3
"""Automated Mechanical QA Gate for McKinsey-Style PPTX Decks (gate_check_pptx.py).

Inspired by likaku/Mck-ppt-design-skill's mechanical gate_check.py:
programmatically validates OOXML integrity, anti-corruption (<p:style> absence),
canvas bounds, text-overflow estimates, sibling text-box overlaps, and typography.
Outputs machine-readable JSON with "passed": true/false.
"""

from __future__ import annotations

import json
import math
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List
from xml.etree import ElementTree as ET

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.5
ALLOWED_FONTS = {"Georgia", "Arial", "Courier New"}
EMU_PER_INCH = 914400.0


def emu_to_in(val: int) -> float:
    return float(val) / EMU_PER_INCH


def estimate_text_height_in(shape: Any) -> float:
    """Conservative height estimate (inches) for wrapped text inside a text frame."""
    tf = shape.text_frame
    w_in = max(0.25, emu_to_in(shape.width) - emu_to_in(tf.margin_left or 0) - emu_to_in(tf.margin_right or 0))
    total_h = emu_to_in(tf.margin_top or 0) + emu_to_in(tf.margin_bottom or 0)
    for para in tf.paragraphs:
        txt = para.text or ""
        # Determine largest font size in paragraph
        max_pt = 11.0
        for run in para.runs:
            if run.font.size is not None:
                max_pt = max(max_pt, run.font.size.pt)
        if para.font.size is not None:
            max_pt = max(max_pt, para.font.size.pt)
        # Conservative average glyph width in inches (~0.52 * pt / 72 for proportional fonts)
        char_w_in = (max_pt * 0.50) / 72.0
        chars_per_line = max(1, int(w_in / max(0.02, char_w_in)))
        if not txt.strip():
            lines = 1
        else:
            lines = 0
            for seg in txt.split("\n"):
                lines += max(1, math.ceil(len(seg) / chars_per_line))
        line_h_in = (max_pt * 1.24) / 72.0
        sp_before = (para.space_before.pt / 72.0) if para.space_before else 0.0
        sp_after = (para.space_after.pt / 72.0) if para.space_after else 0.0
        total_h += lines * line_h_in + sp_before + sp_after
    return total_h


def rect_intersection_area(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    x1 = max(a[0], b[0])
    y1 = max(a[1], b[1])
    x2 = min(a[2], b[2])
    y2 = min(a[3], b[3])
    if x2 <= x1 or y2 <= y1:
        return 0.0
    return (x2 - x1) * (y2 - y1)


def run_gate_check(pptx_path: Path) -> Dict[str, Any]:
    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []

    if not pptx_path.exists():
        return {"passed": False, "errors": [{"category": "file_missing", "detail": str(pptx_path)}], "warnings": []}

    # 1. Valid ZIP & zero <p:style> corruption check
    p_style_hits = 0
    try:
        with zipfile.ZipFile(pptx_path, "r") as zf:
            bad = zf.testzip()
            if bad is not None:
                errors.append({"category": "corrupt_zip", "detail": f"Corrupt member: {bad}"})
            for name in zf.namelist():
                if name.startswith("ppt/slides/slide") and name.endswith(".xml"):
                    xml_bytes = zf.read(name)
                    root = ET.fromstring(xml_bytes)
                    for elem in root.iter():
                        if elem.tag.endswith("}style"):
                            p_style_hits += 1
    except Exception as exc:
        return {"passed": False, "errors": [{"category": "zip_error", "detail": str(exc)}], "warnings": []}

    if p_style_hits > 0:
        errors.append({"category": "p_style_corruption", "detail": f"Found {p_style_hits} <p:style> elements in slide XMLs"})

    # 2. Load with python-pptx and inspect every slide
    prs = Presentation(str(pptx_path))
    slide_count = len(prs.slides)

    for idx, slide in enumerate(prs.slides, start=1):
        text_boxes: List[tuple[str, tuple[float, float, float, float]]] = []
        has_footer = False

        for sh in slide.shapes:
            left = emu_to_in(sh.left)
            top = emu_to_in(sh.top)
            w = emu_to_in(sh.width)
            h = emu_to_in(sh.height)
            right = left + w
            bottom = top + h

            # Canvas bounds check
            if left < -0.02 or top < -0.02 or right > SLIDE_W_IN + 0.02 or bottom > SLIDE_H_IN + 0.02:
                errors.append({
                    "slide": idx,
                    "category": "out_of_bounds",
                    "shape": sh.name,
                    "detail": f"box=({left:.2f}, {top:.2f}, {right:.2f}, {bottom:.2f})",
                })

            if sh.has_text_frame:
                txt = (sh.text_frame.text or "").strip()
                if top >= 6.95 and txt:
                    has_footer = True

                # Font allowlist check
                for para in sh.text_frame.paragraphs:
                    for run in para.runs:
                        fname = run.font.name
                        if fname and fname not in ALLOWED_FONTS:
                            errors.append({
                                "slide": idx,
                                "category": "font_violation",
                                "shape": sh.name,
                                "detail": f"Disallowed font '{fname}'",
                            })

                # Overflow check for non-empty text boxes
                if txt and sh.shape_type == MSO_SHAPE_TYPE.TEXT_BOX:
                    est_h = estimate_text_height_in(sh)
                    if est_h > h * 1.15 and (est_h - h) > 0.14:
                        errors.append({
                            "slide": idx,
                            "category": "text_overflow",
                            "shape": sh.name,
                            "detail": f"est_h={est_h:.2f}in > box_h={h:.2f}in | preview='{txt[:45]}'",
                        })
                    text_boxes.append((sh.name + ":" + txt[:24], (left, top, right, bottom)))

            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        for para in cell.text_frame.paragraphs:
                            for run in para.runs:
                                if run.font.name and run.font.name not in ALLOWED_FONTS:
                                    errors.append({
                                        "slide": idx,
                                        "category": "font_violation",
                                        "shape": sh.name,
                                        "detail": f"Disallowed table font '{run.font.name}'",
                                    })

        # Sibling text-box overlap check
        for i in range(len(text_boxes)):
            for j in range(i + 1, len(text_boxes)):
                area = rect_intersection_area(text_boxes[i][1], text_boxes[j][1])
                if area > 0.06:
                    errors.append({
                        "slide": idx,
                        "category": "textbox_overlap",
                        "detail": f"Overlap {area:.2f} sq in between '{text_boxes[i][0]}' and '{text_boxes[j][0]}'",
                    })

        # Content slides (exclude cover=1 and divider=5) must have footer
        if idx not in (1, 5) and not has_footer:
            warnings.append({"slide": idx, "category": "missing_footer", "detail": "No footer text found below y=6.95in"})

    return {
        "passed": len(errors) == 0,
        "pptx": str(pptx_path),
        "slide_count": slide_count,
        "p_style_elements": p_style_hits,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 gate_check_pptx.py <path/to/deck.pptx>", file=sys.stderr)
        return 2
    result = run_gate_check(Path(sys.argv[1]))
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

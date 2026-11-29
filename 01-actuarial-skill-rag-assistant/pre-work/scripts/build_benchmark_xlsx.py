#!/usr/bin/env python3
"""Pure-stdlib OOXML Excel (.xlsx) builder for the 15-Query Pricing Actuary Benchmark.

Generates benchmark/RAG_vs_Raw_Benchmark.xlsx with:
  - 01_Benchmark_Comparison : Query Level | Query | Without RAG (Amber) | With RAG (Teal)
                              + Router Decision, Matched Skill, Scores, Winner & Notes
  - 02_Executive_Scorecard  : 100% live Excel COUNTIF / COUNTIFS / AVERAGEIF scorecard
                              by Actuary Level (Analyst, Mid-Level, Senior) & Router Mode
  - 03_Methodology_&_Audit  : Evaluation rubric, color standard, and reproducibility guide
"""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Union
from xml.sax.saxutils import escape

PREWORK_DIR = Path(__file__).resolve().parent.parent
BENCH_DIR = PREWORK_DIR / "benchmark"
JSON_PATH = BENCH_DIR / "benchmark_results.json"
XLSX_PATH = BENCH_DIR / "RAG_vs_Raw_Benchmark.xlsx"


def clean_xml_text(val: object) -> str:
    s = str(val if val is not None else "")
    s = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", "", s)
    return escape(s, {'"': "&quot;"})


def col_letter(idx1: int) -> str:
    out = ""
    n = idx1
    while n > 0:
        n, rem = divmod(n - 1, 26)
        out = chr(65 + rem) + out
    return out


CellSpec = Dict[str, Union[str, float, int, None]]


def build_worksheet_xml(
    rows: List[Dict[str, object]],
    col_widths: List[float],
    freeze_header: bool = True,
    autofilter_ref: Optional[str] = None,
) -> str:
    cols_xml = "".join(
        f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>'
        for i, w in enumerate(col_widths, start=1)
    )
    views_xml = ""
    if freeze_header:
        views_xml = (
            "<sheetViews><sheetView workbookViewId=\"0\">"
            "<pane ySplit=\"1\" topLeftCell=\"A2\" activePane=\"bottomLeft\" state=\"frozen\"/>"
            "</sheetView></sheetViews>"
        )

    row_xml_parts: List[str] = []
    for r_idx, row in enumerate(rows, start=1):
        ht = row.get("height")
        ht_attr = f' ht="{ht}" customHeight="1"' if ht else ""
        cells: List[CellSpec] = row["cells"]  # type: ignore[assignment]
        c_parts: List[str] = []
        for c_idx, cell in enumerate(cells, start=1):
            ref = f"{col_letter(c_idx)}{r_idx}"
            style = int(cell.get("style", 0) or 0)
            s_attr = f' s="{style}"' if style else ""
            formula = cell.get("formula")
            val = cell.get("value")
            if formula:
                c_parts.append(f"<c r=\"{ref}\"{s_attr}><f>{clean_xml_text(formula)}</f></c>")
            elif isinstance(val, (int, float)) and not isinstance(val, bool):
                c_parts.append(f"<c r=\"{ref}\"{s_attr}><v>{val}</v></c>")
            else:
                c_parts.append(
                    f'<c r="{ref}" t="inlineStr"{s_attr}><is><t xml:space="preserve">{clean_xml_text(val)}</t></is></c>'
                )
        row_xml_parts.append(f"<row r=\"{r_idx}\"{ht_attr}>{''.join(c_parts)}</row>")

    af_xml = f'<autoFilter ref="{autofilter_ref}"/>' if autofilter_ref else ""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f"{views_xml}"
        f"<cols>{cols_xml}</cols>"
        f"<sheetData>{''.join(row_xml_parts)}</sheetData>"
        f"{af_xml}"
        "</worksheet>"
    )


def build_styles_xml() -> str:
    """Styles index:
    0: Default
    1: Navy Table Header (Bold White on #104E8B, wrapped)
    2: Raw Prompt Amber Cell (#FFF7ED fill, wrapped top)
    3: With Skill-RAG Teal Cell (#ECFDF5 fill, wrapped top)
    4: Standard Wrapped Cell (White fill, thin border, top-aligned)
    5: Bold Section Subheader (#F1F5F9 fill, Bold Navy)
    6: Amber Numeric Score (0.00 format on #FFF7ED)
    7: Teal Numeric Score (0.00 format on #ECFDF5)
    8: Winner Highlight Teal Bold (#D1FAE5 fill, Bold #065F46)
    9: Winner Highlight Amber Bold (#FFEDD5 fill, Bold #9A3412)
    """
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <numFmts count="1">
    <numFmt numFmtId="165" formatCode="0.00"/>
  </numFmts>
  <fonts count="5">
    <font><sz val="10"/><color rgb="FF0F233C"/><name val="Calibri"/></font>
    <font><b/><sz val="10.5"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
    <font><b/><sz val="10.5"/><color rgb="FF0F233C"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF065F46"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF9A3412"/><name val="Calibri"/></font>
  </fonts>
  <fills count="8">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF104E8B"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFFF7ED"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFECFDF5"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF1F5F9"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFD1FAE5"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFFEDD5"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFCBD5E1"/></left>
      <right style="thin"><color rgb="FFCBD5E1"/></right>
      <top style="thin"><color rgb="FFCBD5E1"/></top>
      <bottom style="thin"><color rgb="FFCBD5E1"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>
  </cellStyleXfs>
  <cellXfs count="10">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="4" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="2" fillId="5" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
    <xf numFmtId="165" fontId="0" fillId="3" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="top"/></xf>
    <xf numFmtId="165" fontId="0" fillId="4" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="top"/></xf>
    <xf numFmtId="0" fontId="3" fillId="6" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="top" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="4" fillId="7" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="top" wrapText="1"/></xf>
  </cellXfs>
</styleSheet>"""


def generate_xlsx_from_results(results_data: Dict[str, object], out_path: Path = XLSX_PATH) -> Path:
    items: List[Dict[str, object]] = results_data["items"]  # type: ignore[assignment]
    n_rows = len(items)
    last_row = n_rows + 1

    # Sheet 1: 01_Benchmark_Comparison (Exact requested columns first!)
    s1_rows: List[Dict[str, object]] = [
        {
            "height": 30,
            "cells": [
                {"value": "Query Level", "style": 1},
                {"value": "Query", "style": 1},
                {"value": "Without RAG", "style": 1},
                {"value": "With RAG", "style": 1},
                {"value": "Router Decision", "style": 1},
                {"value": "Matched Skill", "style": 1},
                {"value": "Raw Score (1-5)", "style": 1},
                {"value": "With-RAG Score (1-5)", "style": 1},
                {"value": "Better Approach (Winner)", "style": 1},
                {"value": "Actuarial Evaluation Notes", "style": 1},
            ],
        }
    ]

    for item in items:
        winner = str(item.get("winner", "Pending Live Run"))
        win_style = 8 if winner == "With Skill-RAG" else (9 if winner == "Without RAG" else 4)
        raw_sc = item.get("raw_score")
        rag_sc = item.get("rag_score")
        s1_rows.append(
            {
                "height": 115,
                "cells": [
                    {"value": item["level"], "style": 5},
                    {"value": item["query"], "style": 4},
                    {"value": item.get("without_rag") or "(Pending live Gemini execution — run scripts/run_benchmark.py with GEMINI_API_KEY)", "style": 2},
                    {"value": item.get("with_rag") or "(Pending live Gemini execution — run scripts/run_benchmark.py with GEMINI_API_KEY)", "style": 3},
                    {"value": item["router_decision"], "style": 4},
                    {"value": item["matched_skill"], "style": 4},
                    {"value": float(raw_sc) if isinstance(raw_sc, (int, float)) else "", "style": 6 if isinstance(raw_sc, (int, float)) else 4},
                    {"value": float(rag_sc) if isinstance(rag_sc, (int, float)) else "", "style": 7 if isinstance(rag_sc, (int, float)) else 4},
                    {"value": winner, "style": win_style},
                    {"value": item.get("evaluation_notes", ""), "style": 4},
                ],
            }
        )

    # Sheet 2: 02_Executive_Scorecard (100% live Excel formulas!)
    s2_rows: List[Dict[str, object]] = [
        {
            "height": 28,
            "cells": [
                {"value": "Pricing Actuary Level", "style": 1},
                {"value": "Queries Tested", "style": 1},
                {"value": "With Skill-RAG Wins", "style": 1},
                {"value": "Without RAG Wins", "style": 1},
                {"value": "Ties", "style": 1},
                {"value": "Avg Raw Score", "style": 1},
                {"value": "Avg With-RAG Score", "style": 1},
                {"value": "Score Lift (RAG - Raw)", "style": 1},
            ],
        }
    ]

    for idx, lvl in enumerate(["Analyst", "Mid-Level", "Senior"], start=2):
        s2_rows.append(
            {
                "height": 23,
                "cells": [
                    {"value": lvl, "style": 5},
                    {"formula": f"COUNTIF('01_Benchmark_Comparison'!A2:A{last_row}, A{idx})", "style": 4},
                    {"formula": f"COUNTIFS('01_Benchmark_Comparison'!A2:A{last_row}, A{idx}, '01_Benchmark_Comparison'!I2:I{last_row}, \"With Skill-RAG\")", "style": 3},
                    {"formula": f"COUNTIFS('01_Benchmark_Comparison'!A2:A{last_row}, A{idx}, '01_Benchmark_Comparison'!I2:I{last_row}, \"Without RAG\")", "style": 2},
                    {"formula": f"COUNTIFS('01_Benchmark_Comparison'!A2:A{last_row}, A{idx}, '01_Benchmark_Comparison'!I2:I{last_row}, \"Tie\")", "style": 4},
                    {"formula": f"IFERROR(AVERAGEIF('01_Benchmark_Comparison'!A2:A{last_row}, A{idx}, '01_Benchmark_Comparison'!G2:G{last_row}), 0)", "style": 6},
                    {"formula": f"IFERROR(AVERAGEIF('01_Benchmark_Comparison'!A2:A{last_row}, A{idx}, '01_Benchmark_Comparison'!H2:H{last_row}), 0)", "style": 7},
                    {"formula": f"G{idx}-F{idx}", "style": 7},
                ],
            }
        )

    s2_rows.append(
        {
            "height": 25,
            "cells": [
                {"value": "Total / Portfolio (All 15)", "style": 1},
                {"formula": "SUM(B2:B4)", "style": 5},
                {"formula": "SUM(C2:C4)", "style": 8},
                {"formula": "SUM(D2:D4)", "style": 9},
                {"formula": "SUM(E2:E4)", "style": 5},
                {"formula": f"IFERROR(AVERAGE('01_Benchmark_Comparison'!G2:G{last_row}), 0)", "style": 6},
                {"formula": f"IFERROR(AVERAGE('01_Benchmark_Comparison'!H2:H{last_row}), 0)", "style": 7},
                {"formula": "G5-F5", "style": 7},
            ],
        }
    )

    # Blank separator row + Router Mode Breakdown Table
    s2_rows.append({"height": 18, "cells": [{"value": "", "style": 0} for _ in range(8)]})
    s2_rows.append(
        {
            "height": 28,
            "cells": [
                {"value": "Pre-Flight Router Decision", "style": 1},
                {"value": "Queries Routed", "style": 1},
                {"value": "With Skill-RAG Wins", "style": 1},
                {"value": "Without RAG Wins", "style": 1},
                {"value": "Ties", "style": 1},
                {"value": "Avg Raw Score", "style": 1},
                {"value": "Avg With-RAG Score", "style": 1},
                {"value": "Score Lift (RAG - Raw)", "style": 1},
            ],
        }
    )

    for idx, mode in enumerate(["ENFORCE_SKILL", "REFERENCE_ONLY", "NO_SKILL_NEEDED"], start=8):
        s2_rows.append(
            {
                "height": 23,
                "cells": [
                    {"value": mode, "style": 5},
                    {"formula": f"COUNTIF('01_Benchmark_Comparison'!E2:E{last_row}, A{idx})", "style": 4},
                    {"formula": f"COUNTIFS('01_Benchmark_Comparison'!E2:E{last_row}, A{idx}, '01_Benchmark_Comparison'!I2:I{last_row}, \"With Skill-RAG\")", "style": 3},
                    {"formula": f"COUNTIFS('01_Benchmark_Comparison'!E2:E{last_row}, A{idx}, '01_Benchmark_Comparison'!I2:I{last_row}, \"Without RAG\")", "style": 2},
                    {"formula": f"COUNTIFS('01_Benchmark_Comparison'!E2:E{last_row}, A{idx}, '01_Benchmark_Comparison'!I2:I{last_row}, \"Tie\")", "style": 4},
                    {"formula": f"IFERROR(AVERAGEIF('01_Benchmark_Comparison'!E2:E{last_row}, A{idx}, '01_Benchmark_Comparison'!G2:G{last_row}), 0)", "style": 6},
                    {"formula": f"IFERROR(AVERAGEIF('01_Benchmark_Comparison'!E2:E{last_row}, A{idx}, '01_Benchmark_Comparison'!H2:H{last_row}), 0)", "style": 7},
                    {"formula": f"G{idx}-F{idx}", "style": 7},
                ],
            }
        )

    # Sheet 3: 03_Methodology_&_Audit
    meta_status = str(results_data.get("execution_status", "READY_FOR_LIVE_RUN"))
    meta_model = str(results_data.get("model_used", "gemini-3.5-flash-lite"))
    meta_ts = str(results_data.get("generated_at", ""))
    s3_rows: List[Dict[str, object]] = [
        {"height": 28, "cells": [{"value": "Benchmark Governance Item", "style": 1}, {"value": "Specification & Audit Detail", "style": 1}]},
        {"height": 24, "cells": [{"value": "Execution Status", "style": 5}, {"value": meta_status, "style": 4}]},
        {"height": 24, "cells": [{"value": "Live Gemini Model", "style": 5}, {"value": meta_model, "style": 4}]},
        {"height": 24, "cells": [{"value": "Timestamp (UTC)", "style": 5}, {"value": meta_ts, "style": 4}]},
        {"height": 42, "cells": [{"value": "15 Pricing Actuary Cohort Design", "style": 5}, {"value": "5 Analyst queries (foundational metrics, rater onboarding, loss-run tie-out, trending), 5 Mid-Level queries (BF vs CL, property slip tower, excess loading, rater one-way sensitivity, fleet model), and 5 Senior queries (underwriter PPT storyline, Bühlmann-Straub credibility, spliced severity tool, rater sign-off governance, cat XoL hours/reinstatements).", "style": 4}]},
        {"height": 42, "cells": [{"value": "Pre-Flight Skill-Need Router", "style": 5}, {"value": "Evaluates every question BEFORE generation into ENFORCE_SKILL (deliverable requested), REFERENCE_ONLY (advisory/onboarding question on a skill topic — suppresses HTML/PPT/Excel templates), or NO_SKILL_NEEDED (direct P&C actuarial Q&A).", "style": 4}]},
        {"height": 42, "cells": [{"value": "Blind Actuarial Evaluation Rubric", "style": 5}, {"value": "Responses are shuffled randomly (A vs B) before scoring 1.0-5.0 on: (1) P&C Actuarial Accuracy, (2) Direct Relevance to Exact Question (penalizing unrequested Python/HTML code dumps), (3) Governance & Reconciliation Controls, and (4) Practical Usefulness.", "style": 4}]},
        {"height": 34, "cells": [{"value": "Re-Running Live Anytime", "style": 5}, {"value": "Run `GEMINI_API_KEY=your_key python3 01-actuarial-skill-rag-assistant/pre-work/scripts/run_benchmark.py` OR click '15-Query Actuary Benchmark (.xlsx)' inside standalone_studio.html.", "style": 4}]},
    ]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            "[Content_Types].xml",
            """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/worksheets/sheet3.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>""",
        )
        zf.writestr(
            "_rels/.rels",
            """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>""",
        )
        zf.writestr(
            "xl/workbook.xml",
            """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="01_Benchmark_Comparison" sheetId="1" r:id="rId1"/>
    <sheet name="02_Executive_Scorecard" sheetId="2" r:id="rId2"/>
    <sheet name="03_Methodology_Audit" sheetId="3" r:id="rId3"/>
  </sheets>
</workbook>""",
        )
        zf.writestr(
            "xl/_rels/workbook.xml.rels",
            """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet3.xml"/>
  <Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>""",
        )
        zf.writestr("xl/styles.xml", build_styles_xml())
        zf.writestr(
            "xl/worksheets/sheet1.xml",
            build_worksheet_xml(
                s1_rows,
                [14, 38, 60, 60, 19, 27, 15, 17, 22, 44],
                freeze_header=True,
                autofilter_ref=f"A1:J{last_row}",
            ),
        )
        zf.writestr(
            "xl/worksheets/sheet2.xml",
            build_worksheet_xml(s2_rows, [28, 16, 20, 18, 12, 16, 18, 20], freeze_header=True),
        )
        zf.writestr(
            "xl/worksheets/sheet3.xml",
            build_worksheet_xml(s3_rows, [32, 95], freeze_header=True),
        )

    print(f"Generated {out_path} ({out_path.stat().st_size} bytes)")
    return out_path


def main() -> int:
    if not JSON_PATH.exists():
        raise SystemExit(f"Missing {JSON_PATH}; run scripts/run_benchmark.py --init-template or live first.")
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    generate_xlsx_from_results(data, XLSX_PATH)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

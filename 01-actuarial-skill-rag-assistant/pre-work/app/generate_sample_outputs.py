#!/usr/bin/env python3
"""Generates real, formula-driven .xlsx (pure stdlib OOXML) and .html sample deliverables
so users testing the zero-API-Key RAG Studio can download and inspect genuine governed outputs.
"""

from __future__ import annotations

import zipfile
from pathlib import Path
from typing import List, Tuple, Union
from xml.sax.saxutils import escape

OUT_DIR = Path(__file__).resolve().parent / "sample_outputs"

CellSpec = Union[str, int, float, Tuple[str, str]]  # Tuple = ("formula", "SUM(B2:B5)")


def col_letter(idx_0: int) -> str:
    res = ""
    n = idx_0 + 1
    while n > 0:
        n, rem = divmod(n - 1, 26)
        res = chr(65 + rem) + res
    return res


def build_minimal_xlsx(path: Path, sheets: List[Tuple[str, List[List[CellSpec]]]]) -> None:
    """Writes a valid multi-sheet Excel .xlsx workbook with real live formulas using Python stdlib."""
    path.parent.mkdir(parents=True, exist_ok=True)

    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '  <Default Extension="xml" ContentType="application/xml"/>',
        '  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
    ]
    for idx in range(1, len(sheets) + 1):
        content_types.append(
            f'  <Override PartName="/xl/worksheets/sheet{idx}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
    content_types.append("</Types>")

    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

    wb_sheets = []
    wb_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
    ]
    for idx, (name, _) in enumerate(sheets, start=1):
        safe_name = escape(name[:31])
        wb_sheets.append(f'    <sheet name="{safe_name}" sheetId="{idx}" r:id="rId{idx}"/>')
        wb_rels.append(
            f'  <Relationship Id="rId{idx}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{idx}.xml"/>'
        )
    wb_rels.append(
        f'  <Relationship Id="rId{len(sheets) + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
    )
    wb_rels.append("</Relationships>")

    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">\n'
        "  <sheets>\n" + "\n".join(wb_sheets) + "\n  </sheets>\n</workbook>"
    )

    styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="3">
    <font><sz val="11"/><name val="Calibri"/></font>
    <font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
    <font><sz val="11"/><color rgb="FF0000FF"/><name val="Calibri"/></font>
  </fonts>
  <fills count="4">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF102A43"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFEDF4FF"/></patternFill></fill>
  </fills>
  <borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="3">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>
    <xf numFmtId="0" fontId="2" fillId="3" borderId="0" xfId="0" applyFont="1" applyFill="1"/>
  </cellXfs>
</styleSheet>"""

    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "\n".join(content_types))
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", "\n".join(wb_rels))
        zf.writestr("xl/styles.xml", styles_xml)

        for idx, (_, rows) in enumerate(sheets, start=1):
            row_xml = [
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
                '  <cols><col min="1" max="10" width="22" customWidth="1"/></cols>',
                "  <sheetData>",
            ]
            for r_idx, row in enumerate(rows, start=1):
                cells_xml = []
                style_attr = ' s="1"' if r_idx == 1 else ""
                for c_idx, val in enumerate(row):
                    ref = f"{col_letter(c_idx)}{r_idx}"
                    if isinstance(val, tuple) and val[0] == "formula":
                        cells_xml.append(f'<c r="{ref}"><f>{escape(val[1])}</f></c>')
                    elif isinstance(val, tuple) and val[0] == "input":
                        raw_v = val[1]
                        if isinstance(raw_v, (int, float)):
                            cells_xml.append(f'<c r="{ref}" s="2"><v>{raw_v}</v></c>')
                        else:
                            cells_xml.append(
                                f'<c r="{ref}" s="2" t="inlineStr"><is><t>{escape(str(raw_v))}</t></is></c>'
                            )
                    elif isinstance(val, (int, float)):
                        cells_xml.append(f'<c r="{ref}"{style_attr}><v>{val}</v></c>')
                    else:
                        cells_xml.append(
                            f'<c r="{ref}"{style_attr} t="inlineStr"><is><t>{escape(str(val))}</t></is></c>'
                        )
                row_xml.append(f'    <row r="{r_idx}">{"".join(cells_xml)}</row>')
            row_xml.append("  </sheetData>\n</worksheet>")
            zf.writestr(f"xl/worksheets/sheet{idx}.xml", "\n".join(row_xml))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Skill 01 Demo: Governed Left-to-Right Excel Pricing Model
    build_minimal_xlsx(
        OUT_DIR / "governed_excel_pricing_demo.xlsx",
        [
            (
                "00_Docs_&_Audit",
                [
                    ["Governance Item", "Approved Rule / Formula Specification"],
                    ["Skill Blueprint", "01_excel_governance_modeling (Left-to-Right Flow)"],
                    ["Color Standard", "Blue fill/font = Hardcoded Input; Black = Formula; No VBA or PivotTables"],
                    ["Layer Loss Formula", "MIN(Limit, MAX(0, GroundUpLoss - Deductible))"],
                ],
            ),
            (
                "01_Inputs",
                [
                    ["Segment", "Exposure_Units", "Expected_Freq", "Expected_Sev", "Expense_Load_Pct"],
                    ["Motor Fleet Urban", ("input", 1250), ("input", 0.085), ("input", 14200), ("input", 0.24)],
                    ["Motor Fleet Regional", ("input", 980), ("input", 0.062), ("input", 11800), ("input", 0.24)],
                    ["Light Commercial", ("input", 640), ("input", 0.055), ("input", 9600), ("input", 0.22)],
                ],
            ),
            (
                "02_Calculations",
                [
                    ["Segment", "Expected_Claims", "Pure_Loss_Cost", "Technical_Premium"],
                    [
                        ("formula", "'01_Inputs'!A2"),
                        ("formula", "'01_Inputs'!B2*'01_Inputs'!C2"),
                        ("formula", "B2*'01_Inputs'!D2"),
                        ("formula", "C2/(1-'01_Inputs'!E2)"),
                    ],
                    [
                        ("formula", "'01_Inputs'!A3"),
                        ("formula", "'01_Inputs'!B3*'01_Inputs'!C3"),
                        ("formula", "B3*'01_Inputs'!D3"),
                        ("formula", "C3/(1-'01_Inputs'!E3)"),
                    ],
                    [
                        ("formula", "'01_Inputs'!A4"),
                        ("formula", "'01_Inputs'!B4*'01_Inputs'!C4"),
                        ("formula", "B4*'01_Inputs'!D4"),
                        ("formula", "C4/(1-'01_Inputs'!E4)"),
                    ],
                    [
                        "Total Portfolio",
                        ("formula", "SUM(B2:B4)"),
                        ("formula", "SUM(C2:C4)"),
                        ("formula", "SUM(D2:D4)"),
                    ],
                ],
            ),
            (
                "03_Outputs",
                [
                    ["Portfolio KPI", "Formula-Driven Value"],
                    ["Total Exposure Units", ("formula", "SUM('01_Inputs'!B2:B4)")],
                    ["Total Expected Claims", ("formula", "'02_Calculations'!B5")],
                    ["Total Pure Loss Cost", ("formula", "'02_Calculations'!C5")],
                    ["Total Technical Premium", ("formula", "'02_Calculations'!D5")],
                ],
            ),
            (
                "04_Checks",
                [
                    ["Check_ID", "Control Description", "Variance", "Status"],
                    [
                        "CHK_01",
                        "Outputs Pure Loss reconciles to Calculations sum",
                        ("formula", "'03_Outputs'!B4-SUM('02_Calculations'!C2:C4)"),
                        ("formula", 'IF(ABS(C2)<0.01,"PASS","FAIL")'),
                    ],
                    [
                        "CHK_02",
                        "All Expense Loadings strictly within [0, 1)",
                        ("formula", "MAX('01_Inputs'!E2:E4)"),
                        ("formula", 'IF(AND(MIN(\'01_Inputs\'!E2:E4)>=0,C3<1),"PASS","FAIL")'),
                    ],
                ],
            ),
        ],
    )

    # 2. Skill 04 Demo: Policy Document & Insurance Tower Analyzer
    build_minimal_xlsx(
        OUT_DIR / "policy_tower_analysis_demo.xlsx",
        [
            (
                "01_Schedule_&_Premium",
                [
                    ["Field", "Extracted Value", "Clause / Page Citation"],
                    ["Insured_Name", "Apex Global Logistics Ltd.", "Slip Schedule p.1"],
                    ["Effective_Date", "2026-01-01", "Slip Schedule p.1"],
                    ["Expiry_Date", "2026-12-31", "Slip Schedule p.1"],
                    ["Currency", "USD", "Slip Schedule p.2"],
                    ["Trigger_Basis", "Losses Occurring During Policy Period", "Conditions Sec.2 p.6"],
                ],
            ),
            (
                "03_Structure_Peril_Region",
                [
                    ["Peril", "Region", "Each_Loss_Limit", "Each_Loss_Ded", "Aggregate_Deductible", "Page_Ref"],
                    ["Named Windstorm", "US Gulf & Tier-1 Coastal", 25000000, 500000, 1500000, "Endorsement 3 p.14"],
                    ["Earthquake", "California & Pacific NW", 25000000, 500000, 2000000, "Endorsement 4 p.15"],
                    ["All Other Perils", "Worldwide ex-Sanctioned", 50000000, 100000, 500000, "Schedule Item 7 p.3"],
                ],
            ),
            (
                "04_Insurance_Tower_View",
                [
                    [
                        "Layer_ID",
                        "Layer_Label",
                        "Attachment",
                        "Layer_Limit",
                        "Exhaustion_Formula",
                        "Signed_Share",
                        "Layer_100Pct_Prem",
                        "Your_Share_Prem",
                        "Implied_ROL",
                        "Contiguity_Check",
                    ],
                    [
                        "L1",
                        "$10M xs $5M",
                        ("input", 5000000),
                        ("input", 10000000),
                        ("formula", "C2+D2"),
                        ("input", 0.50),
                        ("input", 840000),
                        ("formula", "F2*G2"),
                        ("formula", "G2/D2"),
                        "PRIMARY_ATTACH",
                    ],
                    [
                        "L2",
                        "$15M xs $15M",
                        ("input", 15000000),
                        ("input", 15000000),
                        ("formula", "C3+D3"),
                        ("input", 0.40),
                        ("input", 735000),
                        ("formula", "F3*G3"),
                        ("formula", "G3/D3"),
                        ("formula", 'IF(C3=E2,"PASS_CONTIGUOUS","GAP_OR_OVERLAP")'),
                    ],
                    [
                        "L3",
                        "$20M xs $30M",
                        ("input", 30000000),
                        ("input", 20000000),
                        ("formula", "C4+D4"),
                        ("input", 0.25),
                        ("input", 560000),
                        ("formula", "F4*G4"),
                        ("formula", "G4/D4"),
                        ("formula", 'IF(C4=E3,"PASS_CONTIGUOUS","GAP_OR_OVERLAP")'),
                    ],
                ],
            ),
            (
                "05_Exclusions_&_Amendments",
                [
                    ["Type", "Clause_Ref", "Plain_English_Summary", "Pricing_Impact"],
                    ["Exclusion", "LMA5401 Cyber", "Excludes malicious cyber property damage; silent cyber clarified", "Medium"],
                    ["Condition", "72-Hour Clause", "Named windstorm/flood event aggregation window = 72 consecutive hrs", "High"],
                    ["Sub-limit", "CBI Endorsement", "Contingent Business Interruption capped at $2.5M annual agg", "Medium"],
                ],
            ),
        ],
    )

    # 3. Skill 05 Demo: Loss Run Extractor & 100% Formula-Driven Summaries
    build_minimal_xlsx(
        OUT_DIR / "loss_run_reconciled_demo.xlsx",
        [
            (
                "01_Extracted_Claims",
                [
                    [
                        "Claim_ID",
                        "Accident_Year",
                        "Location",
                        "Peril_English",
                        "Status",
                        "Paid_Loss",
                        "Case_OS",
                        "Formula_Incurred",
                        "Source_Page",
                    ],
                    ["CLM-2023-001", 2023, "Texas", "Hail & Wind", "Closed", 185000, 0, ("formula", "F2+G2"), "PDF p.1"],
                    ["CLM-2023-014", 2023, "Florida", "Water Damage", "Closed", 62000, 0, ("formula", "F3+G3"), "PDF p.1"],
                    ["CLM-2024-008", 2024, "Texas", "Fire & Smoke", "Open", 310000, 240000, ("formula", "F4+G4"), "PDF p.2"],
                    ["CLM-2024-022", 2024, "California", "Liability Slip", "Open", 45000, 95000, ("formula", "F5+G5"), "PDF p.2"],
                    ["CLM-2025-003", 2025, "Florida", "Hail & Wind", "Open", 120000, 180000, ("formula", "F6+G6"), "PDF p.3"],
                ],
            ),
            (
                "02_Reconciliation_Checks",
                [
                    ["Metric", "Extracted_Excel_Formula", "Source_PDF_Control_Input", "Variance", "Status"],
                    [
                        "Total Claim Count",
                        ("formula", "COUNTA('01_Extracted_Claims'!A2:A6)"),
                        ("input", 5),
                        ("formula", "B2-C2"),
                        ("formula", 'IF(ABS(D2)<0.01,"PASS","FAIL")'),
                    ],
                    [
                        "Total Paid Loss",
                        ("formula", "SUM('01_Extracted_Claims'!F2:F6)"),
                        ("input", 722000),
                        ("formula", "B3-C3"),
                        ("formula", 'IF(ABS(D3)<0.01,"PASS","FAIL")'),
                    ],
                    [
                        "Total Case O/S",
                        ("formula", "SUM('01_Extracted_Claims'!G2:G6)"),
                        ("input", 515000),
                        ("formula", "B4-C4"),
                        ("formula", 'IF(ABS(D4)<0.01,"PASS","FAIL")'),
                    ],
                    [
                        "Total Incurred Loss",
                        ("formula", "SUM('01_Extracted_Claims'!H2:H6)"),
                        ("input", 1237000),
                        ("formula", "B5-C5"),
                        ("formula", 'IF(ABS(D5)<0.01,"PASS","FAIL")'),
                    ],
                ],
            ),
            (
                "03_Summary_By_Year",
                [
                    ["Accident_Year", "Claim_Count", "Paid_Loss", "Case_OS", "Total_Incurred", "Share_of_Total"],
                    [
                        2023,
                        ("formula", "COUNTIF('01_Extracted_Claims'!B2:B6,A2)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!B2:B6,A2,'01_Extracted_Claims'!F2:F6)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!B2:B6,A2,'01_Extracted_Claims'!G2:G6)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!B2:B6,A2,'01_Extracted_Claims'!H2:H6)"),
                        ("formula", "E2/$E$5"),
                    ],
                    [
                        2024,
                        ("formula", "COUNTIF('01_Extracted_Claims'!B2:B6,A3)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!B2:B6,A3,'01_Extracted_Claims'!F2:F6)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!B2:B6,A3,'01_Extracted_Claims'!G2:G6)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!B2:B6,A3,'01_Extracted_Claims'!H2:H6)"),
                        ("formula", "E3/$E$5"),
                    ],
                    [
                        2025,
                        ("formula", "COUNTIF('01_Extracted_Claims'!B2:B6,A4)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!B2:B6,A4,'01_Extracted_Claims'!F2:F6)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!B2:B6,A4,'01_Extracted_Claims'!G2:G6)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!B2:B6,A4,'01_Extracted_Claims'!H2:H6)"),
                        ("formula", "E4/$E$5"),
                    ],
                    [
                        "Total",
                        ("formula", "SUM(B2:B4)"),
                        ("formula", "SUM(C2:C4)"),
                        ("formula", "SUM(D2:D4)"),
                        ("formula", "SUM(E2:E4)"),
                        ("formula", "SUM(F2:F4)"),
                    ],
                ],
            ),
            (
                "04_Summary_By_Peril",
                [
                    ["Peril_English", "Claim_Count", "Total_Incurred"],
                    [
                        "Hail & Wind",
                        ("formula", "COUNTIF('01_Extracted_Claims'!D2:D6,A2)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!D2:D6,A2,'01_Extracted_Claims'!H2:H6)"),
                    ],
                    [
                        "Fire & Smoke",
                        ("formula", "COUNTIF('01_Extracted_Claims'!D2:D6,A3)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!D2:D6,A3,'01_Extracted_Claims'!H2:H6)"),
                    ],
                    [
                        "Liability Slip",
                        ("formula", "COUNTIF('01_Extracted_Claims'!D2:D6,A4)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!D2:D6,A4,'01_Extracted_Claims'!H2:H6)"),
                    ],
                    [
                        "Water Damage",
                        ("formula", "COUNTIF('01_Extracted_Claims'!D2:D6,A5)"),
                        ("formula", "SUMIF('01_Extracted_Claims'!D2:D6,A5,'01_Extracted_Claims'!H2:H6)"),
                    ],
                ],
            ),
        ],
    )

    # 4. Skill 06 Demo: Interactive HTML Rater Dependency & Ceteris Paribus Explorer
    rater_html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>Motor Excel Rater — Dependency &amp; Ceteris Paribus Explorer (Demo)</title>
<style>
  body { font-family: system-ui, -apple-system, sans-serif; margin: 0; padding: 24px; background: #f7f9fc; color: #102a43; }
  .wrap { max-width: 980px; margin: 0 auto; background: #fff; border: 1px solid #d9e2ec; border-radius: 12px; padding: 24px; }
  h1 { margin: 0 0 6px; font-size: 20px; }
  .sub { color: #486581; font-size: 13px; margin-bottom: 18px; }
  .tabs { display: flex; gap: 8px; margin-bottom: 16px; border-bottom: 1px solid #d9e2ec; padding-bottom: 10px; }
  .tabs button { padding: 8px 14px; border-radius: 6px; border: 1px solid #bcccdc; background: #fff; cursor: pointer; font-size: 13px; font-weight: 600; color: #334e68; }
  .tabs button.active { background: #102a43; color: #fff; border-color: #102a43; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { border-bottom: 1px solid #e4e7eb; padding: 9px 10px; text-align: left; }
  th { background: #f0f4f8; color: #334e68; }
  .badge { padding: 2px 8px; border-radius: 99px; font-size: 11px; font-weight: 600; background: #e6fffa; color: #047857; }
  .warn { background: #fef3c7; color: #b45309; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Commercial Motor Rater.xlsx — Lineage &amp; Ceteris Paribus Explorer</h1>
  <div class="sub">Generated via Skill 06 • Baseline Final Charged Premium (Summary!H28): <strong>$1,482.50</strong> (Parity Diff: $0.00)</div>
  <div class="tabs">
    <button id="t1" class="active" onclick="showTab(1)">1. Factors Inventory</button>
    <button id="t2" onclick="showTab(2)">2. Factor Relations</button>
    <button id="t3" onclick="showTab(3)">3. Full DAG &amp; Audit</button>
    <button id="t4" onclick="showTab(4)">4. Ceteris Paribus Impact</button>
  </div>
  <div id="panel"></div>
</div>
<script>
const VIEWS = {
  1: `<table><thead><tr><th>Factor</th><th>Cell</th><th>Role</th><th>Baseline</th></tr></thead><tbody>
      <tr><td>Base_Rate_Motor</td><td>Inputs!B4</td><td>Base Rate</td><td>$850.00</td></tr>
      <tr><td>Driver_Age_Band</td><td>Inputs!B5</td><td>Multiplicative Lookup</td><td>1.18 (Age 23)</td></tr>
      <tr><td>Territory_Zone</td><td>Inputs!B6</td><td>Multiplicative Lookup</td><td>1.32 (Urban Tier 1)</td></tr>
      <tr><td>Deductible_Credit</td><td>Inputs!B7</td><td>Deductible Relativity</td><td>0.92 ($1,000 Ded)</td></tr>
      <tr><td>Policy_Admin_Fee</td><td>Inputs!B8</td><td>Additive Fee</td><td>$65.00</td></tr>
      <tr><td>Renewal_Rate_Cap</td><td>Rules!C4</td><td>Cap / Collar Floor</td><td>[-10%, +15%] + $750 Min</td></tr>
    </tbody></table>`,
  2: `<table><thead><tr><th>Step</th><th>Formula</th><th>Upstream Lookup</th></tr></thead><tbody>
      <tr><td>Calc!D10 (Age Rel)</td><td>=XLOOKUP(Inputs!B5, Tables!A2:A12, Tables!B2:B12)</td><td>Tables!A2:B12</td></tr>
      <tr><td>Calc!D11 (Terr Rel)</td><td>=VLOOKUP(Inputs!B6, TerrTable, 2, FALSE)</td><td>Tables!D2:E9</td></tr>
      <tr><td>Calc!F18 (Tech Prem)</td><td>=Inputs!B4 * Calc!D10 * Calc!D11 * Calc!D12 * 1.075</td><td><span class="badge warn">Audit Flag: Hardcoded 1.075 Load</span></td></tr>
      <tr><td>Summary!H28 (Final)</td><td>=MAX(Rules!C6, MIN(Expiring*(1+Cap), Calc!F18)) + Inputs!B8</td><td>Capped + Additive Fee</td></tr>
    </tbody></table>`,
  3: `<svg viewBox="0 0 820 210" style="width:100%;border:1px solid #d9e2ec;border-radius:8px;background:#fbfcfe">
      <defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#486581"/></marker></defs>
      <rect x="20" y="25" width="150" height="42" rx="6" fill="#edf4ff" stroke="#2b6cb0"/><text x="95" y="50" text-anchor="middle" font-size="12" fill="#102a43">Inputs!B4..B7 (Factors)</text>
      <rect x="20" y="125" width="150" height="42" rx="6" fill="#edf4ff" stroke="#2b6cb0"/><text x="95" y="150" text-anchor="middle" font-size="12" fill="#102a43">Inputs!B8 ($65 Fee)</text>
      <rect x="235" y="25" width="165" height="42" rx="6" fill="#f0f4f8" stroke="#486581"/><text x="317" y="50" text-anchor="middle" font-size="12" fill="#102a43">Tables! Lookups (D10:D12)</text>
      <rect x="460" y="25" width="155" height="42" rx="6" fill="#fef3c7" stroke="#d97706"/><text x="537" y="45" text-anchor="middle" font-size="12" fill="#92400e">Calc!F18 Tech Prem</text><text x="537" y="60" text-anchor="middle" font-size="10" fill="#92400e">Flag: *1.075 magic const</text>
      <rect x="660" y="75" width="145" height="50" rx="6" fill="#e6fffa" stroke="#047857"/><text x="732" y="97" text-anchor="middle" font-size="12" font-weight="bold" fill="#065f46">Summary!H28</text><text x="732" y="114" text-anchor="middle" font-size="11" fill="#065f46">Final: $1,482.50</text>
      <line x1="170" y1="46" x2="235" y2="46" stroke="#486581" stroke-width="1.6" marker-end="url(#arr)"/>
      <line x1="400" y1="46" x2="460" y2="46" stroke="#486581" stroke-width="1.6" marker-end="url(#arr)"/>
      <line x1="615" y1="46" x2="660" y2="92" stroke="#486581" stroke-width="1.6" marker-end="url(#arr)"/>
      <line x1="170" y1="146" x2="660" y2="108" stroke="#486581" stroke-width="1.6" marker-end="url(#arr)"/>
    </svg>`,
  4: `<table><thead><tr><th>Single Factor Changed (Others Fixed)</th><th>Perturbation</th><th>Final Premium Shift</th><th>Regime Classification</th></tr></thead><tbody>
      <tr><td>Base_Rate_Motor ($850 -> $935)</td><td>+10.0%</td><td>+9.56% (+$141.75)</td><td><span class="badge">Diluted slightly by $65 flat fee</span></td></tr>
      <tr><td>Territory_Zone (1.32 -> 1.65)</td><td>+25.0%</td><td>+14.34% (Capped at $1,694.88)</td><td><span class="badge warn">Clipped by +15% Renewal Cap!</span></td></tr>
      <tr><td>Deductible ($1,000 -> $5,000)</td><td>-38.0% Rel</td><td> Hits $815.00 ($750 Min + $65 Fee)</td><td><span class="badge warn">Floored by $750 Min Premium!</span></td></tr>
    </tbody></table>`
};
function showTab(n){
  [1,2,3,4].forEach(i => document.getElementById('t'+i).className = (i===n?'active':''));
  document.getElementById('panel').innerHTML = VIEWS[n];
}
showTab(1);
</script>
</body>
</html>"""
    (OUT_DIR / "rater_dependency_explorer_demo.html").write_text(rater_html, encoding="utf-8")
    print(f"Generated 4 governed demo artifacts in {OUT_DIR}")


if __name__ == "__main__":
    main()

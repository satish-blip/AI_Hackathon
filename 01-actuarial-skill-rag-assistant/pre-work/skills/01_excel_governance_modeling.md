---
skill_id: excel_governance_modeling
title: Governance-Driven Actuarial Excel Modeling
version: "2.0"
domain: P&C Actuarial Spreadsheet Pricing, Trending & Reserving
output_artifacts: [".xlsx", "excel_model_blueprint.md"]
intent_summary: >
  Design or build clean, audit-ready actuarial Excel models, account pricing sheets,
  loss trending/development templates, and reserving calculators with strict left-to-right
  Inputs-Calculations-Outputs separation, 100% live Excel formulas, standard color coding,
  and automated PASS/FAIL reconciliation checks.
when_not_to_use: >
  Do NOT enforce when the actuary only asks a conceptual formula question (e.g., how burning
  cost is defined) or asks for high-level model sign-off governance without requesting an
  Excel sheet or workbook structure.
trigger_queries:
  - "Make a plan to build an Excel pricing model for a large account or commercial portfolio"
  - "Build a formula-driven Excel actuarial pricing or reserving calculation workbook"
  - "Create a governed Excel model with separate Inputs, Calculations, and Outputs tabs"
  - "Build a clean Excel sheet to trend and develop 5 years of historical losses to ultimate"
  - "Convert these actuarial assumptions into a clean, auditable Excel calculator without macros"
  - "Set up a rating or sensitivity spreadsheet with audit checks and standard color coding"
negative_triggers:
  - "Extract schedule, coverages, insurance tower, and exclusions from a policy wording PDF"
  - "Extract claim-level loss runs from a PDF/Excel bordereau and reconcile loss totals"
  - "Map rating factor dependencies or one-way sensitivity inside an existing Excel rater"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Pause before laying out the full workbook and confirm 3–4 concise actuarial choices (offering practical options + a recommended default for each):
1. **Pricing / Reserving Objective & Grain:** Confirm target outputs (e.g., technical premium, ultimate loss, burning cost, layer loss cost) and row grain (by accident/underwriting year, coverage section, or vehicle/location schedule).
2. **Exposure & Loss Basis:** Confirm exposure measure (e.g., TIV, turnover, payroll, vehicle-years), paid vs. incurred basis, and treatment of missing or zero-exposure years.
3. **Actuarial Methodology Rules:** Confirm trending/indexation convention, large-loss capping or deductible application order, LDF selection method, and expense/commission loading structure.
4. **Workbook Layout:** Multi-tab left-to-right workbook (`Notes -> Inputs -> Calculations -> Summary -> Checks` [Recommended]) vs. compact single-sheet blocks.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Present a clear, actuary-ready **Excel Workbook Blueprint** (tab structure, exact Excel formulas, color conventions, worked check, and reconciliation controls—no Python scripts unless explicitly requested):

### 1. Left-to-Right Workbook Architecture
1. **`00_Notes_&_SignOff`:** Model purpose, data valuation date, pricing actuary assumptions log, color legend, and **Key Formula Guide**.
2. **`01_Inputs`:** Single source of truth for raw historical data, exposure schedules, trend rates, LDFs, ILFs, and expense assumptions (every parameter entered **once**; zero duplicate hardcodes).
3. **`02_Calculations`:** Stepwise left-to-right columns (e.g., *Raw Loss -> Trended Loss -> Capped Loss -> Ultimate Loss -> Projected Loss Cost*). Break nested logic (>3 levels) into transparent helper columns so peer reviewers can trace every step.
4. **`03_Pricing_Summary`:** Clean executive pricing exhibit, rate-change walk, and sensitivity table linked strictly from `02_Calculations`.
5. **`04_Control_Checks`:** Centralized automated reconciliation sheet (`OVERALL_STATUS = IF(COUNTIF(..., "FAIL")=0, "PASS", "FAIL")`).

### 2. 100% Live Excel Formula Standard (Zero Black Boxes)
- **Dynamic Native Formulas Only:** Use transparent Excel formulas (`SUM`, `SUMIFS`, `COUNTIFS`, `INDEX`/`MATCH`, `MIN`/`MAX`, `IF`, `IFERROR`) for every calculation and summary table.
- **Strict Governance Prohibitions:**
  - **No hardcoded calculated values** pasted into formula or summary cells.
  - **No VBA / Macros (`.xlsm`)** and **no PivotTables** (prevents silent unrefreshed-cache errors when inputs change).
  - **No external workbook links**; wrap ratios explicitly (`=IF(Exposure=0, 0, Ultimate_Loss / Exposure)`).

### 3. Actuarial Color-Coding Standard
| Cell Role | Font & Fill Convention | Number Formatting |
| :--- | :--- | :--- |
| **Hardcoded Assumption / Input** | Blue font (`#0000FF`), soft blue input fill (`#EDF4FF`) | Explicit (`#,##0`, `0.0%`, `yyyy-mm-dd`) |
| **Same-Sheet Formula** | Black font (`#000000`), white fill | Matched to currency / rate / factor |
| **Cross-Sheet Link** | Green font (`#008000`), white fill | Matched to metric unit |
| **Key Output / Total** | Bold Black font, light grey fill (`#F2F4F7`), top thin + bottom double border | Currency or `%` loss ratio / rate change |
| **Control Check (`PASS`/`FAIL`)** | Dark Green (`PASS`) vs. Dark Red (`FAIL`) conditional badge | Status + numeric variance |

### 4. Key Formula Guide & Mandatory `04_Control_Checks`
- Document every non-trivial Excel formula (e.g., layer capping `=MIN(Layer_Limit, MAX(0, Trended_Loss - Attachment))`, mid-period trend period, credibility blend) alongside a **1-row numerical spot-check**.
- Include mandatory live checks: (a) Input loss/exposure totals match calculation sheet sums, (b) Capped losses `<=` uncapped losses and layer losses `<=` layer limit, (c) Loadings/shares lie in `[0%, 100%]`, and (d) Zero `#DIV/0!`, `#REF!`, or `#VALUE!` errors.

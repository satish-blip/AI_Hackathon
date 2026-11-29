---
skill_id: excel_governance_modeling
title: Governance-Driven Actuarial Excel Modeling
version: "1.0"
domain: General Actuarial Spreadsheet Modeling & Pricing
output_artifacts: [".xlsx", "formula_audit_notes.md"]
intent_summary: >
  Build general-purpose, audit-ready actuarial Excel models, pricing calculators,
  or reserving sheets from scratch or business specs following strict left-to-right
  Inputs-Calculations-Outputs governance, dynamic formulas, color coding, no VBA/Pivots,
  and automated reconciliation checks.
trigger_queries:
  - "Build a formula-driven Excel actuarial pricing or reserving calculation workbook"
  - "Create a governed Excel model with separate Inputs, Calculations, and Outputs tabs"
  - "Set up a rating or sensitivity spreadsheet with audit checks and standard color coding"
  - "Convert these actuarial assumptions into a clean, auditable Excel calculator without macros"
  - "Build a frequency-severity or loss ratio projection sheet in Excel with formula lineage"
  - "Create an Excel financial or actuarial model with left-to-right flow and self-review checks"
negative_triggers:
  - "Extract schedule, coverages, insurance tower, and exclusions from a policy wording PDF"
  - "Extract claim-level loss runs from a PDF/Excel bordereau and reconcile loss totals"
  - "Generate a visual dependency graph or ceteris paribus impact map from an existing Excel rater"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Do **NOT** generate the Excel workbook yet. First, pause and ask the actuary 3–5 concise, numbered questions to lock ambiguous decisions (offering 2–3 concrete options + a recommended default for each):
1. **Model Objective & Granularity:** Confirm exact target outputs (e.g., technical premium, ultimate loss, cashflows) and row grain (per policy, cohort, accident year, or peril).
2. **Input Schema & Edge Cases:** Confirm expected input dimensions, currency/exposure units, and treatment of missing, zero, or negative values.
3. **Actuarial Methodology Choices:** Hand over any multi-option modeling rules (e.g., trending/development conventions, capping/deductible application order, sensitivity ranges).
4. **Output Layout Preference:** Confirm single-sheet left-to-right blocks vs. multi-tab `Inputs -> Calc -> Outputs` separation.

Wait for user confirmation (or explicit *"proceed with recommended defaults"*) before executing Stage 2.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Generate the workbook via clean Python (`openpyxl`) following every rule below:

### 1. Workbook Architecture & Left-to-Right Flow
- **Strict Tab / Block Order (Left -> Right):**
  1. `00_Docs_&_Audit`: Purpose, version/date, human decisions logged, color legend, and **Complex Formula Implementation Guide**.
  2. `01_Inputs`: Single source of truth for all assumptions, parameters, and raw data tables (every assumption entered **once**; zero duplicate hardcodes).
  3. `02_Calculations`: Stepwise intermediate formulas arranged left-to-right and top-to-bottom (no forward/right-to-left references where avoidable; break nested formulas >3 levels into transparent helper columns).
  4. `03_Outputs`: Clean executive summary tables, sensitivity matrices, and formatted KPIs referencing `02_Calculations`.
  5. `04_Checks`: Centralized automated control & reconciliation dashboard (`OVERALL_STATUS = IF(COUNTIF(..., "FAIL")=0, "PASS", "FAIL")`).

### 2. Formula-Only Mandate (Zero Stale/Black-Box Constructs)
- **100% Dynamic Excel Formulas:** Every calculated total, subtotal, lookup, and summary MUST use live Excel formulas (`SUM`, `SUMIFS`, `COUNTIFS`, `INDEX`/`MATCH`, `MIN`/`MAX`, `IF`).
- **STRICT PROHIBITIONS:**
  - **NEVER** hardcode calculated outputs or Python-precomputed totals into summary cells.
  - **NEVER** use **VBA / Macros (`.xlsm`)** or custom UDFs.
  - **NEVER** use **PivotTables** (prevents silent stale-cache errors when inputs change).
  - **NEVER** include external workbook links, web queries, or outside data connections.

### 3. Institutional Color-Coding & Formatting Standard
| Cell Role | Font / Fill Standard | Number Format |
| :--- | :--- | :--- |
| **Hardcoded User Input** | Dark Blue font (`#0000FF`), soft pale-blue/amber input fill (`#EDF4FF`), thin border | Explicit (`#,##0`, `0.0%`, `yyyy-mm-dd`) |
| **Same-Sheet Formula** | Black font (`#000000`), white/no fill | Matched to metric unit |
| **Cross-Sheet Formula Link** | Dark Green font (`#008000`), white/no fill | Matched to metric unit |
| **Final Output / Total** | Bold Black font, light neutral fill (`#F2F4F7`), top thin + bottom double border | Explicit currency / ratio |
| **Check (`PASS` / `FAIL`)** | Bold Dark Green on `#E6F4EA` (`PASS`) / Bold Dark Red on `#FCE8E6` (`FAIL`) | Text status + numeric variance |

### 4. Complex Formula Audit Trail & Implementation Guidance
- For any non-trivial formula (multi-condition `SUMIFS`, layer capping `MIN(Limit, MAX(0, Loss - Ded))`, compounding/interpolation, or `INDEX/MATCH`), document on `00_Docs_&_Audit`:
  1. **Target Cell Range & Plain-English Purpose**
  2. **Exact Excel Formula Template**
  3. **Worked Numerical Spot-Check** proving the Excel formula matches expected actuarial math.

### 5. Mandatory Self-Review & Control Checks (`04_Checks`)
Before delivering the file, implement live Excel check rows and verify in Python:
- **Reconciliation Parity:** Granular input totals = intermediate calc sums = output table totals (`ABS(Diff) < 1e-6`).
- **Boundary & Sign Guards:** Rates/shares in `[0, 1]`, non-negative exposures/limits, zero `#REF!`, `#DIV/0!`, `#VALUE!`, or `#NAME?` errors (guard divisions explicitly and flag denominator anomalies).
- **Deliverable Summary:** Present a brief summary of tabs created, color conventions applied, complex formulas documented, and check statuses verified.

---
skill_id: loss_run_extractor
title: Actuarial Loss Run Standardization & Experience Tie-Out
version: "2.0"
domain: P&C Claims Bordereau Standardization, Tie-Out & Experience Summaries
output_artifacts: ["loss_run_analysis.xlsx", "loss_experience_digest.md"]
intent_summary: >
  Standardize claim-level loss runs or bordereaux from PDF, scanned, CSV, or Excel files
  into clean English claim listings, reconcile control totals against the carrier report,
  and lay out 100% formula-driven Excel experience summaries by year, peril, location,
  and largest losses.
when_not_to_use: >
  Do NOT enforce when an actuary asks general theory questions (e.g., paid vs. incurred
  definitions or how to pick a large-loss threshold conceptually) without requesting loss
  run extraction or claim bordereau reconciliation.
trigger_queries:
  - "Extract all claims from a carrier PDF loss run and reconcile the paid and incurred totals in Excel"
  - "Convert these historical loss runs into a clean Excel claim table with summaries by year and peril"
  - "Pull claim-level paid, outstanding, and incurred data from this bordereau and list largest losses"
  - "Reconcile this carrier loss run PDF into formula-driven Excel sheets by year, peril, and location"
  - "Standardize these messy multi-page loss runs into English columns and summarize top claims"
  - "Check if our bordereau PDF matches the claim totals in Excel"
negative_triggers:
  - "Extract policy coverages, insurance tower, and exclusions from a policy wording or slip"
  - "What is the difference between paid loss, case reserve, IBNR, and total incurred"
  - "How should I choose a large-loss capping threshold in experience rating"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Confirm 3 concise actuarial claims conventions before building the loss run workbook (using sensible P&C defaults if requested immediately):
1. **Valuation Date & Total Incurred Definition:** Confirm valuation snapshot date and exact Incurred formula (`Paid Indemnity + Case Reserve + Paid ALAE - Salvage/Subrogation` [Default] vs. Indemnity-Only).
2. **Experience Grouping Year:** Confirm `Accident Year` (Pricing Default based on Date of Loss) vs. `Policy / Underwriting Year` vs. `Report Year`.
3. **Large-Loss Threshold / Top Claims:** Confirm Top-N claims list (default `Top 10`) and optional large-loss capping threshold (e.g., `250,000` per occurrence).

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a crisp **Actuarial Loss Experience Digest** alongside the structured **Excel Workbook Layout & Formula Specification** (no Python scripts unless explicitly requested):

### 1. Standardized English Claim Listing (`01_Claim_Listing` Tab)
- Capture **every individual claim row** (never sample or drop zero-paid claims) and map cryptic carrier peril/status codes into **clear standardized English** while retaining raw codes alongside:
  - Columns: `Claim_ID`, `Source_Page`, `Policy_No`, `Insured_Division`, `Date_of_Loss`, `Report_Date`, `Valuation_Date`, `Accident_Year` (`=YEAR(Date_of_Loss)`), `Location_Site`, `Region_State`, `Raw_Peril_Code`, `Standard_Peril` (*Fire, Water, Wind, Liability, Motor, Theft, Other*), `Claim_Status` (*Open / Closed / Reopened*), `Currency`, `Paid_Indemnity`, `Paid_ALAE`, `Case_Reserve`, `Recoveries`, `Carrier_Reported_Incurred`, **`Formula_Total_Incurred`** (`=Paid_Indemnity + Paid_ALAE + Case_Reserve - Recoveries`), and **`Row_Tie_Out_Diff`** (`=ABS(Carrier_Reported_Incurred - Formula_Total_Incurred)`).

### 2. Carrier-to-Excel Reconciliation (`02_Tie_Out_Checks` Tab)
- Enter **Carrier PDF / Source Control Totals** (by policy period, page subtotal, and grand total for Claim Count, Paid, Case Reserve, ALAE, Recoveries, and Total Incurred) as blue-font inputs.
- Reconcile via live Excel `COUNTA` / `SUM` / `SUMIFS` formulas over `01_Claim_Listing`:
  - `Variance = Extracted_Formula_Sum - Carrier_Control_Total` -> `Status = IF(ABS(Variance)<0.01, "PASS", "FAIL - INVESTIGATE")`.
  - Include data-hygiene checks: zero duplicate `Claim_ID + Valuation_Date` rows, `Date_of_Loss <= Report_Date`, and zero row-level incurred mismatches.

### 3. 100% Formula-Driven Experience Tabs (Zero Hardcoded Summaries, Zero PivotTables)
Every cell in all four experience sheets MUST use live Excel formulas (`COUNTIFS`, `SUMIFS`, `IFERROR`, `LARGE`, `INDEX`/`MATCH`)—**never** paste static summary numbers or PivotTables:
1. **`03_Summary_By_Year`:** Claim Count, Open Count, Closed-Without-Pay Count, Paid Loss, Case Reserve, Total Incurred, Capped Incurred, Average Non-Zero Severity, and `% of Total Incurred`—plus a bottom `SUM` check tying to `01_Claim_Listing`.
2. **`04_Summary_By_Peril`:** Identical dynamic `COUNTIFS`/`SUMIFS` breakdown across `Standard_Peril`.
3. **`05_Summary_By_Location`:** Identical dynamic `COUNTIFS`/`SUMIFS` breakdown by `Region_State` / `Location_Site`.
4. **`06_Largest_Losses`:** Dynamic `Top 10` claims ranked via `LARGE` + tie-breaker helper + `INDEX`/`MATCH`, alongside an interactive `Large_Loss_Cap` input cell calculating **Excess Incurred** (`=MAX(0, Formula_Total_Incurred - Large_Loss_Cap)`).

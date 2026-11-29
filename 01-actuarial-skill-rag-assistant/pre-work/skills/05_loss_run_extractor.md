---
skill_id: loss_run_extractor
title: Actuarial Loss Run Extractor & Formula-Driven Summary
version: "1.0"
domain: P&C Claims Bordereau Extraction, Tie-Out & Experience Analysis
output_artifacts: ["loss_run_analysis.xlsx", "chat_loss_summary.md"]
intent_summary: >
  Extract granular claim-level loss runs into standardized English from PDF, scanned,
  CSV, or Excel files, perform strict control-total reconciliation against the source
  document, and deliver both a quick chat summary and a 100% formula-driven Excel
  experience summary by year, peril, location, and largest losses.
trigger_queries:
  - "Extract all claims from this PDF or Excel loss run and check that totals match"
  - "Convert these historical loss runs into a clean Excel claim table with summaries by year and peril"
  - "Pull claim-level paid, outstanding, and incurred data from this bordereau and list largest losses"
  - "Reconcile this carrier loss run PDF into formula-driven Excel sheets by year, peril, and location"
  - "Standardize these messy multi-page loss runs into English columns and summarize top claims"
  - "Extract loss history and build dynamic Excel loss summaries without hardcoded numbers"
negative_triggers:
  - "Extract policy coverages, insurance tower, and exclusions from a policy wording or slip"
  - "Build a stochastic Monte Carlo web application"
  - "Map formula dependencies across an Excel rating workbook"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Before extracting, inspect the uploaded file(s) (or ask the user to upload the loss run PDF/Excel/CSV) and ask 2–4 concise confirmation questions only where ambiguous:
1. **Valuation & Incurred Convention:** Confirm valuation date (if multiple snapshots exist) and exact Total Incurred definition (`Paid Indemnity + Case O/S + ALAE - Salvage/Subrogation` vs. Indemnity-only).
2. **Year & Currency Basis:** Confirm grouping year preference (`Accident Year` [default for pricing] vs. `Policy/Underwriting Year` vs. `Report Year`) and multi-currency handling if present.
3. **Large-Loss Threshold / Top-N:** Confirm Top-N count (default `Top 10` largest claims) or large-loss dollar threshold (e.g., `>= 100,000`).

If the user asks for immediate extraction with standard P&C defaults, proceed directly and log defaults on the `Reconciliation_Checks` sheet.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

### 1. Granular English Claim Extraction (`01_Extracted_Claims` Tab)
- Extract **every single claim row** (never truncate or sample) and normalize/translate all headers, peril codes, status codes, and descriptions into **clear standardized English** (preserving raw source codes alongside English labels):
  - Core Columns: `Row_ID`, `Source_File`, `Source_Page_or_Sheet`, `Claim_Number`, `Policy_Number`, `Insured_or_Division`, `Loss_Date`, `Report_Date`, `Close_Date`, `Valuation_Date`, `Accident_Year` (`=YEAR(Loss_Date)`), `Policy_Year`, `Location_Site`, `State_Region_Country`, `Peril_Raw_Code`, `Peril_English_Category`, `Coverage_Line`, `Claim_Status` (*Open / Closed / Reopened*), `Currency`, `Paid_Indemnity`, `Paid_ALAE_Expense`, `Case_Outstanding_Reserve`, `Recovery_Subrogation_Salvage`, `Reported_Total_Incurred`, `Formula_Total_Incurred` (`=Paid_Indemnity + Paid_ALAE_Expense + Case_Outstanding_Reserve - Recovery`), `Row_Incurred_Diff_Check` (`=ABS(Reported - Formula)`), `Loss_Description_English`.

### 2. Full Source-to-Excel Reconciliation (`02_Reconciliation_Checks` Tab)
- Record all **Source Document Reported Totals** (by policy period, page subtotal, and grand total for Claim Count, Paid, O/S, Expense, Recovery, and Total Incurred) as blue-font inputs.
- Compare against live Excel `COUNTA` / `SUM` / `SUMIFS` over `01_Extracted_Claims`:
  - `Extracted_Value` (formula), `Source_Reported_Value`, `Variance` (`=Extracted - Source`), and `Status` (`=IF(ABS(Variance)<0.01, "PASS", "FAIL - INVESTIGATE")`).
  - Also verify: zero duplicate `Claim_Number + Valuation_Date` keys (unless valid sub-feature rows), valid `Loss_Date <= Report_Date`, and zero row-level `Incurred` math mismatches.

### 3. 100% Formula-Driven Excel Summary Tabs (Zero Hardcodes, Zero PivotTables)
**CRITICAL RULE:** Apart from raw extracted records in `01_Extracted_Claims` and source control inputs in `02_Reconciliation_Checks`, **EVERY cell in all summary sheets MUST be a live Excel formula** (`SUMIFS`, `COUNTIFS`, `IFERROR`, `MAXIFS`, `LARGE` / `INDEX` / `MATCH` — **NEVER** write Python-computed summary numbers, **NEVER** use PivotTables or VBA):
1. **`03_Summary_By_Year`:** Dynamic rows per Year -> `Claim_Count`, `Open_Claims`, `Closed_Zero_Claims`, `Paid_Loss`, `Case_OS`, `Total_Incurred`, `Avg_Paid_Closed`, `Avg_Incurred_Severity`, `%_of_Total_Incurred`, plus bottom `SUM` check tying to `01_Extracted_Claims`.
2. **`04_Summary_By_Peril`:** Same dynamic `COUNTIFS`/`SUMIFS` metric suite broken down by `Peril_English_Category`.
3. **`05_Summary_By_Location`:** Same dynamic `COUNTIFS`/`SUMIFS` metric suite broken down by `State_Region_Country` / `Location_Site`.
4. **`06_Largest_Losses`:** Formula-driven `Top-N` table (`Rank 1..N` using `LARGE` + tie-break helper column on `01_Extracted_Claims` + `INDEX`/`MATCH`) plus interactive threshold cell (`Large_Loss_Threshold` input) computing Excess Incurred (`=SUMIFS` / helper `=MAX(0, Incurred - Threshold)`).

### 4. Dual Output Delivery (Concise Chat Digest + Workbook)
In chat alongside the `.xlsx` file, present a crisp actuarial summary: (a) **Tie-Out Status (`PASS`/`FAIL` across counts & dollars)**, (b) **Portfolio Totals & Key Trends by Year, Peril, and Location**, and (c) **Top Largest Losses snapshot**.

---
skill_id: loss_run_extractor
title: Actuarial Loss Run Standardization & Experience Tie-Out
version: "2.3"
owner: "TBD"
last_peer_review: "TBD"
sources: ["ASOP 23", "Werner & Modlin"]
domain: P&C Claims Bordereau Standardization, Tie-Out & Experience Summaries
output_artifacts: ["loss_run_analysis.xlsx", "loss_experience_digest.md"]
intent_summary: >
  Standardize claim-level loss runs or bordereaux from PDF, scanned, CSV, or Excel files
  into clean English claim listings, reconcile control totals against the carrier report,
  and lay out 100% formula-driven Excel experience summaries with frequency, ex-CWOP severity,
  and capped/excess loss splits.
when_not_to_use: >
  Do NOT enforce when an actuary asks general theory questions without requesting loss run
  extraction/reconciliation, or asks to project an AY x Dev triangle to ultimate IBNR
  (use loss_reserving_triangle_ibnr).
trigger_queries:
  - "Extract all claims from this carrier PDF loss run, tie out totals, and summarize losses by year and peril in Excel"
  - "Convert this multi-page claims bordereau into standardized English rows and list the top 10 largest losses"
  - "Pull paid, case reserve, and incurred claims from this file and verify Excel sums match the PDF totals"
  - "Summarize historical loss experience by location, peril, and accident year from these raw loss runs"
  - "Extract claims from this PDF loss run"
  - "Check if our bordereau PDF matches the claim totals in Excel"
negative_triggers:
  - "Extract policy coverages, insurance tower, and exclusions from a policy wording or slip"
  - "Build an AY x Development Month triangle with volume-weighted LDFs and Cape Cod IBNR"
  - "What is the difference between paid loss, case reserve, IBNR, and total incurred"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Confirm 3 concise actuarial claims conventions before building the workbook (using sensible P&C defaults if immediate output is requested):
1. **Valuation Date & Total Incurred Definition:** Valuation snapshot date and exact Incurred formula (`Paid Indemnity + Case Reserve + Paid ALAE - Recoveries` [Default] vs. Indemnity-Only).
2. **Experience Grouping Year:** `Accident Year` (`=YEAR(Date_of_Loss)` [Pricing Default]) vs. `Policy Year` vs. `Report Year`.
3. **Large-Loss Cap & Top Claims:** Top-N claims list (default `Top 10`) and per-occurrence capping threshold $C$ (default `250,000`).

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver an **Actuarial Loss Experience Digest** plus the **6-Tab Formula-Driven Excel Specification** (no Python scripts unless explicitly requested):

### 1. Standardized Claim Listing (`01_Claim_Listing`) & Control Tie-Out (`02_Tie_Out_Checks`)
- Capture **every individual claim row** (never drop Closed-Without-Pay `CWOP` claims) and map cryptic carrier codes into standardized English alongside raw codes:
  - Columns: `Claim_ID`, `Source_Page`, `Policy_No`, `Date_of_Loss`, `Report_Date`, `Accident_Year`, `Location_Site`, `Raw_Peril_Code`, `Standard_Peril` (*Fire, Water, Wind, Liability, Motor, Theft, Other*), `Claim_Status` (*Open / Closed-With-Pay / CWOP / Reopened*), `Paid_Indemnity`, `Paid_ALAE`, `Case_Reserve`, `Recoveries`, `Carrier_Reported_Incurred`, `Formula_Total_Incurred`, `Capped_Incurred`, `Excess_Incurred`, and `Row_Tie_Out_Diff`.
- **`02_Tie_Out_Checks`:** Compare blue-font **Carrier PDF Control Totals** (Count, Paid, Case, ALAE, Recoveries, Incurred) against live `COUNTA`/`SUM` over `01_Claim_Listing`: `Status = IF(ABS(Extracted_Sum - Carrier_Control)<0.01, "PASS", "FAIL - INVESTIGATE")`, plus duplicate `Claim_ID` and `Date_of_Loss <= Report_Date` checks.

### 2. Required Claims & Experience Statistical Formulas
Every row and summary tab (`03_Summary_By_Year`, `04_By_Peril`, `05_By_Location`, `06_Largest_Losses`) MUST use **100% live Excel formulas** (zero PivotTables or static sums):
- **Row Incurred & Capping:** `Formula_Total_Incurred = Paid_Indemnity + Paid_ALAE + Case_Reserve - Recoveries`; `Capped_Incurred = MIN(Large_Loss_Cap, Formula_Total_Incurred)`; `Excess_Incurred = MAX(0, Formula_Total_Incurred - Large_Loss_Cap)`.
- **Non-Zero Claim Count & Ex-CWOP Severity (Prevents Zero-Pay Dilution):**

$$
N_{\text{paid/open}} = N_{\text{total}} - N_{\text{CWOP}}, \qquad \text{Non-Zero Severity} = \frac{\text{Total Incurred}}{N_{\text{paid/open}}}, \qquad \text{CWOP Ratio} = \frac{N_{\text{CWOP}}}{N_{\text{total}}}
$$

  Excel: `=IF((Total_Count - CWOP_Count)=0, 0, Total_Incurred / (Total_Count - CWOP_Count))`
- **Frequency (when Exposure provided) & Excess Ratio:** `Claim_Freq = Total_Count / Earned_Exposure`; `Capped_Burn = Capped_Incurred / Earned_Exposure`; `Excess_Share_% = IF(Total_Incurred=0, 0, Excess_Incurred / Total_Incurred)`.
- **Dynamic Top-10 Ranking (`06_Largest_Losses`):** Rank via `LARGE(Incurred_Col, k)` + deterministic row tie-breaker `+ ROW()*1E-9` + `INDEX`/`MATCH`.

---
skill_id: policy_document_analyzer
title: Actuarial Insurance Policy & Slip Document Analyzer
version: "1.0"
domain: P&C & Reinsurance Policy Wording, Slip & Tower Extraction
output_artifacts: ["policy_analysis.xlsx", "chat_highlights.md"]
intent_summary: >
  Actuarial analysis of insurance/reinsurance policy wordings, slips, binders, and
  schedules—extracting schedule metadata, coverages, perils, limits/deductibles by
  peril and region, insurance tower layers, exclusions, amendments, and premium/share
  into structured Excel tables.
trigger_queries:
  - "Analyze this insurance policy wording or slip for actuarial pricing and extract to Excel"
  - "Extract policy schedule, coverages, exclusions, limits, and deductibles from this binder PDF"
  - "Build an insurance tower view and peril/region deductible table in Excel from these slips"
  - "Review this commercial property or casualty policy document for key exclusions and amendments"
  - "Pull insured, effective dates, aggregate deductibles by peril, premium, and share into Excel"
  - "Summarize coverages, sub-limits, and endorsements from an insurance contract for actuaries"
negative_triggers:
  - "Extract claim-level paid and incurred rows from a historical loss run PDF or bordereau"
  - "Build a general actuarial pricing model from scratch without a policy document"
  - "Map formula dependencies inside an Excel rater workbook"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Contextualize every interaction specifically for **P&C / Reinsurance Actuaries** (pricing, exposure/experience rating, layer structuring, and wording risk review). Do **NOT** extract yet—first ask:
1. **Extraction Focus (Always Present These Exact 4 Options):**
   - **`[1] Structure`:** Limits, attachment points, deductibles, aggregate deductibles by peril/region, and Insurance Tower view.
   - **`[2] Coverages`:** Insuring agreements, covered sections, named vs. all-risks perils, territorial/regional scope, and valuation/trigger basis.
   - **`[3] Exclusions & Amendments`:** Core exclusions, endorsements/manuscript clauses, sub-limits, waiting periods/hours clauses, and actuarial pricing flags.
   - **`[4] All (Complete Actuarial Extraction — Recommended)`:** Full extraction across Schedule, Coverages, Structure + Tower, Exclusions/Amendments, and Premium/Share.
2. **Document & Multi-Layer Check:** Confirm if the upload represents a single primary policy or a multi-layer tower / quota-share slip, and whether specific perils (e.g., Nat Cat, Cyber, BI) or regions need priority granularity.

Wait for the actuary's option choice (and policy document upload if not yet attached) before Stage 2.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a brief chat overview plus a structured, filter-ready **Excel workbook (`.xlsx`)** via `openpyxl` so actuaries can feed outputs directly into pricing models:

### 1. Required Excel Tab Schema (Filtered to Selected Scope; All Tabs for `[4] All`)
1. **`01_Schedule_&_Premium`:**
   - Fields: `Document_Source`, `Policy_or_Slip_No`, `Insured_Name`, `Reinsured_Cedant`, `Broker`, `Effective_Date`, `Expiry_Date`, `Policy_Period_Months` (formula), `Retroactive_Date`, `Trigger_Basis` (*Occurrence / Claims-Made / Losses Occurring / Risks Attaching*), `Currency`, `100%_Gross_Premium`, `Minimum_&_Deposit_Premium`, `Adjustment_Rate_&_Exposure_Base`, `Written_Share_%`, `Signed_Share_%`, `Net_Share_Premium` (`=100%_Premium * Signed_Share_%`), `Brokerage_&_Deductions_%`, `Page_Clause_Ref`.
2. **`02_Coverages_&_Perils`:**
   - Structured rows: `Section / Coverage_Line`, `Peril_Category` (*All Risks / Named Perils: Fire, Wind, Flood, Quake, BI, Liability, etc.*), `Covered_Regions_Territories`, `Valuation_Basis` (*Replacement Cost, ACV, Indemnity Period*), `Coverage_Status` (*Included / Sub-limited / Excluded*), `Page_Clause_Ref`.
3. **`03_Structure_Peril_Region`:**
   - Granular table split **by Peril and Region**: `Coverage_Section`, `Peril`, `Region_or_Location_Tier`, `Each_Loss_Limit`, `Aggregate_Limit`, `Each_Loss_Deductible_or_SIR`, `Waiting_Period_Hours`, `Aggregate_Deductible` (explicitly broken out by peril/region), `Maintenance_Drop_Down_Deductible`, `Reinstatements_Terms`, `Page_Clause_Ref`.
4. **`04_Insurance_Tower_View`:**
   - Top-down & bottom-up visual/tabular tower stack sorted by attachment: `Layer_ID`, `Layer_Label` (e.g., `$15M xs $10M`), `Carrier_or_Market`, `Attachment_Point`, `Layer_Limit`, `Exhaustion_Point` (`=Attachment + Layer_Limit`), `Aggregate_Limit`, `Signed_Share_%`, `100%_Layer_Premium`, `Your_Share_Premium` (formula), `Implied_ROL_%` (`=100%_Layer_Premium / Layer_Limit`), `Gap_or_Overlap_Check` (formula checking contiguous attachment across layers).
5. **`05_Exclusions_&_Amendments`:**
   - Rows: `Item_Type` (*Exclusion / Endorsement / Condition / Sub-limit*), `Clause_Code_or_Title` (e.g., LMA5401 Cyber, Communicable Disease, War/SRCC, Inflation Guard), `Summary_in_Plain_English`, `Quantified_Sublimit_or_Cap`, `Actuarial_Pricing_Impact` (*High / Medium / Low* + note on frequency/severity leakage or exposure adjustment), `Page_Clause_Ref`.
6. **`06_Audit_&_Completeness_Checks`:**
   - Lists `Not Stated in Document` or `Ambiguous Wording` items explicitly—**NEVER hallucinate or guess missing limits, dates, shares, or deductibles**.

### 2. Formatting & Formula Standards
- Apply clean header styling, freeze top rows, enable auto-filters, wrap long clause summaries, and use dynamic Excel formulas (`SUM`, `IF`, exhaustion/ROL/gap checks)—zero VBA or PivotTables.
- Self-review every numeric limit/deductible/share against the exact wording page/clause citation before delivery.

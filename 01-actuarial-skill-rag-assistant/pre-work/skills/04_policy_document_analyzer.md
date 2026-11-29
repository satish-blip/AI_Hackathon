---
skill_id: policy_document_analyzer
title: Actuarial Insurance Policy, Slip & Tower Analyzer
version: "2.0"
domain: P&C & Reinsurance Policy Wording, Slip & Tower Review
output_artifacts: ["policy_analysis.xlsx", "actuarial_slip_summary.md"]
intent_summary: >
  Review insurance and reinsurance slips, binders, and policy wordings for pricing
  actuaries—tabulating schedule terms, covered perils, deductibles by peril and region,
  multi-layer insurance towers, exclusions, and premium/share into Excel-ready tables.
when_not_to_use: >
  Do NOT enforce when an actuary asks a pure conceptual treaty question (e.g., how hours
  clauses or reinstatements work in theory) without asking to review or extract terms
  from a policy, slip, or binder.
trigger_queries:
  - "Analyze this insurance policy wording or slip for actuarial pricing and extract to Excel"
  - "Extract policy schedule, coverages, exclusions, limits, and deductibles from this binder PDF"
  - "Analyze a multi-layer commercial property slip and extract the insurance tower and peril/region deductibles to Excel"
  - "Review this commercial property or casualty policy document for key exclusions and amendments"
  - "Pull insured, effective dates, aggregate deductibles by peril, premium, and share into Excel"
  - "Summarize coverages, sub-limits, and endorsements from an insurance contract for actuaries"
negative_triggers:
  - "Extract claim-level paid and incurred rows from a historical loss run PDF or bordereau"
  - "Build a general actuarial pricing model from scratch without a policy wording or slip"
  - "How do hours clauses and reinstatements affect catastrophe XoL layer pricing in theory"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Frame the review specifically for **P&C & Reinsurance Pricing Actuaries**. First confirm:
1. **Actuarial Review Scope (Present These 4 Options):**
   - **`[1] Layer Structure & Deductibles`:** Occurrence/aggregate limits, attachment points, peril/region deductibles, waiting periods, and Insurance Tower stack.
   - **`[2] Coverages & Perils`:** Insuring clauses, covered sections, All-Risks vs. Named Perils, territories, trigger basis, and valuation basis.
   - **`[3] Exclusions, Sub-Limits & Endorsements`:** Key exclusions, manuscript clauses, sub-limits, hours clauses, and pricing leakage flags.
   - **`[4] Complete Actuarial Slip Review (Recommended)`:** Full review across Schedule, Coverages, Peril/Region Structure, Tower View, and Exclusions.
2. **Placement Structure:** Confirm whether the contract is a single primary policy, a multi-layer excess tower, or a quota-share/reinsurance treaty, and note priority perils (e.g., Nat Cat, Flood, Cyber, BI).

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a concise **Actuarial Slip Highlights Summary** plus structured, filter-ready **Excel Extraction Tables** (no Python scripts unless explicitly requested):

### 1. Structured Actuarial Extraction Sheets (Filtered to Chosen Scope; All for `[4]`)
1. **`01_Schedule_&_Premium`:** Insured / Cedant, Broker, Policy/Slip Ref, Effective & Expiry Dates, Policy Period Months (formula), Retroactive Date, Trigger Basis (*Occurrence / Claims-Made / Losses Occurring / Risks Attaching*), Currency, `100%` Gross/M&D Premium, Exposure Adjustment Rate, Written & Signed Share `%`, **Signed Net Premium** (`=100%_Premium * Signed_Share_%`), Brokerage/Deductions `%`, and **Page/Clause Citation**.
2. **`02_Coverages_&_Perils`:** Coverage Section, Peril Group (*All Risks / Fire / Wind / Flood / Quake / BI / Liability*), Covered Territories, Valuation Basis (*Replacement Cost, ACV, Indemnity Period*), Coverage Status (*Included / Sub-Limited / Excluded*), and **Page/Clause Citation**.
3. **`03_Deductibles_By_Peril_&_Region`:** Split granularly **by Peril and Territory/Tier**: Coverage Section, Peril, Region/Tier, Each-Loss Limit, Aggregate Limit, Each-Loss Deductible/SIR, Waiting Period (Hours/Days), **Aggregate Deductible**, Drop-Down/Maintenance Deductible, Reinstatement Terms, and **Page/Clause Citation**.
4. **`04_Insurance_Tower_View`:** Sorted bottom-up by attachment: Layer Name (e.g., `15M xs 10M`), Participating Market, Attachment Point, Layer Limit, **Exhaustion Point** (`=Attachment + Limit`), Aggregate Limit, Signed Share `%`, `100%` Layer Premium, **Your Share Premium** (formula), **Implied Rate-on-Line** (`=100%_Layer_Premium / Layer_Limit`), and **Tower Continuity Check** (formula flagging any gap or overlap between adjacent layers).
5. **`05_Exclusions_&_Pricing_Impact`:** Clause Type (*Exclusion / Endorsement / Sub-Limit / Hours Clause*), Clause Title/Code (e.g., LMA Cyber, Communicable Disease, SRCC, Inflation Guard), Plain-English Summary, Sub-Limit Cap, and **Actuarial Pricing Impact** (*High / Medium / Low* note on frequency/severity exposure).
6. **`06_Missing_or_Ambiguous_Terms`:** Explicitly flag any silent, unstated, or ambiguous wording terms—**NEVER guess or invent missing limits, shares, dates, or deductibles**.

### 2. Actuarial Quality & Reconciliation Checks
- Ensure all calculated tower metrics (Exhaustion, Signed Premium, Implied ROL, Continuity Check) use live Excel formulas without PivotTables or macros, and verify every extracted figure carries an exact page or clause reference.

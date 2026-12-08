---
skill_id: policy_document_analyzer
title: Actuarial Insurance Policy, Slip & Tower Analyzer
version: "2.3"
owner: "TBD"
last_peer_review: "TBD"
sources: ["IUA / LMA Slip Standards", "CAS Reinsurance Pricing"]
domain: P&C & Reinsurance Policy Wording, Slip & Tower Review
output_artifacts: ["policy_analysis.xlsx", "actuarial_slip_summary.md"]
intent_summary: >
  Review insurance and reinsurance slips, binders, and policy wordings for pricing
  actuaries—tabulating schedule terms, covered perils, deductibles by peril and region,
  multi-layer insurance towers, exclusions, coinsurance, and reinstatement math into Excel tables.
when_not_to_use: >
  Do NOT enforce when an actuary asks a pure conceptual treaty question without a policy/slip
  or asks to price an XoL layer from historical claims and ILFs (use reinsurance_treaty_xol_pricing).
trigger_queries:
  - "Read this property catastrophe slip PDF and extract the insurance tower, limits, and exclusions to Excel"
  - "Analyze a multi-layer commercial property slip and extract the insurance tower and peril/region deductibles to Excel"
  - "Analyze this commercial liability policy wording for coverages, amendments, and aggregate deductibles by peril"
  - "Pull insured name, effective dates, signed share, premium, and regional sub-limits from this binder into Excel"
  - "Review our reinsurance contract PDF for actuaries and tabulate exclusions and layer attachments"
  - "Summarize deductibles and exclusions from the casualty wording for underwriters"
negative_triggers:
  - "Extract claim-level paid and incurred rows from a historical loss run PDF or bordereau"
  - "Price a 10M xs 5M excess-of-loss treaty layer using historical burn and ILF exposure curves"
  - "How do hours clauses and reinstatements affect catastrophe XoL layer pricing in theory"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Frame the review specifically for **P&C & Reinsurance Pricing Actuaries**. First confirm:
1. **Actuarial Review Scope (Present These 4 Options):**
   - **`[1] Layer Structure & Deductibles`:** Occurrence/aggregate limits, attachments, peril/region deductibles, waiting periods, and Insurance Tower stack.
   - **`[2] Coverages & Perils`:** Insuring clauses, All-Risks vs. Named Perils, territories, trigger basis, and valuation/coinsurance basis.
   - **`[3] Exclusions, Sub-Limits & Endorsements`:** Key exclusions, manuscript clauses, sub-limits, hours clauses, and pricing leakage flags.
   - **`[4] Complete Actuarial Slip Review (Recommended)`:** Full extraction across all 6 structured tabs below.
2. **Placement Structure:** Primary policy, multi-layer excess tower, or reinsurance treaty, plus priority perils (Nat Cat, Flood, Cyber, BI).

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a concise **Actuarial Slip Highlights Summary** plus filter-ready **Excel Extraction Tables** (no Python scripts unless explicitly requested):

### 1. Six Structured Actuarial Extraction Tabs (All Included for `[4]`)
1. **`01_Schedule_&_Premium`:** Insured/Cedant, Broker, Slip Ref, Effective/Expiry, Policy Months (`=ROUND((Expiry-Effective)/30.4375,1)`), Retro Date, Trigger (*Occurrence / Claims-Made / Losses Occurring / Risks Attaching*), Currency, `100%` Gross/M&D Premium, Written & Signed Share `%`, **Signed Gross Premium**, Brokerage/Deductions `%`, **Signed Net Premium**, and **Page/Clause Citation**.
2. **`02_Coverages_&_Perils`:** Coverage Section, Peril Group, Territories, Valuation (*RCV / ACV / BI Indemnity Months*), Coinsurance `%`, Status (*Included / Sub-Limited / Excluded*), and **Citation**.
3. **`03_Deductibles_By_Peril_&_Region`:** Granularly split **by Peril × Territory/Tier**: Each-Loss Limit, Aggregate Limit, Each-Loss Deductible/SIR, Waiting Period (Hours/Days), **Annual Aggregate Deductible (`AAD`)**, Drop-Down/Maintenance Deductible, and **Citation**.
4. **`04_Insurance_Tower_View`:** Sorted bottom-up: Layer Name (`15M xs 10M`), Market, Attachment $A$, Layer Limit $L$, Exhaustion, Aggregate Limit, Signed Share `%`, `100%` Layer Premium, Share Premium, Implied ROL, Reinstatement Terms, and Continuity Check.
5. **`05_Exclusions_&_Pricing_Impact`:** Clause Type, Code/Title (e.g., LMA Cyber, Communicable Disease, SRCC, Hours Clause), Sub-Limit Cap, and **Actuarial Pricing Impact** (*High / Med / Low*).
6. **`06_Missing_or_Ambiguous_Terms`:** Flag silent/ambiguous wording terms explicitly—**NEVER guess unstated limits, shares, or deductibles**.

### 2. Required Policy & Tower Calculation Formulas
- **Exhaustion & Continuity Gap Check (Row $k$ vs. $k-1$):** `Exhaustion = Attachment + Layer_Limit`; `Continuity_Status = IF(Attachment_k = Exhaustion_{k-1}, "CONTINUOUS", IF(Attachment_k > Exhaustion_{k-1}, "GAP FLAG", "OVERLAP FLAG"))`.
- **Signed Net Premium & Implied Rate-on-Line (`ROL`):**

$$
\text{Signed Net Prem} = P_{100\%} \times s_{\text{signed}} \times (1 - d_{\text{brok}}), \qquad \text{ROL} = \frac{P_{100\%}}{L}, \qquad \text{Max Aggregate Exhaustion} = L \times (1 + K_{\text{reinst}})
$$

- **Pro-Rata Reinstatement Premium & Coinsurance Recovery Formulas:**

$$
\text{Reinst Prem}(Y) = \frac{\min(L, Y)}{L} \times P_{100\%} \times c_{\text{reinst}}, \qquad \text{Coinsurance Factor} = \min\left(1, \frac{\text{Declared Value}}{\text{Coins}\% \times \text{Full Insurable Value}}\right)
$$

  *(100% live Excel formulas; zero PivotTables or hardcoded tower metrics; every row cites exact slip page/clause.)*

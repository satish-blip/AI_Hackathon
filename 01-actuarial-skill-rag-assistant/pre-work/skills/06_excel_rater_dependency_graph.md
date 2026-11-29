---
skill_id: excel_rater_dependency_graph
title: Actuarial Excel Rater Lineage & One-Way Sensitivity Auditor
version: "2.0"
domain: P&C Rater & Rating Model Lineage, Factor Mapping & One-Way Rate Sensitivity
output_artifacts: ["rater_audit_blueprint.md", "rater_lineage_register.xlsx"]
intent_summary: >
  Audit an existing Excel actuarial rater or rating model (.xlsx) to catalog rating factors,
  trace lookup table and calculation lineage from base rate to final charged premium, flag
  hardcoded formula constants, and isolate one-at-a-time (ceteris paribus) premium sensitivity.
when_not_to_use: >
  Do NOT enforce this deliverable template when an actuary asks for a general onboarding
  plan to understand a rater, or asks for high-level sign-off governance checks without
  requesting a factor dependency map or one-way sensitivity audit on a rater workbook.
trigger_queries:
  - "Map the formula dependency flow across our Excel actuarial rater"
  - "Map how changing the deductible or territory relativity one at a time impacts final charged premium in our Excel rater"
  - "Show rating factors, lookup table relations, and one-way premium sensitivity in our rater spreadsheet"
  - "Audit our Excel pricing rater for factor lineage, caps/collars, and hardcoded magic numbers"
  - "Trace how each rating input impacts final charged premium holding all other factors constant"
  - "Catalog base rates, relativities, and premium steps across our motor or property Excel rater"
negative_triggers:
  - "Build a brand-new Excel calculation model from scratch"
  - "Extract policy wordings, exclusions, and limits from a PDF slip"
  - "Extract claim rows from a historical loss run PDF"
  - "Create an executive PowerPoint slide deck for underwriters"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Confirm 3 concise rater scoping questions before mapping the rater (requesting the `.xlsx` rater if needed):
1. **Target Premium Output Cell(s):** Confirm which output(s) to trace—e.g., **Technical / Uncapped Premium** vs. **Final Charged Premium (after Min Premium, Discretionary Discount, and Renewal Cap/Collar)**.
2. **Rater Audit Focus (Present These Options):**
   - **`[1] Rating Factor Inventory`:** Catalog of exposures, base rates, relativities, ILFs/deductible factors, expense loadings, and caps/floors.
   - **`[2] Table & Relativity Lineage`:** How risk inputs map through `VLOOKUP` / `XLOOKUP` / `INDEX-MATCH` rating tables into coverage sub-premiums.
   - **`[3] End-to-End Rating Flow & Formula Hygiene`:** Step-by-step calculation chain + audit flags for hardcoded constants or unused tables.
   - **`[4] One-Way (Ceteris Paribus) Rate Sensitivity`:** Marginal impact on final premium when changing **one factor at a time** holding all other inputs fixed.
   - **`[5] Complete 4-Part Rater Audit (Recommended)`**
3. **Sensitivity Test Range:** Confirm numeric sweep (default `-20%` to `+20%` on exposure/sums insured) and key categorical factor levels to test.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Present a clear, structured **Actuarial Rater Lineage & Sensitivity Blueprint** in plain pricing language (only build an interactive HTML explorer or Python script if the user explicitly asks for an app/code):

### 1. Part 1 — Rating Factor & Parameter Inventory
Classify every rater input and table parameter by its exact P&C pricing role:
- **Roles:** `Exposure Base` | `Base Rate` | `Multiplicative Relativity` | `ILF / Limit / Deductible Factor` | `Fixed Fee / Expense Loading` | `Minimum Premium / Renewal Cap / Collar`.
- Record Sheet & Cell/Named Range, Baseline Quote Value, Allowed Input Range, and Effective Table Version Date.

### 2. Part 2 — Lookup & Rating Step Lineage
Trace the exact rating algorithm step-by-step so any pricing actuary can replicate a quote by hand:
- **Standard P&C Rating Walk:** *Exposure × Base Rate -> × Risk/Territory/Peril Relativities -> × Deductible/ILF Factor -> + Fixed Fees / Expense Loadings (= Technical Premium) -> Apply Min Premium Floor, Underwriter Judgement Band & Renewal Rate-Change Cap/Collar (= Final Charged Premium)*.

### 3. Part 3 — Formula Governance & Hygiene Flags
Audit the rater's formulas for four common P&C pricing errors:
1. **Embedded "Magic Constants":** Hardcoded numbers buried inside formulas (e.g., `* 1.075` or `/ 0.85` instead of referencing a labeled assumption cell).
2. **Lookup Boundary Risks:** Approximate `VLOOKUP(..., TRUE)` or unguarded `INDEX/MATCH` without `IFERROR` or out-of-band referral flags.
3. **Orphan / Stale Rating Tables:** Factor tables sitting in the workbook that no active formula references.
4. **Volatile or Circular Links:** `OFFSET`, `INDIRECT`, or external file paths that break audit reproducibility.

### 4. Part 4 — One-Way (*Ceteris Paribus*) Premium Sensitivity
Hold **every other risk characteristic fixed at baseline** and vary **one factor $x_i$ at a time**:
$$\Delta \text{Premium}(x_i) = \text{Premium}(x_i,\, \mathbf{x}_{-i}^{\text{base}}) - \text{Premium}(x_i^{\text{base}},\, \mathbf{x}_{-i}^{\text{base}})$$
Classify each factor's marginal behavior clearly for underwriters and reviewers:
- **Pure Multiplicative Pass-Through:** $+10\%$ relativity shift causes an exact $+10\%$ premium change.
- **Diluted / Additive Response:** Elasticity $< 1.0$ due to fixed policy fees or non-proportional expenses.
- **Clipped / Flatlined Regime:** Factor change produces **$0$ premium movement** because the quote hits a **Minimum Premium floor** or **Renewal Cap/Collar**—flagging potential rate-adequacy leakage.

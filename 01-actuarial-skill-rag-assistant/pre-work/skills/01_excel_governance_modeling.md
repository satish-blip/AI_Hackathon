---
skill_id: excel_governance_modeling
title: Governance-Driven Actuarial Account Pricing & Excel Modeling
version: "2.2"
domain: P&C Account Experience Pricing, Commercial Spreadsheets & Formula Governance
output_artifacts: [".xlsx", "excel_model_blueprint.md"]
intent_summary: >
  Design or build audit-ready P&C account pricing models, fleet/property experience rating
  calculators, and governed actuarial Excel workbooks with strict left-to-right Inputs-Calculations-Outputs
  separation, 100% live Excel formulas, standard color coding, and automated PASS/FAIL checks.
when_not_to_use: >
  Do NOT enforce for conceptual formula questions, high-level governance reviews without
  an Excel build, or loss development triangles / IBNR reserving (use loss_reserving_triangle_ibnr).
trigger_queries:
  - "Make a plan to build an Excel pricing model for a large account or commercial fleet"
  - "Build a clean Excel pricing sheet with Inputs, Calculations, and Outputs tabs and no PivotTables"
  - "Set up an exposure rating calculator in Excel following left-to-right governance without VBA"
  - "Turn my pricing assumptions into an auditable Excel model with a formula implementation guide"
  - "Help me build an Excel sheet to project quarterly attritional losses for management"
  - "Convert these actuarial assumptions into a clean, auditable Excel calculator without macros"
negative_triggers:
  - "Build an incurred loss triangle with age-to-age LDFs and Bornhuetter-Ferguson IBNR"
  - "Trend and develop 5 years of historical losses to ultimate using link ratios and CDFs"
  - "Extract coverages, insurance tower, and exclusions from a policy wording PDF"
  - "Extract claim rows from a PDF loss run and reconcile totals"
  - "Map rating factor dependencies or one-way sensitivity inside an Excel rater"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Pause before laying out the full workbook and confirm 4 concise actuarial choices (offering practical options + a recommended default):
1. **Pricing Objective & Grain:** Target output (technical account premium, exposure-adjusted burning cost, attritional projection, or fleet rate) and row grain (policy year, coverage section, or vehicle/location schedule).
2. **Exposure & Loss Basis:** Exposure measure (TIV, turnover, payroll, vehicle-years), historical exposure indexation, and paid vs. incurred claims basis.
3. **Trending, Capping & Loading Rules:** Loss trend rate $\tau$ & mid-point convention, per-occurrence basic-limit cap + ILF excess load, and variable expense / target profit loading.
4. **Workbook Layout:** 5-tab left-to-right (`00_Notes -> 01_Inputs -> 02_Calculations -> 03_Pricing_Summary -> 04_Control_Checks` [Recommended]) vs. compact single-sheet blocks.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Present an actuary-ready **Excel Workbook Blueprint** with sheet architecture, exact actuarial & Excel formulas, worked numerical check, and reconciliation controls (no Python/VBA scripts unless explicitly requested):

### 1. Left-to-Right 5-Tab Architecture & Color Standard
1. **`00_Notes_&_SignOff`:** Purpose, valuation date, assumptions sign-off log, color legend, and Formula Guide.
2. **`01_Inputs`:** Single source of truth for historical losses, exposures, trend $\tau$, basic-limit cap, ILFs, Cat load, and expenses (**Blue font `#0000FF`**, soft fill `#EDF4FF`; entered once, zero duplicate hardcodes).
3. **`02_Calculations`:** Left-to-right stepwise columns (**Black font `#000000`**; split formulas `> 3` nesting levels into helper columns).
4. **`03_Pricing_Summary`:** Executive rate walk & sensitivity table linked via **Green cross-sheet links (`#008000`)**; bold grey totals (`#F2F4F7`).
5. **`04_Control_Checks`:** Centralized status banner `=IF(COUNTIF(Check_Range,"FAIL")=0,"PASS","FAIL")` (**Zero PivotTables, zero VBA/macros, zero pasted static totals**).

### 2. Required Actuarial & Statistical Calculation Formulas
Every pricing sheet MUST implement and document these exact formulas:
- **On-Level Exposure (`OL_Exp`):** `= Raw_Exposure * (1 + Exposure_Inflation)^(Proj_MidDate - Hist_MidDate)/365.25`
- **Mid-Point Loss Trend Factor:** $T_y = (1 + \tau)^{(t_{\text{proj}} - t_y)}$, Excel `=(1 + Loss_Trend)^((Proj_Midpoint - AY_Midpoint)/365.25)`
- **Trended Basic-Limit Capped Loss:** Apply trend *before* capping to capture leveraged trend: `=MIN(Basic_Limit_Cap, Raw_GroundUp_Loss * Trend_Factor)`
- **Capped Burning Cost & Excess / Cat Loading:**

$$
\text{Tech Loss Cost} = \frac{\sum_y \text{Capped Ult Loss}_y}{\sum_y \text{OL\_Exp}_y} \times \text{ILF}(L_{\text{pol}}, B_{\text{cap}}) + \text{Cat\_Load}
$$

  Guarded Excel division: `=IF(SUM(OL_Exp)=0, 0, (SUM(Capped_Ult_Loss)/SUM(OL_Exp)) * ILF_Factor + Cat_Load)`
- **Gross Technical Premium (Variable Expense $V$ & Target Profit/Contingency $Q$):**

$$
\text{Technical Premium} = \frac{\text{Expected Tech Loss} + \text{Fixed Expenses}}{1 - V - Q}
$$

  Excel: `=(Expected_Tech_Loss + Fixed_Expenses) / (1 - Var_Expense_Pct - Target_Profit_Pct)`

### 3. Mandatory Worked Spot-Check & `04_Control_Checks`
- Show a **1-row hand-verifiable numerical check** (e.g., `$400k` loss trended 3 yrs at $5\%$ $\to$ `$463,050`, capped at `$250k` basic limit, grossed up by `ILF = 1.28` and `1 - V - Q = 0.72`).
- Reconcile: (a) `SUM(01_Inputs)` matches `02_Calculations` raw totals, (b) `Capped_Loss <= Trended_Loss`, (c) `V + Q < 100%`, and (d) zero `#DIV/0!`, `#REF!`, or `#VALUE!` errors (`COUNTIF` error audit).

---
skill_id: loss_reserving_triangle_ibnr
title: Loss Triangulation, LDF Selection & IBNR Reserving Workbook
version: "2.2"
domain: P&C Loss Development Triangles, Link Ratios, Trending & Ultimate IBNR Reserving
output_artifacts: ["reserving_triangle_ibnr.xlsx", "reserving_methodology_note.md"]
intent_summary: >
  Structure and build formula-driven P&C loss development triangles (Accident Year x Development
  Age), age-to-age link ratio (LDF) and tail selections, loss trending to ultimate, and Chain-Ladder,
  Bornhuetter-Ferguson, and Cape Cod IBNR projections in governed Excel tabs.
when_not_to_use: >
  Do NOT enforce for purely conceptual questions comparing Chain-Ladder vs. Bornhuetter-Ferguson
  in theory without requesting a triangle, LDF table, ultimate projection, or reserving workbook.
trigger_queries:
  - "Build a clean Excel sheet to trend and develop 5 years of historical losses to ultimate"
  - "Create a formula-driven actuarial reserving workbook with color-coded inputs and reconciliation checks"
  - "Build an incurred claims triangle with volume-weighted LDFs, tail factor, and Bornhuetter-Ferguson IBNR"
  - "Set up an Accident Year x Development Month triangle with Chain-Ladder and Cape Cod ultimate projections"
  - "Project ultimate losses and IBNR by accident year using age-to-age link ratios and a tail factor in Excel"
  - "Construct paid and incurred loss triangles with LDF diagnostics and Actual vs Expected checks"
negative_triggers:
  - "Why does Chain-Ladder overreact on immature casualty cohorts compared to Bornhuetter-Ferguson?"
  - "When should I use Bornhuetter-Ferguson instead of Chain-Ladder on a volatile casualty portfolio?"
  - "Extract raw claim rows from a carrier PDF loss run"
  - "Analyze a commercial property slip PDF and extract the insurance tower"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Confirm 4 concise reserving & triangulation choices before laying out the workbook (with recommended defaults):
1. **Triangle Grain & Loss Basis:** Origin period (`Accident Year` [Default] vs. `Underwriting Year` / `Accident Quarter`), development interval (`12-24-36-...` months), and triangle basis (**Both Paid & Case-Incurred Side-by-Side** [Recommended]).
2. **LDF Averaging & Tail Method:** Candidate averages (`All-Yr Simple`, `Medial Ex-Hi/Lo`, `3-Yr & 5-Yr Volume-Weighted` [Default]) and tail factor rule (exponential decay fit vs. benchmark `1.00–1.05`).
3. **Ultimate & IBNR Methods:** Blend / compare **Chain-Ladder (`CL`)** on mature years with **Bornhuetter-Ferguson (`BF`)** and **Cape Cod (`Stanard-Bühlmann`)** on green immature cohorts.
4. **Pricing Trend Extension (if pricing ultimate burn):** Optional mid-AY to prospective policy-period loss trend rate $\tau$ and on-level earned premium (`EP`) column.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a crisp **Actuarial Reserving & Ultimate Loss Workbook Blueprint** with exact triangle layouts, Excel formulas, worked numerical check, and `PASS/FAIL` reconciliations (no Python/VBA code unless requested):

### 1. Six-Tab Left-to-Right Reserving Architecture (Zero PivotTables)
1. **`00_Notes_&_SignOff`:** Valuation date, triangle diagonal date, Cat/large-loss treatment, color standard (Blue inputs, Black formulas, Green links), and method selection log.
2. **`01_Triangle_Inputs`:** Cumulative Paid & Incurred `AY × Dev_Age` matrices, Earned Premium (`EP_i`), *a priori* `ELR_0`, and loss trend $\tau$.
3. **`02_Age_to_Age_&_LDFs`:** Individual link-ratio triangle $f_{i,d} = C_{i,d+1}/C_{i,d}$, multi-period LDF averages, selected $f_d$, Tail Factor $f_{\text{tail}}$, and cumulative `CDF_d`.
4. **`03_CL_BF_CapeCod_Ultimates`:** Cohort-by-cohort Ultimate Loss, Total IBNR, Pure IBNR (if Case split), and Selected Ultimate weightings (`w_CL`, `w_BF`, `w_CC`).
5. **`04_Trended_Ultimate_Summary`:** Ultimate Loss Ratio (`Ult / EP`), Trended Ultimate Loss Cost (for pricing), and Paid-to-Incurred (`P/I`) diagnostic ratios.
6. **`05_Control_&_AvE_Checks`:** Diagonal tie-outs, monotonicity/negative-IBNR flags, and Actual-vs-Expected emergence check.

### 2. Required Triangulation, LDF & IBNR Statistical Formulas
- **Individual Link Ratio & $k$-Year Volume-Weighted LDF (Age $d \to d+1$):**

$$
f_{i,d} = \frac{C_{i, d+1}}{C_{i, d}}, \qquad \bar{f}_d^{\text{VW}(k)} = \frac{\sum_{i=n-d-k+1}^{n-d} C_{i, d+1}}{\sum_{i=n-d-k+1}^{n-d} C_{i, d}}, \qquad \text{CDF}_d = f_{\text{tail}} \prod_{j \ge d} f_j^{\text{sel}}
$$

  Excel Volume-Weighted LDF: `=SUM(OFFSET_OR_INDEX_SLICE_NextCol) / SUM(CurrCol_MatchedRows)` (prefer explicit `INDEX` range `C2:INDEX(C:C, LastMatureRow)` over volatile `OFFSET`!).
  Excel Medial Avg (Ex-Min/Max): `=(SUM(Range) - MAX(Range) - MIN(Range)) / (COUNT(Range) - 2)`.
- **Chain-Ladder, Bornhuetter-Ferguson & Cape Cod (`Stanard-Bühlmann`) Ultimates (at latest age $d_i$ with `% Unreported` $q_i = 1 - 1/\text{CDF}_{d_i}$):**

$$
\hat{U}_{i}^{\text{CL}} = C_{i, d_i} \cdot \text{CDF}_{d_i}, \qquad \hat{U}_{i}^{\text{BF}} = C_{i, d_i} + \text{EP}_i \cdot \text{ELR}_0 \cdot \left(1 - \frac{1}{\text{CDF}_{d_i}}\right)
$$

$$
\text{ELR}_{\text{CC}} = \frac{\sum_j C_{j, d_j}}{\sum_j \left(\text{EP}_j / \text{CDF}_{d_j}\right)} \quad (\text{Used-Up Premium Ratio}), \qquad \hat{U}_{i}^{\text{CC}} = C_{i, d_i} + \text{EP}_i \cdot \text{ELR}_{\text{CC}} \cdot \left(1 - \frac{1}{\text{CDF}_{d_i}}\right)
$$

- **IBNR, Trended Ultimate & Actual-vs-Expected (`AvE`) Check:**

$$
\widehat{\text{IBNR}}_i = \hat{U}_i^{\text{sel}} - C_{i, d_i}^{\text{inc}}, \qquad \hat{U}_i^{\text{trend}} = \hat{U}_i^{\text{sel}} \cdot (1 + \tau)^{(t_{\text{proj}} - t_i)}, \qquad \text{Exp Emergence}_{i, \Delta t} = \widehat{\text{IBNR}}_{i, t_0} \cdot \frac{\text{CDF}_{d_1}^{-1} - \text{CDF}_{d_0}^{-1}}{1 - \text{CDF}_{d_0}^{-1}}
$$

### 3. Mandatory Worked Numerical Check & Reconciliation Controls
- Include a **3-row worked numerical example** (e.g., mature AY vs. immature 12-month AY with `CDF = 2.00`, `EP = 10M`, `ELR_0 = 65%`, `Emerged = 4.2M` $\implies \hat{U}_{\text{CL}} = 8.40\text{M}$ vs. $\hat{U}_{\text{BF}} = 7.45\text{M}$).
- Mandatory `PASS/FAIL` checks: (a) Latest diagonal sum matches `01_Triangle_Inputs` control total, (b) `Paid_Ult / Inc_Ult` convergence within tolerance (`[0.95, 1.05]` on mature years), (c) Flag `IBNR < 0` unless explicit salvage/subrogation justified, and (d) `SUM(w_CL, w_BF, w_CC) = 100%` per AY.

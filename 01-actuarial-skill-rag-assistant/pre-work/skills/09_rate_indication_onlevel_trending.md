---
skill_id: rate_indication_onlevel_trending
title: Portfolio Rate Adequacy, On-Leveling & Indication Exhibit
version: "2.3"
owner: "TBD"
last_peer_review: "TBD"
sources: ["Werner & Modlin", "ASOP 13", "ASOP 25"]
domain: P&C Portfolio Rate Indication & Parallelogram On-Leveling
output_artifacts: ["rate_indication_exhibit.xlsx", "rate_adequacy_memo.md"]
intent_summary: >
  Structure P&C portfolio rate-level indication exhibits (Loss Ratio or Pure Premium Method)
  with Parallelogram/Extension on-leveling, trending, cat load, credibility, PLR, and indicated change.
when_not_to_use: >
  Not for single-account burning cost Q&A (use actuarial_domain_qa) or rater formula audits (use excel_rater_dependency_graph).
trigger_queries:
  - "Build a portfolio rate indication workbook with on-level earned premium, loss trend, credibility, and indicated rate change"
  - "Structure a Loss Ratio Method rate filing exhibit using parallelogram on-leveling and permissible loss ratio"
  - "Create an actuarial rate adequacy sheet separating non-cat losses, cat load, LAE, and variable/fixed expenses"
  - "Calculate overall indicated rate change for our personal auto or commercial property book in Excel"
  - "Set up an Extension-of-Exposures or Parallelogram CRLF calculation and projected loss ratio indication"
  - "Design a Pure Premium rate indication exhibit with classical square-root credibility blending"
negative_triggers:
  - "How do I calculate loss ratio and exposure-adjusted burning cost for a single commercial property account?"
  - "Extract claim-level rows from a carrier PDF loss run"
  - "Create an executive PowerPoint slide storyboard for underwriters"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Confirm 4 concise rate-indication parameters before building the exhibit (with standard P&C filing defaults):
1. **Indication Method:** **Loss Ratio Method** (requires historical On-Level Earned Premium [Recommended]) vs. **Pure Premium Method** (projects pure premium per earned exposure; no premium on-leveling required).
2. **On-Leveling & Trend Basis:** Rate-change history method (`Extension of Exposures` [Preferred if policy-level] vs. `Parallelogram Method` [Aggregate uniform earning]), Policy Term (`12-month` vs. `6-month`), and Prospective Effective Date + Rate-In-Effect Period.
3. **Catastrophe & Credibility Standard:** Non-Cat capping / Cat separation + long-term Cat load (`10–20 yr` average or Cat model `AAL`), and full-credibility claim count $N_F$ (default `1,082` claims for $\pm 5\%$ at $90\%$ confidence; complement = Trended Prior Indication).
4. **Expense & Profit Structure:** Fixed Expense `%` ($F$, on-level premium basis), Variable Expense `%` ($V$), and Underwriting Profit & Contingency `%` ($Q_T$).

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a **Portfolio Rate Indication Exhibit Blueprint** with tabs, ASOP 13 / Werner-Modlin formulas, worked check, and `PASS/FAIL` controls (no code unless requested):

### 1. Five-Tab Rate Indication Workbook
1. **`01_Rate_History_&_OnLevel`:** Rate changes $(r_k, \text{eff\_date}_k)$, cumulative index, earned weights $w_{y,k}$, **Current Rate Level Factor (`CRLF_y`)**.
2. **`02_Loss_&_Premium_Trend`:** Rolling frequency/severity indices, mid-experience to mid-prospective trend periods, net trend factors.
3. **`03_Cat_&_LAE_Loads`:** Non-Cat ultimate losses, ALAE/ULAE ratio, multi-year or modeled Cat load.
4. **`04_Indication_Summary`:** Projected loss ratios, year weights, Credibility $Z$, `PLR`, **Indicated Overall Rate Change `%`**.
5. **`05_Filing_Reconciliations`:** Parallelogram area sum `= 100.0%`, `1 - V - Q_T > 0`, `PLR > 0`, and Pure-Premium vs. Loss-Ratio parity.

### 2. Required Actuarial & Statistical Rate-Indication Formulas
- **Parallelogram Current Rate Level Factor (`CRLF_y`) for Calendar Year $y$:**

$$
\bar{I}_y = \sum_{g} w_{y,g} I_g (\sum_g w_{y,g} = 1), \qquad \text{CRLF}_y = \frac{I_{\text{current}}}{\bar{I}_y}, \qquad \text{OLEP}_y = \text{EP}_y \times \text{CRLF}_y
$$

- **Loss & Premium Trend Period Alignment (Policy Term $L_{\text{term}}$, Rates in Effect $L_{\text{eff}}$):**
  - *Average Accident Date* of $AY_y$: midpoint of $AY_y$.
  - *Prospective Average Accident Date:* $\text{EffDate}_{\text{new}} + \frac{1}{2}L_{\text{eff}} + \frac{1}{2}L_{\text{term}}$.
  - **Net Projected Non-Cat Loss & LAE Ratio (`Proj_LR_y`):**

$$
\text{Proj\_LR}_y = \frac{\text{Ult NonCat Loss}_y \cdot (1 + \tau_{\text{loss}})^{t_{\text{loss}, y}} \cdot (1 + \text{ULAE}\%)}{\text{OLEP}_y \cdot (1 + \tau_{\text{prem}})^{t_{\text{prem}, y}}}
$$

- **Variable Permissible Ratio (Denominator), Full `PLR`, Classical Credibility & Indicated Rate Change:**

$$
\text{Var Perm Ratio} = 1 - V - Q_T, \qquad \text{PLR} = 1 - F - V - Q_T, \qquad R_{\text{raw}} = \frac{\text{Selected NonCat LR} + \text{Cat LR} + F}{1 - V - Q_T} - 1
$$

$$
Z = \min\left(1.0, \sqrt{\frac{n_{\text{claims}}}{N_F}}\right) (N_F = 1{,}082 \text{ at } k=5\%, p=90\%), \qquad \text{Credibility-Weighted Indication} = Z \cdot R_{\text{raw}} + (1 - Z) \cdot R_{\text{comp}}
$$

$$
R_{\text{comp}} = \frac{1 + R_{\text{prior indicated}}}{1 + R_{\text{prior implemented}}} \times \frac{(1+\tau_{\text{loss}})^{t}}{(1+\tau_{\text{prem}})^{t}} - 1
$$

  *(Trended present rates complement: $R_{\text{prior indicated}}$ and $R_{\text{prior implemented}}$ are prior indicated/implemented changes, $\tau_{\text{loss}}$ and $\tau_{\text{prem}}$ are annual loss/premium trends, and $t$ is time between prior and new target effective dates.)*

### 3. Worked Numerical Check & `05_Filing_Reconciliations`
- Show a **compact worked check** (e.g., `Selected NonCat+LAE LR = 61.0%`, `Cat Load = 5.0%`, `Fixed Exp F = 8.0%`, `Var Exp V = 18.0%`, `Profit Q_T = 5.0%` $\implies$ variable permissible ratio (denominator) `1 - 0.18 - 0.05 = 77.0%`, full `PLR = 1 - 0.08 - 0.18 - 0.05 = 69.0%`, $R_{\text{raw}} = \frac{0.61 + 0.05 + 0.08}{0.77} - 1 = \frac{0.74}{0.77} - 1 = -3.9\%$ or with `66% NonCat` $\to +2.6\%$, blended at $Z = \sqrt{600/1082} = 74.5\%$).
- Enforce live checks: `ABS(SUM(Area_Weights) - 1) < 1E-6`, `0 <= Z <= 1`, and zero `#DIV/0!` errors.

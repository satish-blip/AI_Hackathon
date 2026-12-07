---
skill_id: glm_relativity_and_retention_opt
title: GLM Relativity Review, Off-Balance & Retention Elasticity Optimizer
version: "2.2"
domain: P&C Predictive Modeling (GLM/GBM), Relativity Re-Leveling, Dislocation & Retention
output_artifacts: ["glm_relativity_dislocation.xlsx", "pricing_optimization_plan.md"]
intent_summary: >
  Structure P&C Generalized Linear Model (GLM/GBM) relativity review tables, base-level
  normalization, revenue-neutral off-balance factors, double-lift validation, policyholder
  dislocation histograms, and logistic renewal retention / conversion elasticity trade-offs.
when_not_to_use: >
  Do NOT enforce when tracing VLOOKUP formulas in an existing Excel rater (use excel_rater_dependency_graph)
  or answering conceptual Poisson vs. Negative Binomial questions (use actuarial_domain_qa).
trigger_queries:
  - "Price a motor or property renewal book with GLM relativity updates, dislocation caps, and retention elasticity"
  - "Build a GLM relativity selection workbook with modeled vs current relativities, SEs, credibility, and off-balance factor"
  - "Create a rate dislocation and renewal retention impact table from our updated frequency-severity GLM"
  - "Design a double-lift validation and revenue-neutral off-balance worksheet for new territory and age relativities"
  - "Model the trade-off between renewal rate increases, logistic customer retention, and expected portfolio margin"
  - "Structure an actuarial GLM factor review pack with base-level centering and capping impact"
negative_triggers:
  - "What is the intuition behind Poisson vs Negative Binomial overdispersion in claim frequency?"
  - "Parse our motor Excel rater to visualize rating factors and formula dependency flow"
  - "Extract claims from a carrier PDF loss run"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Confirm 4 concise GLM & renewal-impact parameters before laying out the blueprint (with standard P&C defaults):
1. **Model Structure:** Pure Premium (`Tweedie` $1 < p < 2$) vs. **Separate Frequency (`Poisson/NegBin`) × Severity (`Gamma`) Log-Link GLMs** [Recommended].
2. **Overall Rate Target & Off-Balance Rule:** **Revenue-Neutral (`0.0%` book off-balance)** vs. hitting an explicit overall portfolio rate-indication target $R_{\text{target}}$ (e.g., `+4.5%`).
3. **Dislocation & Capping Guardrails:** Policy-level renewal rate-change collar (default `[-10%, +20%]`) and dislocation reporting buckets (`<-10%`, `-10..0%`, `0..+10%`, `+10..+20%`, `>+20%`).
4. **Retention / Conversion Elasticity Scope:** Include logistic renewal retention model $P(\text{renew} \mid \Delta r)$ to evaluate **Expected Retained GWP & Expected Underwriting Margin** across capping scenarios.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a governed **GLM Relativity Selection, Dislocation & Retention Impact Blueprint** with sheet structure, exact statistical formulas, worked check, and regulatory/governance controls (no Python/R scripts unless requested):

### 1. Five-Tab GLM Review & Renewal Impact Architecture
1. **`01_Model_Diagnostics_&_DoubleLift`:** Deviance explained, AIC/BIC, Gini index, and **10-Decile Double-Lift Table** (sorting portfolio by `Sort_Ratio = Model_PP / Current_PP` and comparing Actual Loss Ratio vs. Model & Current).
2. **`02_Factor_Relativity_Selection`:** Per rating variable: Exposure share, Claim count, Current Relativity $r_0$, Raw GLM Relativity $\exp(\hat{\beta}_j)$, `95%` Wald CI, Credibility-Smoothed Selected Relativity $r_{\text{sel}}$, and Underwriting Judgment notes.
3. **`03_OffBalance_&_ReLeveling`:** Extension of selected relativities across the in-force exposure profile to solve exact **Off-Balance Factor (`OB`)** so book-wide rate change hits $R_{\text{target}}$.
4. **`04_Dislocation_Histogram`:** Policy count & GWP distribution across rate-change buckets before and after renewal collars, quantifying collar subsidy leakage.
5. **`05_Retention_&_Margin_TradeOff`:** Policy-level logistic retention probability, Expected Renewed Policies, Expected Renewed GWP, and Expected Renewal Combined Ratio across candidate collar scenarios.

### 2. Required GLM, Off-Balance & Retention Statistical Formulas
- **Multiplicative Log-Link Relativity & Base-Level Centering (Base Level $b$ set to $1.000$):**
  $$\mu_i = E_i \exp\!\left(\beta_0 + \sum_{k} \beta_{k, x_{ik}} + \text{offset}_i\right), \qquad r_{k, l}^{\text{GLM}} = \exp(\hat{\beta}_{k, l} - \hat{\beta}_{k, b}), \qquad 95\%\text{ CI} = \exp\!\big((\hat{\beta}_{k,l} - \hat{\beta}_{k,b}) \pm 1.96\,\text{SE}_{\text{diff}}\big)$$
   Combined Freq × Sev relativity: $r_{k,l}^{\text{PP}} = r_{k,l}^{\text{freq}} \times r_{k,l}^{\text{sev}}$.
- **Exact Book Off-Balance Factor (`OB`) to Hit Portfolio Rate Target $R_{\text{target}}$:**
  $$P_{i}^{\text{unbal}} = E_i \cdot B_0 \cdot \prod_k r_{k, x_{ik}}^{\text{sel}}, \qquad \text{OB} = \frac{(1 + R_{\text{target}}) \sum_i P_i^{\text{current}}}{\sum_i P_i^{\text{unbal}}}, \qquad B_{\text{new}} = B_0 \cdot \text{OB}$$
  *(Guarantees $\sum_i P_i^{\text{new, uncapped}} / \sum_i P_i^{\text{current}} - 1 = R_{\text{target}}$ to `0.00%` variance!)*
- **Logistic Renewal Retention & Expected Retained Underwriting Profit (Policy $i$ with Rate Change $\Delta r_i = P_i^{\text{offered}}/P_i^{\text{exp}} - 1$):**
  $$p_i^{\text{ren}}(\Delta r_i) = \frac{1}{1 + \exp\!\big(-(\alpha_0 + \gamma^{\top}\mathbf{z}_i + \eta \cdot \Delta r_i)\big)} \quad (\eta < 0 \text{ price sensitivity})$$
  $$\mathbb{E}[\text{Retained Margin}] = \sum_i p_i^{\text{ren}}(\Delta r_i) \cdot \Big(P_i^{\text{offered}}(1 - V) - \widehat{\text{TechLoss}}_i - F_i\Big)$$

### 3. Regulatory Governance, Anti-Selection & `PASS/FAIL` Checks
- Flag **Adverse Selection Risk**: when capping a `+35%` technical increase at `+15%`, $p_i^{\text{ren}}$ stays high on underpriced risks while adequacy erodes—quantify `Expected Retained Loss Ratio` before vs. after caps!
- Verify: (a) Base level relativity `= 1.000` for every factor, (b) Post-off-balance uncapped book change equals $R_{\text{target}}$ (`ABS(Diff) < 1E-6`), (c) Zero protected/prohibited proxy variables, and (d) Monotonicity across ordered deductible/limit/age bands.

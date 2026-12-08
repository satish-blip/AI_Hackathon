---
skill_id: ifrs17_paa_gmm_valuation
title: IFRS 17 / Solvency II Valuation (LRC, LIC & Risk Adjustment)
version: "2.3"
owner: "TBD"
last_peer_review: "TBD"
sources: ["IASB IFRS 17", "EIOPA Solvency II"]
domain: P&C Financial Reporting, IFRS 17 PAA/GMM Liabilities, Discounting & Risk Adjustment
output_artifacts: ["ifrs17_valuation_model.xlsx", "ifrs17_actuarial_memo.md"]
intent_summary: >
  Structure P&C IFRS 17 and Solvency II Excel valuation models covering PAA vs. GMM,
  Liability for Remaining Coverage (LRC) & onerous Loss Component, discounted Liability
  for Incurred Claims (LIC) cashflows, and Cost-of-Capital / Quantile Risk Adjustment (RA).
when_not_to_use: >
  Do NOT enforce for short conceptual questions comparing IFRS 17 risk adjustment vs. Bühlmann
  credibility (use actuarial_domain_qa) without requesting an IFRS 17 / BEL valuation model.
trigger_queries:
  - "Build an IFRS 17 PAA valuation workbook in Excel for LRC, onerous Loss Component, discounted LIC, and Risk Adjustment"
  - "Create a Liability for Incurred Claims (LIC) cashflow discounting and Cost-of-Capital Risk Adjustment calculator"
  - "Structure an IFRS 17 Insurance Service Result and Finance Income/Expense roll-forward schedule in Excel"
  - "Model Solvency II / IFRS 17 Best Estimate Liabilities (BEL) using payment patterns, yield curves, and VaR confidence-level RA"
  - "Set up a quarterly IFRS 17 PAA eligibility and onerous group Loss Component test for our P&C portfolio"
  - "Calculate confidence level equivalent percentile for our IFRS 17 Risk Adjustment under Lognormal reserve uncertainty"
negative_triggers:
  - "What is the formula for Bühlmann-Straub credibility and how does IFRS 17 risk adjustment differ?"
  - "Extract claim rows from a carrier PDF loss run"
  - "Read a property slip PDF and extract the insurance tower"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Confirm 4 concise IFRS 17 / Solvency II valuation parameters before building the model (with standard GI defaults):
1. **Measurement Model & Cohort:** **`PAA`** [Standard for $\le 12\text{m}$ GI contracts] vs. **`GMM`**, grouped by `Portfolio × Annual Cohort × Profitability` (*Onerous / Other*).
2. **Cashflow & Discounting Curve:** Undiscounted Ultimate/IBNR $\times$ Payment Pattern $p_k$ discounted via **Bottom-Up (`Risk-Free + Illiquidity Premium`) Curve** (locked-in inception curve vs. current curve).
3. **Risk Adjustment (`RA`) Method:** **Confidence-Level Quantile (`VaR_\alpha - Mean`, e.g., `75th–80th` pct)** vs. **Cost-of-Capital (`CoC`, e.g., `6%` on run-off capital)**.
4. **Reinsurance Held:** Gross only vs. parallel **`AIC` / `ARC`** net of counterparty default allowance.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a governed **IFRS 17 / Technical Provisions Valuation Blueprint** with tab architecture, exact `LRC`/`LIC`/`RA` formulas, worked check, and roll-forward reconciliations (no Python/VBA code unless requested):

### 1. Five-Tab IFRS 17 Valuation & Roll-Forward Architecture
1. **`01_Assumptions_&_YieldCurves`:** Locked-in & current spot rates $r_t$, payment pattern $p_k$ ($\sum_k p_k = 100\%$), attributable expense `%`, and `RA` quantile $\alpha$ / `CoC` rate $c$.
2. **`02_PAA_LRC_&_LossComponent`:** Premium receipts, `IACF` amortization, revenue earning, Onerous Contract Test, and **Loss Component (`LC`)**.
3. **`03_Discounted_LIC_Cashflows`:** Future unpaid claim + claims-handling cashflows $\text{CF}_k$ discounted at current and locked-in yield curves.
4. **`04_Risk_Adjustment_Engine`:** Non-financial reserve `RA` (Quantile & `CoC` cross-check) + IFRS 17 para 119 implied confidence level.
5. **`05_RollForward_&_TieOuts`:** Opening $\to$ Insurance Revenue / Service Expense $\to$ `IFIE` $\to$ Cashflows $\to$ Closing Liability (`Variance = 0.00`).

### 2. Required IFRS 17 `LRC`, `LIC`, Discounting & `RA` Formulas
- **`PAA` `LRC` & Onerous Loss Component (`LC`):**

$$
\text{LRC}_{\text{excl LC}, t} = \text{LRC}_{t-1} + P_{\text{rec}, t} - \text{Rev}_t - \text{IACF}_{\text{paid}, t} + \text{IACF}_{\text{amort}, t}, \qquad \text{LC} = \max(0, \text{FCF}_{\text{rem}} - \text{LRC}_{\text{excl LC}, t})
$$

- **Discounted `LIC` Best Estimate (`BEL`, mid-period timing $t_k = k - 0.5$):**

$$
\text{CF}_k = \text{Unpaid Ult} \times p_k, \qquad \text{PV}_{\text{BEL}}(r) = \sum_{k=1}^K \frac{\text{CF}_k}{(1 + r_{t_k})^{t_k}}, \qquad \text{Total LIC} = \text{PV}_{\text{BEL}}(r_{\text{curr}}) + \text{RA}
$$

- **Risk Adjustment (`RA`) — Quantile (`Lognormal` CoV $\nu$, $\sigma_{\ln}^2 = \ln(1 + \nu^2)$) vs. Cost-of-Capital (`CoC`):**

$$
\text{RA}_{\alpha} = \text{PV}_{\text{BEL}} \cdot \left[\exp\left(\Phi^{-1}(\alpha)\sigma_{\ln} - \frac{1}{2}\sigma_{\ln}^2\right) - 1\right], \qquad \text{RA}_{\text{CoC}} = c \cdot \sum_{k \ge 0} \frac{\text{SCR}_{k}}{(1 + r_{k+1})^{k+1}}
$$

  Implied percentile for `CoC`: $\hat{\alpha} = \Phi\left([\ln(1 + \text{RA}/\text{PV}_{\text{BEL}}) + \tfrac{1}{2}\sigma_{\ln}^2] / \sigma_{\ln}\right)$.

### 3. Worked Numerical Check & Roll-Forward Controls
- **Spot-Check:** `$20M` unpaid paid `50%/30%/20%` at `t = 0.5, 1.5, 2.5` yrs at `4.0%` $\implies \text{PV}_{\text{BEL}} =$ `$19.09M`; `CoV = 15%` at $\alpha = 75\%$ $\implies \text{RA} =$ `$1.79M`, `Total LIC = $20.88M`.
- **Reconcile:** `SUM(p_k) = 100.0%`, `Opening + Movements == Closing` (`< 0.01`), `LC >= 0`, and `RA > 0` whenever `Unpaid > 0`.

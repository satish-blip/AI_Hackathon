---
skill_id: portfolio_monitoring_ave_pack
title: Portfolio KPI, Renewal Rate Change (RARC) & AvE Monitoring Pack
version: "2.2"
domain: P&C Monthly/Quarterly Portfolio Monitoring, RARC Walk & Actual-vs-Expected Tracking
output_artifacts: ["portfolio_monitoring_pack.xlsx", "ave_executive_brief.md"]
intent_summary: >
  Build monthly or quarterly P&C portfolio monitoring workbooks tracking Risk-Adjusted Rate
  Change (RARC / RPI), two-way business mix-shift vs. pure loss-ratio attribution, new vs.
  renewal adequacy, and Actual-vs-Expected (AvE) emerged loss early-warning variances.
when_not_to_use: >
  Do NOT enforce for PowerPoint slide formatting alone (use consulting_ppt_builder) or formal
  multi-year rate-filing indications (use rate_indication_onlevel_trending).
trigger_queries:
  - "Build a monthly P&C portfolio monitoring workbook tracking Risk-Adjusted Rate Change (RARC), retention, and Actual vs Expected losses"
  - "Decompose our portfolio loss ratio deterioration between segment mix-shift and pure rate/loss performance in Excel"
  - "Create a quarterly Actuarial Actual vs Expected (AvE) emergence tracker comparing reported claims against pricing assumptions"
  - "Set up a Lloyd's / commercial lines Renewal Price Index (RPI / RARC) calculation separating exposure, deductible, and pure rate change"
  - "Design an underwriting performance dashboard workbook splitting new business vs renewal adequacy and hit ratios"
  - "Track monthly GWP, RARC vs claims inflation gap, and early-warning referral triggers by line of business"
negative_triggers:
  - "Create an executive PowerPoint deck for pricing committee or board review"
  - "Extract claim rows from a carrier PDF loss run"
  - "Read a property slip PDF and extract the insurance tower"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Confirm 4 concise portfolio monitoring conventions before structuring the pack (with standard commercial/Lloyd's defaults):
1. **Reporting Cadence & Dimensions:** Monthly vs. Quarterly pack segmented by `Line of Business × Region × New/Renewal × Underwriter/Broker Tier`.
2. **Rate-Change Metric (`RARC` / `RPI`):** Full Lloyd's-style **Risk-Adjusted Rate Change (`RARC`)** walk (isolating Exposure, Limit/Deductible, Coverage/Terms, and Net Pure Rate) vs. simple Expiring-to-Renewal premium ratio.
3. **`AvE` Emergence Basis:** Compare actual emerged Paid & Reported Losses against **Expected Emerged Losses** derived from `Pricing Plan Ultimate LR × % Expected Reported at Age d`.
4. **Action / Escalation Thresholds:** Amber/Red variance triggers (default: `RARC < Claims_Inflation` or `AvE Ratio > 110%` with `>= $250k` variance).

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a governed **Portfolio Monitoring, `RARC` & `AvE` Workbook Blueprint** with sheet architecture, exact decomposition formulas, worked check, and governance controls (no Python/VBA code unless requested):

### 1. Five-Tab Portfolio Monitoring Architecture (100% Live Formulas)
1. **`01_Policy_Renewal_Bridge`:** Matched expiring-to-renewal policy pairs calculating Exposure change, Limit/Deductible ILF change, Peril/Terms adjustment, and **Risk-Adjusted Rate Change (`RARC`)**.
2. **`02_Mix_vs_Rate_Attribution`:** Segment-level GWP shares and Loss Ratios $(w_{s,0}, \text{LR}_{s,0})$ vs. $(w_{s,1}, \text{LR}_{s,1})$ decomposing total portfolio $\Delta\text{LR}$ into **Pure Performance**, **Mix Shift**, and **Interaction**.
3. **`03_Actual_vs_Expected_AvE`:** Cohort-by-cohort Earned Premium, Plan `ELR`, `% Expected Emerged` ($1/\text{CDF}_d$), **Expected Reported Loss**, **Actual Reported Loss** (split Attritional / Large / Cat), and `AvE` variance.
4. **`04_New_vs_Renewal_KPIs`:** Quote-to-Bind Hit Ratio (`Bound / Quoted`), Retention Ratio (`Renewed / Renewable`), Technical Adequacy Ratio (`Charged / Technical = AP/TP`), and Rate-Change vs. Loss-Trend Excess Margin.
5. **`05_Control_&_Alert_Checks`:** Bridge reconciliation (`0.00%` plug), mix weight sum `= 100%`, and automated `RED / AMBER / GREEN` segment action flags.

### 2. Required `RARC`, Mix-Shift & `AvE` Statistical Formulas
- **Risk-Adjusted Rate Change (`RARC` / `RPI`) on Matched Renewal Cohort:**
  Let $P_{\text{exp}}$ be expiring premium, $f_{\text{exp}} = E_1 / E_0$ exposure ratio, $f_{\text{cov}} = \text{ILF}_1 / \text{ILF}_0$ limit/deductible & coverage change factor:

$$
P_{\text{as-if}} = P_{\text{exp}} \cdot f_{\text{exp}} \cdot f_{\text{cov}}, \qquad \text{RARC}_i = \frac{P_{\text{ren}, i}}{P_{\text{as-if}, i}} - 1, \qquad \text{Portfolio RARC} = \frac{\sum_i P_{\text{ren}, i}}{\sum_i P_{\text{as-if}, i}} - 1
$$

  **Net Margin Drift vs. Claims Inflation $\tau$:** $\text{Net Rate Adequacy Drift} = \frac{1 + \text{RARC}}{1 + \tau} - 1$.
- **Exact Two-Way Loss-Ratio Attribution (Period $0 \to 1$ across Segments $s$ with Earned Prem Weights $w_{s,t}$):**

$$
\Delta \text{LR}_{\text{total}} = \underbrace{\sum_s w_{s,0}(\text{LR}_{s,1} - \text{LR}_{s,0})}_{\text{Pure Within-Segment LR Change}} + \underbrace{\sum_s (w_{s,1} - w_{s,0})(\text{LR}_{s,0} - \overline{\text{LR}}_0)}_{\text{Portfolio Mix-Shift Effect}} + \underbrace{\sum_s (w_{s,1} - w_{s,0})(\text{LR}_{s,1} - \text{LR}_{s,0})}_{\text{Cross-Interaction Term}}
$$

  *(Centering mix-shift around portfolio mean $\overline{\text{LR}}_0$ ensures growing a better-than-average segment shows a negative/favorable mix effect, and all 3 components sum **identically** to $\overline{\text{LR}}_1 - \overline{\text{LR}}_0$!)*
- **Actual-vs-Expected (`AvE`) Emerged Loss Check at Maturity $d$:**

$$
\mathbb{E}[\text{Reported}_{i,d}] = \text{EP}_i \times \text{ELR}_{\text{plan}, i} \times \frac{1}{\text{CDF}_{d}^{\text{inc}}}, \qquad \text{AvE Ratio}_{i,d} = \frac{\text{Actual Reported}_{i,d}}{\mathbb{E}[\text{Reported}_{i,d}]}, \qquad \text{AvE Dollar Diff} = \text{Actual} - \text{Expected}
$$

### 3. Worked Numerical Check & Governance Controls
- Show a **2-segment mix-shift spot-check** + `RARC` example (e.g., Expiring Prem `$100k`, TIV `+8%`, higher deductible `-3%` $\implies P_{\text{as-if}} =$ `$104.76k`; Renewal Prem `$112k` $\implies \text{RARC} = +6.91\%$ vs. raw $+12.0\%$).
- Verify: `SUM(w_{s,t}) = 100%`, `Pure + Mix + Interaction == Total_LR_Change`, and separate Attritional vs. Large/Cat `AvE` so a single shock loss doesn't misdiagnose attritional rate adequacy.

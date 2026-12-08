---
skill_id: governed_web_app_builder
title: Governance-Led Interactive Actuarial Tool Planner & Builder
version: "2.3"
owner: "TBD"
last_peer_review: "TBD"
sources: ["Klugman, Panjer & Willmot", "McNeil, Frey & Embrechts", "ASOP 56"]
domain: Interactive Actuarial Pricing, Curve Fitting & Simulation Tools
output_artifacts: ["actuarial_tool_spec.md", "AUDIT_TRAIL.md", "excel_audit_mirror.xlsx"]
intent_summary: >
  Scope, govern, and build single-screen interactive actuarial pricing, severity curve-fitting,
  or stochastic simulation web tools with upfront assumption sign-off, closed-form dual parameter
  estimators, diagnostic reading guides, plain-English audit trails, and a shared-seed Excel mirror.
when_not_to_use: >
  Do NOT enforce when an actuary asks to understand an existing Excel rater, build a standalone
  Excel-only workbook, or answer a pure statistical/distribution theory question.
trigger_queries:
  - "Build a single-page Streamlit web app to fit loss distributions and export a shared-seed Excel mirror"
  - "Plan an interactive web pricing tool to fit a spliced Lognormal-Pareto severity model with an Excel audit mirror"
  - "Create an interactive browser pricing tool with Q-Q plots, info reading guides, and an audit trail"
  - "Develop a stochastic simulation web application that pauses for actuarial sign-off on assumptions"
  - "Make an interactive web UI where actuaries upload CSV loss data and adjust tail thresholds live"
  - "Build a web app for loss simulation"
negative_triggers:
  - "Build a standalone Excel-only pricing sheet without an interactive web tool"
  - "Create a PowerPoint slide deck explaining model changes to underwriters"
  - "Map rating factor lineage and one-way sensitivity inside an Excel rater"
  - "Extract policy schedule and exclusions from an insurance slip PDF"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Never guess actuarial modeling or data-cleaning rules silently. Confirm 4 concise scoping areas (with recommended defaults):
1. **Loss & Exposure Inputs:** Upload columns (claims, dates, exposures), trend indexation, and treatment of zero-claim years, open case reserves, or policy-limit right-censoring.
2. **Frequency & Severity Laws:** Frequency (`Poisson` vs. `NegBin`) and Severity (`Lognormal`, `Gamma`, or `Spliced Body-Tail Pareto/GPD`), splice threshold $u$, and small-sample tail guard (`warning < 10`, `hard block < 3` excess claims).
3. **Pricing & Risk Metrics:** Expected Loss, SD, CoV, `VaR` / `TVaR` (`99.0%`, `99.5%`), and XoL layer attachment/limit.
4. **Shared-Seed Excel Mirror:** Number of simulated trials/claims mirrored cell-for-cell with live Excel formulas.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Present a governed **Actuarial Tool Specification & Verification Plan** (output source code ONLY if explicitly requested):

### 1. Single-Screen 4-Panel Actuarial Workflow
1. **Data & Quality Panel:** `.csv`/`.xlsx` upload + 1-click Sample Portfolio + instant count, period, censoring, and max-loss summary.
2. **Assumptions & Threshold Bar:** Trend, deductible/limit, and splice threshold $u$ controls with **Small-Sample Badges** (`n_tail < 10` amber; `< 3` blocked).
3. **Diagnostics & Pricing Panel:** Side-by-side Dual Estimator table, `ⓘ` guided diagnostic charts (CDF, Q-Q, Mean Excess, Hill Plot), and layer pricing table.
4. **Audit & Export Bar:** Downloadable **`AUDIT_TRAIL.md`** + **Shared-Seed Formula Excel Mirror (`.xlsx`)**.

### 2. Required Statistical & Dual-Estimator Calculation Formulas
Always cross-check primary fits against an independent closed-form estimator to catch log-vs-dollar scale bugs:
- **Lognormal Dual Check:** MLE $\hat{\mu}_{\text{MLE}} = \frac{1}{n}\sum \ln X_i, \hat{\sigma}^2_{\text{MLE}} = \frac{1}{n}\sum (\ln X_i - \hat{\mu})^2$ vs. Method of Moments $\hat{\sigma}^2_{\text{MoM}} = \ln\left(1 + \frac{s^2}{\bar{X}^2}\right), \hat{\mu}_{\text{MoM}} = \ln \bar{X} - \frac{1}{2}\hat{\sigma}^2_{\text{MoM}}$.
- **Gamma Method of Moments:** Shape $\hat{\alpha} = \bar{X}^2 / s^2$, Scale $\hat{\theta} = s^2 / \bar{X}$.
- **Pareto Tail / Hill Estimator ($X_i > u$, $n_u$ excess claims):**

$$
\hat{\alpha}_{\text{Hill}} = \frac{n_u}{\sum_{X_i > u} \ln(X_i / u)}, \qquad \text{SE}(\hat{\alpha}) = \frac{\hat{\alpha}_{\text{Hill}}}{\sqrt{n_u}}, \qquad S_{\text{spliced}}(x) = p_u \left(\frac{u}{x}\right)^{\hat{\alpha}} \; (x \ge u)
$$

  where empirical tail weight $p_u = n_u / n$ (or body survival $1 - F_{\text{body}}(u)$). The Hill estimator measures tail heaviness above threshold $u$, and the spliced survival function scales the Pareto tail by $p_u$ so survival is continuous at $x = u$.
- **Risk Metrics (`VaR` & `TVaR`) & Layer Capping:** Empirical/simulated $\text{VaR}_q = X_{(\lceil qN \rceil)}$, $\text{TVaR}_q = \frac{1}{N - \lceil qN \rceil + 1}\sum_{j=\lceil qN \rceil}^N X_{(j)}$, and Layer Loss $Y_i = \min(L, \max(0, X_i - A))$. VaR marks the $q$-th percentile loss while TVaR averages all losses at or above VaR to capture extreme tail severity.

### 3. `ⓘ` Diagnostic Guides, `AUDIT_TRAIL.md` & Excel Mirror Parity
- Include `ⓘ` reading rules on every plot (e.g., upward linear Mean Excess $e(u) = \mathbb{E}[X - u \mid X > u]$ confirms heavy Pareto tail; Hill stability plateau guides $u$).
- Seed Excel mirror with identical uniform draws $U_k \in (0,1)$ using `=LOGNORM.INV(U, mu, sigma)`, Pareto inverse `=u * ((1 - U_tail)^(-1/alpha))`, and `PASS/FAIL` parity check `|Tool_Loss - Excel_Loss| < 0.01`.

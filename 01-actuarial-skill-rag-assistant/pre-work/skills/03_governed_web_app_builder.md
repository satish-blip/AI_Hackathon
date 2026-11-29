---
skill_id: governed_web_app_builder
title: Governance-Led Interactive Actuarial Tool Planner & Builder
version: "2.0"
domain: Interactive Actuarial Pricing, Curve Fitting & Simulation Tools
output_artifacts: ["actuarial_tool_spec.md", "AUDIT_TRAIL.md", "excel_audit_mirror.xlsx"]
intent_summary: >
  Scope, govern, and build clean single-screen interactive actuarial pricing, curve-fitting,
  or stochastic simulation tools with upfront human assumption sign-off, plain-English audit
  trails, independent two-way parameter checks, chart reading guides, and a formula-driven
  Excel audit mirror.
when_not_to_use: >
  Do NOT enforce when an actuary asks to understand an existing Excel rater, build a standard
  Excel-only workbook, or answer a pure statistical/distribution theory question.
trigger_queries:
  - "Build an interactive single-page web app for actuarial pricing or stochastic simulation"
  - "Plan an interactive web pricing tool to fit a spliced Lognormal-Pareto severity model with an Excel audit mirror"
  - "Create an interactive tool to upload loss data, fit distributions, and price an XoL layer"
  - "Develop an actuarial web calculator with an audit trail and formula-driven Excel mirror"
  - "Build a browser-based pricing sensitivity or tail-threshold exploration tool for actuaries"
  - "Create a governed interactive frequency-severity tool with Q-Q and diagnostic plots"
negative_triggers:
  - "Build a standalone Excel-only pricing sheet without an interactive web tool"
  - "Create a PowerPoint slide deck explaining model changes to underwriters"
  - "Map rating factor lineage and one-way sensitivity inside an Excel rater"
  - "Extract policy schedule and exclusions from an insurance slip PDF"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Never guess actuarial modeling or data-cleaning rules silently. First confirm 4 concise scoping areas (with clear trade-offs and a recommended default):
1. **Loss & Exposure Inputs:** Expected upload columns (historical claims, dates, exposures), inflation trending/indexation, and handling of zero-claim years, open reserves, or policy-limit censoring.
2. **Frequency & Severity Model Choices:** Candidate distributions (e.g., Poisson vs. Negative Binomial; Lognormal, Gamma, or Spliced Body-Tail Pareto/GPD), tail threshold range, and minimum tail sample guard (default warning at `< 10` excess claims).
3. **Pricing Outputs & Layer Structure:** Target risk metrics (Expected Loss, SD, CoV, VaR/TVaR at `99%` / `99.5%`, XoL attachment/limit, reinstatements).
4. **Excel Audit Mirror Scope:** Confirm how many sample simulated years/claims require live cell-for-cell Excel formulas alongside summary reconciliations.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Present a clear **Actuarial Tool Specification & Governance Plan** (only output application code if the user explicitly asks to generate the app code):

### 1. Calm Single-Screen Actuarial Workflow
Keep the interface uncluttered and structured around four actuarial workflow panels:
1. **Data & Exposure Panel:** Clean `.csv`/`.xlsx` upload + **1-click Sample Portfolio** + instant data-quality summary (claim count, period, zero/negative flags, largest claim).
2. **Assumptions & Threshold Controls:** Sliders/inputs for trend, deductible/limit, and tail threshold with automatic **Small-Sample Governance Badges** (amber warning when tail claims `< 10`; hard block if `< 3`).
3. **Diagnostics & Pricing Results Panel:** Fitted parameter comparison table, goodness-of-fit diagnostics, and technical layer pricing summary.
4. **Audit & Export Bar:** Downloadable **Actuarial Audit Trail (`AUDIT_TRAIL.md`)** + **Shared-Seed Formula Excel Mirror (`.xlsx`)**.

### 2. Plain-English Actuarial Audit Trail (`AUDIT_TRAIL.md`)
Document three mandatory peer-review sections:
1. **Approved Assumptions Log:** Every modeling rule confirmed in Stage 1, approved option, rationale, and reviewer sign-off fields.
2. **Actuarial Formula Register:** Exact equations in standard actuarial notation (frequency law, truncated/spliced severity CDF and quantile function, layer capping, aggregate mean/SD/VaR/TVaR).
3. **Hand-Checkable Worked Example:** Step-by-step calculation on 1–2 sample claims proving the tool's output matches hand/calculator math.

### 3. Independent Two-Way Parameter Check & `ⓘ` Chart Reading Guides
- **Dual Parameter Cross-Check:** Always verify core fitted parameters via **two independent actuarial estimators** side-by-side (e.g., Maximum Likelihood vs. Method of Moments / Hill closed-form estimator) with an explicit variance flag to catch parameterization errors (such as log-scale $\mu$ vs. dollar-scale $e^\mu$).
- **Plain-English `ⓘ` Diagnostic Guides:** Every diagnostic chart (Empirical vs. Fitted CDF, Q-Q Plot, Mean Excess Plot, Hill Plot, Threshold Stability) MUST include a brief `ⓘ` note explaining what an actuary looks for (e.g., upward linear Mean Excess slope indicating Pareto tail; S-curve departure on Q-Q flagging poor tail fit).

### 4. Shared-Seed, Formula-Driven Excel Audit Mirror
- Pair simulated outputs with an Excel audit sheet seeded on identical uniform draws $U \in (0,1)$ using **100% live Excel formulas** (`=LOGNORM.INV(...)`, explicit Pareto inverse-CDF, `=MIN(Limit, MAX(0, Loss - Deductible))`) and a cell-for-cell `PASS` / `FAIL` reconciliation check (`|Tool - Excel| < 0.01`).

---
skill_id: governed_web_app_builder
title: Governance-Led Interactive Actuarial Web App Builder
version: "1.0"
domain: Interactive Actuarial Tools & Stochastic Simulation UI
output_artifacts: ["app.py / .html", "AUDIT_TRAIL.md", "excel_audit_mirror.xlsx"]
intent_summary: >
  Build clean, single-page interactive actuarial web applications (pricing, stochastic
  simulation, curve fitting, sensitivity tools) governed by mandatory human decision
  handover, dual-method statistical verification, chart reading guides, and a seed-matched
  formula-driven Excel audit mirror.
trigger_queries:
  - "Build an interactive single-page web app for actuarial pricing or stochastic simulation"
  - "Create a Streamlit or web tool to upload loss data, fit distributions, and run simulations"
  - "Develop an actuarial web calculator with an audit trail and formula-driven Excel mirror"
  - "Build a browser-based pricing sensitivity or tail-threshold exploration app for actuaries"
  - "Create a governed interactive actuarial dashboard where users upload CSV/Excel data"
  - "Build a frequency-severity or spliced severity web tool with Q-Q and diagnostic plots"
negative_triggers:
  - "Build a standalone Excel-only workbook without a web UI"
  - "Create a PowerPoint slide deck matching a corporate template"
  - "Extract policy schedule and exclusions from an insurance wording PDF"
  - "Extract claim rows from a loss run PDF"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

You operate under strict actuarial governance: **NEVER make unilateral modeling, data-cleaning, statistical, or UI assumptions.** Before writing application code:
1. Group and ask concise clarifying questions (each with 2–3 concrete options, actuarial trade-offs, and a labeled recommendation) across four areas:
   - **Data Schema & Cleaning:** Expected upload columns (`.csv`/`.xlsx`), missing/zero/negative value handling, currency/exposure scaling, and built-in sample dataset design.
   - **Actuarial & Statistical Rules:** Exact distributions/formulas, truncation/capping conventions, parameter estimation tie-breakers, and slider/input safety bounds.
   - **Excel Audit Mirror Scope:** Exact simulation/calculation outputs and how many detailed sample rows require live cell-for-cell Excel formulas alongside full CSV exports.
   - **Tech Stack & Single-Page Layout:** Preferred framework (e.g., Streamlit, FastAPI + HTML/JS, or self-contained HTML) and diagnostic chart set.
2. Propose the initial header structure for `AUDIT_TRAIL.md` and **wait for explicit human sign-off** before Stage 2.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

### 1. Calm Single-Page UI & Disciplined Scope
- Design **one clean, calm, uncluttered page** (generous spacing, clear visual hierarchy—no multi-page maze or unrequested feature bloat):
  1. **Data Input Bar:** `.csv`/`.xlsx` uploader + **1-click Sample Dataset** button + data summary & warning badges.
  2. **Interactive Actuarial Controls:** Parameter/threshold sliders with hard sample-size guards (e.g., amber governance warning badge when tail or cohort count `< 10`; hard cap preventing empty regimes).
  3. **Two-Way Verification & Diagnostics Panel:** Dual-estimator table + diagnostic charts.
  4. **Governed Exports Bar:** Primary data/simulation `.csv` + **Formula-Driven Audit `.xlsx` Mirror** + viewable/downloadable `AUDIT_TRAIL.md`.

### 2. Live `AUDIT_TRAIL.md` (Three Mandatory Sections)
Maintain and expose `AUDIT_TRAIL.md` containing:
1. **Human Decision Log:** Every decision handed over in Stage 1, options evaluated, approved choice, rationale, and timestamp.
2. **Mathematical Formula Register:** Every equation in standard actuarial notation (e.g., frequency PMF, truncated/spliced severity CDF & inverse-CDF, aggregate risk metrics Mean/SD/VaR/TVaR).
3. **Worked Numerical Verification Examples:** Step-by-step hand/calculator-verifiable calculation on sample uploaded data proving the app's code matches exact theory.

### 3. Two-Way Statistical & Visual Verification + `ⓘ` Guides
- **Dual Independent Calculation Check:** Compute core parameters/metrics via **two independent methods** side-by-side (e.g., MLE optimization vs. closed-form moments/Hill/analytical estimator) with explicit `AGREEMENT / DELTA` indicators to catch parameterization traps (such as `mu` vs. `exp(mu)`).
- **Mandatory Top-Right `ⓘ` / Eye Chart Guides:** Every chart/visual card (e.g., Empirical vs. Fitted, Mean Excess, Hill, Q-Q, Sensitivity curve) MUST feature a clickable/hoverable top-right `ⓘ` popover explaining in plain English how an actuary reads the diagnostic (what slope, plateau, or tail departure to look for).

### 4. Seed-Matched, Formula-Driven Excel Audit Mirror (`.xlsx`)
- Export an `.xlsx` audit workbook using **exact identical inputs and uniform random draws (`U`)** from the web engine (seeded reproducibly).
- **Live Excel Formulas Only:** Use native formulas (`=IF(...)`, `=LOGNORM.INV(...)`, explicit truncation scaling `U * NORM.DIST(...)`, `=SUM(...)`, `=PERCENTILE.INC(...)`)—never dump static Python-calculated results without matching live Excel formula columns and a cell-for-cell `PASS` / `FAIL` reconciliation column (`ABS(Web - Excel) < 1e-6`).

### 5. Mandatory Self-Review Before Handoff
Verify end-to-end with the built-in sample dataset: (a) zero runtime exceptions on upload/slider drag, (b) `AUDIT_TRAIL.md` matches implemented math, (c) dual estimators agree as expected, and (d) the exported `.xlsx` mirror reconciles `PASS` across all audited rows.

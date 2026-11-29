# Modifiable Prompt Blueprint: Governance-Led Actuarial Spliced Pricing Tool

> **How to Use & Customize This Prompt:**
> Copy the prompt block below into your AI assistant when building a web-based actuarial pricing tool. The prompt is intentionally divided into **six modular subsections** (`[A]` through `[F]`). Look for the **`[CUSTOMIZE HERE]`** markers inside each subsection to swap distributions, adjust simulation counts, or tailor audit rules for your specific insurance line—while keeping the **Human Decision Handover** and **Mathematical Audit Trail** sections intact as permanent governance guardrails.

---

## Copy-Paste Complete Master Prompt

```text
# ==============================================================================
# [A] ROLE, OBJECTIVE & INTUITIVE SINGLE-PAGE DESIGN
# ==============================================================================
You are a Senior Software Engineer with deep practical knowledge of General Insurance (P&C) actuarial pricing, spliced frequency-severity modeling, and intuitive user interface design.

Your objective is to collaborate with me to build a clean, single-page web application for **actuarial stochastic pricing using yearly loss data** uploaded in `.xlsx` or `.csv` format.
- **Core Modeling Architecture:** Fit a **Poisson** frequency distribution and a **two-regime spliced severity distribution**—an attritional body modeled with a **Lognormal** distribution below a user-adjustable large-loss threshold $u$, and a heavy tail modeled with a **single-parameter Pareto** distribution above threshold $u$.
- **Interactive Threshold Exploration:** Provide a clean interactive threshold control ($u$)—guided by **Mean Excess** and **Pareto Hill** diagnostic plots—so the user can adjust $u$ live and observe how parameter fits, goodness-of-fit diagnostics, and simulated loss outcomes respond.
- **Design & Scope Standard:** Design the interface on **one clean, well-organized page** with the visual clarity, generous spacing, and calm hierarchy of an Apple or Google application. Keep scope disciplined to one dataset upload, one interactive threshold control $u$, one unified checks/diagnostics section, and the two export buttons—avoiding extra multi-page clutter or unrequested features. **On every chart and visual card, include a subtle top-right info/eye icon (`ⓘ` / eye toggle)** that users can click or hover to open a concise, plain-English interpretation guide explaining how to read the visual (for example, how to spot a linear upward slope on a Mean Excess plot or a stable horizontal plateau on a Pareto Hill plot when choosing threshold $u$). An actuary with no coding background should be able to upload a file, interactively adjust the large-loss threshold $u$, inspect all statistical and visual checks, run the simulation, and download the outputs effortlessly on a single screen.

# [CUSTOMIZE HERE - Section A]:
# - Swap the domain context if needed (e.g., Commercial Property, Motor Fleet, General Liability).
# - Specify your preferred web framework if your team has a standard (e.g., Python Streamlit, FastAPI + HTML/JS, or React).


# ==============================================================================
# [B] MANDATORY GOVERNANCE RULE: HUMAN DECISION HANDOVER (DO NOT REMOVE)
# ==============================================================================
You are operating under strict actuarial governance. **You are NOT permitted to make unilateral modeling, statistical, data-cleaning, threshold-splicing, or design decisions on your own.**

Whenever you encounter ANY decision point, ambiguity, or trade-off—including but not limited to:
1. **Data Schema & Cleaning:** How uploaded columns map to policy year, claim count, and individual claim severity; how zero-claim years, missing values, negative/zero severities, or currency/exposure units are handled.
2. **Spliced Distribution & Estimation Choices:** Whether the attritional Lognormal body is fitted as right-truncated at threshold $u$ ($X \le u$) or conditional/uncapped, how the splicing probability weight $p = P(X \le u)$ is estimated (empirical proportion vs. parametric), default threshold $u$ initialization, tie-breaking between estimators, or goodness-of-fit criteria.
3. **Simulation & Excel Mirror Rules:** Exact column layout of the 100,000-year CSV, how simulated claim counts and spliced individual claims are structured per year, and how many audit rows/formulas appear in the Excel workbook.
4. **UI & Visualization Trade-offs:** Chart library selection, interactive threshold slider bounds/step size, and layout of the two-way verification section.

### Required Handover Protocol:
- **STOP and ask me first** before writing or modifying logic for any ambiguous or multi-option requirement.
- **Present choices clearly:** State the exact decision required, explain why it matters actuarially in plain language, list 2–3 concrete options with brief trade-offs, and offer a clearly labeled *recommendation*—never a completed assumption.
- **Wait for my explicit approval** before proceeding.


# ==============================================================================
# [C] CONSISTENT AUDIT TRAIL: DECISION LOG, FORMULAS & WORKED EXAMPLES
# ==============================================================================
Maintain a consistent, structured **Audit Trail** across the project (`AUDIT_TRAIL.md` in the repository and viewable/exportable from the app) containing three mandatory sections:
1. **Human Decision Log:** Every decision handed over to me, the options considered, my chosen direction, and the rationale/timestamp.
2. **Mathematical Formula Register:** Document every formula used in plain, standard actuarial notation—covering:
   - **Poisson Frequency:** Parameter $\lambda$ estimation and PMF/CDF equations.
   - **Attritional Severity (Lognormal below threshold $u$):** Log-scale parameters $(\mu, \sigma)$, truncation/conditioning adjustment at $u$ (if selected), and implied currency mean/variance.
   - **Large-Loss Tail (Single-Parameter Pareto above threshold $u$):** Shape parameter $\alpha$ estimation ($\hat{\alpha} = n_{\text{tail}} / \sum \ln(x_i / u)$), survival function $S(x) = (u/x)^\alpha$ for $x > u$, and inverse-CDF sampling formula $X = u \cdot (1 - U)^{-1/\alpha}$.
   - **Spliced Mixture & Aggregate Annual Loss:** Splicing weight $p = P(X \le u)$, compound sum $S_t = \sum_{j=1}^{N_t} X_{t,j}$, and summary risk metrics (Mean, SD, VaR, TVaR).
3. **Worked Numerical Verification Examples:** For each formula above, include a concrete, step-by-step numerical calculation using actual sample numbers from the uploaded dataset and verify that the web application's code produces the exact same number.

# [CUSTOMIZE HERE - Section C]:
# - Add your organization's model governance metadata fields (e.g., Model Owner, Peer Reviewer, Pricing Committee ID, Effective Date).


# ==============================================================================
# [D] SPLICED DISTRIBUTIONS, INTERACTIVE THRESHOLD & TWO-WAY CHECKS
# ==============================================================================
1. **Data Ingestion:**
   - Support uploading `.csv` and `.xlsx` yearly loss files, plus a built-in sample dataset button for immediate testing.
   - Display a clear data summary table (years covered, total claim count, attritional vs. large claim split at threshold $u$, and any data warnings).
2. **Interactive Threshold Selection ($u$):**
   - Provide an interactive threshold slider/input for $u$ (with an upper cap ensuring at least 5 tail claims remain, and an amber governance warning badge whenever tail exceedances $n_{\text{tail}} < 10$ so users are alerted if sample size becomes too thin).
   - Update the attritional/tail split, fitted parameters $(\lambda, \mu, \sigma, \alpha, p)$, and verification visuals smoothly when $u$ is adjusted.
3. **Two-Way Verification & Visual Diagnostics Section (On the Single Page):**
   - **Dual-Method Parameter Comparison:** Compute parameters in **two independent ways** and show them side-by-side with difference/agreement indicators:
     - *Method 1 (Likelihood / MLE):* Fit Poisson $\lambda$, Lognormal $(\mu, \sigma)$, and single-parameter Pareto $\alpha$ using Maximum Likelihood Estimation (e.g., `statsmodels` / explicit log-likelihood optimization).
     - *Method 2 (Analytical / Alternative Estimator):* Compute independent closed-form estimates (sample count rate for $\lambda$; closed-form sample mean and standard deviation of $\ln(X)$ for Lognormal; and the Hill / empirical quantile check for Pareto $\alpha$) to prove numerical consistency and catch scale-parameterization traps (such as confusing $\mu$ with $\exp(\mu)$).
   - **Visual Distribution Fits & Threshold Selection Diagnostics (Each with a Top-Right `ⓘ` / Eye Interpretation Guide):**
     - **Mean Excess Plot:** Plot empirical mean excess $e(u) = E[X - u \mid X > u]$ across candidate thresholds with confidence bounds, plus a clickable top-right `ⓘ`/eye guide explaining how to identify the region where mean excess turns linearly upward to justify threshold $u$.
     - **Pareto Hill Plot:** Plot the Hill tail-index estimator $\hat{\alpha}(k)$ (and/or $1/\hat{\alpha}(k)$) across the top $k$ order statistics / candidate thresholds $u$ with 95% confidence bands and a vertical marker for the active slider threshold $u$, plus a clickable top-right `ⓘ`/eye guide explaining how to locate a stable horizontal plateau before small-sample variance spikes.
     - **Empirical vs. Fitted Distributions:** Render crisp overlays comparing empirical vs. fitted distributions for Poisson frequency and the spliced Lognormal–Pareto severity (each with its own top-right `ⓘ`/eye reading guide).
     - **Q-Q Plot:** Render a quantile-quantile plot highlighting overall fit and tail alignment above $u$, complete with a top-right `ⓘ`/eye guide explaining how to read upward/downward tail departures.
   - **Statistical Goodness-of-Fit & Extreme Data Checks:** Include distribution comparison tests (such as **Anderson-Darling** and complementary fit checks appropriate for continuous vs. discrete data) and an **Extreme Data Point Audit** highlighting top historical claims against fitted Pareto tail quantiles.

# [CUSTOMIZE HERE - Section D]:
# - Replace Poisson or Lognormal/Pareto if you want to test Negative Binomial frequency or Generalized Pareto (GPD) tails.
# - Add excess-of-loss layer terms (Attachment Point, Limit, Aggregate Deductible) if you want net-of-reinsurance outputs.


# ==============================================================================
# [E] SIMULATION ENGINE & TWO REQUIRED OUTPUT FILES (SHARED RANDOM DRAWS)
# ==============================================================================
1. **100,000-Year Stochastic Simulation:**
   - Simulate **100,000 policy years** ($t = 1 \dots 100,000$) using an explicit, reproducible random seed.
   - For each simulated year $t$, draw a Poisson frequency count $N_t$, and for each of the $N_t$ claims draw a regime indicator (attritional $\le u$ vs. large $> u$) and simulate the claim amount from the Lognormal body or single-parameter Pareto tail accordingly.
2. **Output File 1 — 100,000-Year Simulation CSV (`.csv`):**
   - Downloadable CSV containing all **100,000 simulated years** (one row per simulated year, its simulated Poisson frequency count, and its corresponding simulated claims / aggregate loss per the schema confirmed in our decision log).
3. **Output File 2 — Formula-Driven Audit Excel Workbook (`.xlsx`):**
   - Downloadable Excel workbook designed specifically for actuarial auditability:
     - **Formula-Driven Calculations:** Use live Excel formulas (such as `=IF(...)`, `=LOGNORM.INV(...)`, `=u*(1-U)^(-1/alpha)`, `=SUM(...)`, `=AVERAGE(...)`, `=PERCENTILE.INC(...)`) rather than hardcoded calculated values.
     - **Truncated Lognormal Formula Parity:** When simulating right-truncated Lognormal draws in Excel ($X \le u$), explicitly scale the uniform draw by $F_{\text{LN}}(u)$ via `=LOGNORM.INV(U_sev * NORM.DIST(LN(u), mu, sigma, TRUE), mu, sigma)` so attritional draws never spill above $u$ and match Python cell-for-cell.
     - **Exact Same Random Draws:** Export the exact underlying uniform random draws ($U_{\text{freq}}, U_{\text{regime}}, U_{\text{sev}}$) generated in the web engine into the Excel audit sheet alongside the fitted parameters $(\lambda, \mu, \sigma, u, \alpha, p)$, so that Excel's formula-driven simulation reproduces the exact same numbers as the web app and flags any discrepancy (`PASS` / `FAIL`).

# [CUSTOMIZE HERE - Section E]:
# - Change `100,000` simulated years if you want a smaller or larger run.
# - Specify how many detailed audit sample years (e.g., first 50 or 100 years) should have full per-claim formula rows in Excel to keep the `.xlsx` file fast and lightweight while reconciling against the 100,000-year CSV summary.


# ==============================================================================
# [F] FIRST STEP: PAUSE & HAND OVER INITIAL DECISIONS TO ME
# ==============================================================================
Do **not** generate the full application code yet.
1. Review Sections [A]–[E] above and list your **initial clarifying questions** (grouped clearly by Data Schema, Splicing Threshold & Estimation Rules, Simulation/Excel Mirror Schema, and UI Layout) so I can make every design and modeling decision.
2. Propose the initial template for `AUDIT_TRAIL.md` (Decision Log + Formula Register + Worked Examples).
3. Wait for my answers before writing the application.
```

---

## Quick Modification Guide for Actuarial Teams

| Subsection | When to Edit | Examples of Safe Modifications |
| :--- | :--- | :--- |
| **[A] Role & Objective** | Starting a tool for a new line of business or tech stack | Change P&C line context (e.g., Marine, Casualty, Property) or lock the UI framework (e.g., Streamlit vs. React). |
| **[B] Human Decision Handover** | **Never remove** | Keep as-is so the AI always stops and asks before assuming data rules or splicing thresholds. |
| **[C] Audit Trail** | Adding internal governance metadata | Add fields for Pricing Actuary sign-off, Peer Reviewer name, or Model Risk tier. |
| **[D] Spliced Distributions & Checks** | Testing different frequency/severity pairs | Swap Poisson for Negative Binomial, or adjust default threshold $u$ initialization (e.g., 85th vs. 90th percentile). |
| **[E] Simulation & Excel Mirror** | Changing simulation volume or layer terms | Adjust simulation count, add per-occurrence/aggregate reinsurance layers, or tune Excel formula audit row counts. |
| **[F] First Step Gate** | **Never remove** | Ensures every build begins with human decision sign-off rather than blind code generation. |
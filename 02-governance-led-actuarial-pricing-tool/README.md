# Project 02 — Governance-Led Actuarial Tool Development (Spliced Stochastic Pricing Tool)

> **Hackathon Track:** Actuarial Governance Case Study & Interactive Stochastic Pricing Prototype  
> **Master Prompt Blueprint:** [Modifiable-Prompt-Blueprint-Spliced-Pricing-Tool.md](./prompts/Modifiable-Prompt-Blueprint-Spliced-Pricing-Tool.md)  
> **Reference Case Study Deck:** [Governance-Led-Actuarial-Tool-Development-Case-Study.pdf](./docs/Governance-Led-Actuarial-Tool-Development-Case-Study.pdf)

---

## Executive Summary

Actuaries bring deep domain expertise in heavy-tailed risk modeling, yet building interactive stochastic pricing applications often stalls behind spreadsheet row/performance limits or black-box AI code where LLMs silently guess statistical conventions.

This project demonstrates **Governance-Led Actuarial Tool Development**—positioning actuaries as *"Domain Architects"* who guide an AI coding assistant via a structured, reusable prompt blueprint to build a fast, single-page **Spliced Frequency-Severity Stochastic Pricing Web Application**:
- **Core Actuarial Model:** Fits a **Poisson** claim frequency (`λ`) paired with a **two-regime spliced severity distribution** split at an interactive user-controlled large-loss threshold `u`:
  - **Attritional Body (`X ≤ u`):** Right-truncated **Lognormal** distribution (`μ, σ`).
  - **Heavy Tail (`X > u`):** Single-parameter **Pareto** distribution (`α`), simulated across **100,000 policy years**.
- **Zero-Trust AI Verification:** Enforces mandatory human decision gates before coding, independent two-way parameter estimation checks, self-documented diagnostic visuals, and a **seed-matched, live-formula Excel workbook** that reproduces the web simulation cell-for-cell.

---

## 1. Two-Stage Governance & Execution Workflow

```mermaid
flowchart TD
    subgraph Stage1["Stage 1: Human-Led Prompting & Mandatory Decision Handover"]
        P1["Step 1: Modifiable Master Prompt ([A]-[F])\nDefines Poisson + Spliced Lognormal/Pareto\nProhibits silent AI assumptions"] --> P2["Step 2: AI Pauses & Hands Over Choices\nAsks actuary on data schema, truncation at u,\nsplicing weight p & Excel audit layout"]
        P2 --> P3["Step 3: Live Audit Trail (AUDIT_TRAIL.md)\n1. Human Decision Log\n2. Mathematical Formula Register\n3. Worked Numerical Verification Examples"]
    end

    subgraph Stage2["Stage 2: Single-Page Web App, Two-Way Checks & Shared-Seed Excel Mirror"]
        W1["Input & Live Threshold Control\nUpload .csv/.xlsx + Interactive u Slider\n(Cap >= 5 tail claims; amber badge if n_tail < 10)"] --> W2["Two-Way Fit & Visual Diagnostics\nMLE vs. Analytical/Hill Check\nMean Excess, Hill, Fit & Q-Q Plots with (i) Guides"]
        W2 --> O1["Output 1: 100,000-Year Sim (.csv)\nReproducible Monte Carlo aggregate & regime losses"]
        W2 --> O2["Output 2: Formula Excel Mirror (.xlsx)\nIdentical random draws + live LOGNORM.INV & Pareto IF()"]
    end

    P3 --> W1
```

---

## 2. Four Core Pillars of Actuarial Governance

| Governance Pillar | How It Operates in the Workflow | Why It Matters to Actuaries & Reviewers |
| :--- | :--- | :--- |
| **1. Human Decision Handover** | Section `[B]` forbids the AI from guessing on ambiguous data rules, body truncation at `u`, splicing weights `p = P(X ≤ u)`, or UI trade-offs—forcing it to stop, present options with actuarial trade-offs, and wait for sign-off. | Eliminates silent AI assumptions and keeps professional actuarial judgment in control of every modeling choice. |
| **2. Formula & Example Audit Trail** | Maintains `AUDIT_TRAIL.md` containing the Decision Log, exact mathematical equations (Poisson, right-truncated Lognormal, 1-param Pareto `α`), and step-by-step worked numerical checks against actual uploaded data. | Produces a plain-English and mathematical peer-review pack without forcing reviewers to inspect raw software code line by line. |
| **3. Two-Way Statistical & Visual Verification** | Computes every parameter via two independent methods (**MLE** vs. **closed-form / Hill estimator**), paired with **Mean Excess**, **Pareto Hill**, **Empirical vs. Fitted**, and **Q-Q** plots—each featuring a clickable top-right `ⓘ`/eye reading guide. | Catches subtle truncation or scale-parameterization bugs (`μ` vs. `exp(μ)`), justifies threshold `u` visually, and makes every chart self-explanatory. |
| **4. Seed-Matched Formula Excel Mirror** | Exports the exact uniform random draws (`U_freq`, `U_regime`, `U_sev`) and fitted parameters (`λ, μ, σ, u, α, p`) into a live-formula `.xlsx` workbook using scaled `LOGNORM.INV(U_sev * NORM.DIST(LN(u), mu, sigma, TRUE), mu, sigma)` and Pareto `IF()` routing. | Bridges fast 100,000-year web simulations with familiar, transparent spreadsheet formulas that reconcile cell-for-cell (`PASS` / `FAIL`). |

---

## 3. Modular Prompt Blueprint (`[A]`–`[F]`)

The complete copy-paste prompt in [`prompts/Modifiable-Prompt-Blueprint-Spliced-Pricing-Tool.md`](./prompts/Modifiable-Prompt-Blueprint-Spliced-Pricing-Tool.md) is structured into six modular blocks so actuarial teams can adapt it across lines of business while keeping governance locked:

| Subsection | Purpose | Customization Policy |
| :--- | :--- | :--- |
| **`[A]` Role, Objective & Single-Page UI** | Sets P&C pricing context, single-page calm hierarchy, and mandatory top-right `ⓘ` chart reading guides. | **Customizable:** Swap line of business (Motor, Property, Liability) or web stack (Streamlit, FastAPI, React). |
| **`[B]` Human Decision Handover** | Prohibits unilateral AI modeling or data assumptions; enforces structured clarifying questions first. | **Locked Standard:** Keep intact across all actuarial prompts. |
| **`[C]` Consistent Audit Trail** | Mandates `AUDIT_TRAIL.md` with Decision Log, Formula Register, and Worked Numerical Examples. | **Extensible:** Add internal model-governance headers (Model Owner, Peer Reviewer, Committee ID). |
| **`[D]` Spliced Distributions & Two-Way Checks** | Specifies Poisson + right-truncated Lognormal + 1-param Pareto, `n_tail` slider guardrails, dual estimators, and diagnostic plots. | **Customizable:** Swap in Negative Binomial or Generalized Pareto (GPD), or add XoL reinsurance layer terms. |
| **`[E]` 100k Sim & Shared-Seed Excel Mirror** | Mandates the 100,000-year `.csv` output and formula-driven `.xlsx` mirror sharing identical random draws. | **Customizable:** Adjust simulation years, Excel formula audit sample size, or deductible/limit rules. |
| **`[F]` First-Step Clarification Gate** | Instructs the AI to pause immediately, present grouped questions, and propose `AUDIT_TRAIL.md` before writing app code. | **Locked Standard:** Ensures every build starts with human sign-off. |

---

## 4. Hackathon Presentation & Demo Playbook (5 Slides)

1. **Slide 1 — The Challenge (*Heavy Tails & AI Trust*):** Contrast single-curve spreadsheet limitations on large claims against the risk of unverified black-box AI code.
2. **Slide 2 — Governance First (*Human-Led AI Workflow*):** Walk through the Two-Stage Decision Handover flowchart showing how structured prompting enforces human sign-off and worked mathematical examples.
3. **Slide 3 — Live Tool Demo (*Interactive Threshold `u` & 100k Simulation*):** Upload loss data, drag threshold `u`, click the top-right `ⓘ` guides on the Mean Excess & Pareto Hill plots, and show dual-method MLE vs. analytical parity updating live.
4. **Slide 4 — The Audit Bridge (*Seed-Matched Excel Mirror*):** Show side-by-side parity between the web simulation and live Excel formulas (`LOGNORM.INV` truncation scaling + Pareto `IF()` routing) driven by identical uniform random draws.
5. **Slide 5 — Scale & Tiered Guardrails (*Reusable Prompt Library*):** Highlight how actuarial teams customize `[A]`, `[D]`, and `[E]` for exploratory pricing, threshold sensitivity, and rapid quoting while keeping `[B]`, `[C]`, and `[F]` locked.

---

## Files in This Folder

- [`prompts/Modifiable-Prompt-Blueprint-Spliced-Pricing-Tool.md`](./prompts/Modifiable-Prompt-Blueprint-Spliced-Pricing-Tool.md) — Ready-to-use modular `[A]`–`[F]` governance prompt blueprint with customization markers.
- [`docs/Governance-Led-Actuarial-Tool-Development-Case-Study.pdf`](./docs/Governance-Led-Actuarial-Tool-Development-Case-Study.pdf) — Full 5-sheet case study, four-pillar governance specification, and presentation guide.

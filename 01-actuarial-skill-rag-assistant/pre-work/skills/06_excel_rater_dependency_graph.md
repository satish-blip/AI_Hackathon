---
skill_id: excel_rater_dependency_graph
title: Actuarial Excel Rater Lineage & One-Way Sensitivity Auditor
version: "2.3"
owner: "TBD"
last_peer_review: "TBD"
sources: ["ASOP 56", "ASOP 41"]
domain: P&C Rater & Rating Model Lineage, Factor Mapping & One-Way Rate Sensitivity
output_artifacts: ["rater_audit_blueprint.md", "rater_lineage_register.xlsx"]
intent_summary: >
  Audit an existing Excel actuarial rater or rating model (.xlsx) to catalog rating factors,
  trace lookup table and calculation lineage from base rate to final charged premium, flag
  hardcoded magic constants, and measure one-way (ceteris paribus) sensitivity and cap leakage.
when_not_to_use: >
  Do NOT enforce this deliverable template when an actuary asks for a general onboarding
  plan to understand a rater, asks for high-level release governance checks, or asks to fit/re-level
  GLM relativities with retention elasticity (use glm_relativity_and_retention_opt).
trigger_queries:
  - "Parse our motor Excel rater to visualize all rating factors and their full formula dependency flow"
  - "Map how changing the deductible or territory relativity one at a time impacts final charged premium in our Excel rater"
  - "Show how changing one rating factor at a time affects final premium in our Excel rater holding others constant"
  - "Map lookup table relations, caps/collars, and ceteris paribus premium sensitivity from this rater workbook"
  - "Audit our Excel pricing rater for factor lineage, caps/collars, and hardcoded magic numbers"
  - "Map dependency flow for our Excel rater"
negative_triggers:
  - "Build a brand-new Excel calculation model from scratch"
  - "Fit a log-link GLM and optimize renewal retention elasticity across dislocation bands"
  - "Extract policy wordings, exclusions, and limits from a PDF slip"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Confirm 3 concise rater scoping questions before mapping the rater (requesting the `.xlsx` rater if needed):
1. **Target Premium Output Cell(s):** Trace **Uncapped Technical Premium** vs. **Final Charged Premium (after Min Premium, Underwriter Discount, and Renewal Cap/Collar)**.
2. **Rater Audit Scope:** `[1] Factor Inventory` | `[2] Lookup Table Lineage` | `[3] Formula & Magic-Constant Hygiene` | `[4] One-Way (Ceteris Paribus) Sensitivity & Cap Leakage` | **`[5] Complete 4-Part Rater Audit (Recommended)`**.
3. **Sensitivity Sweep:** Numeric sweep (default `-20%` to `+20%` on exposure/TIV) and key categorical relativity steps.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Present a structured **Actuarial Rater Lineage & Sensitivity Blueprint** in plain pricing language (output HTML/Python code ONLY if explicitly requested):

### 1. Part 1 & Part 2 — Factor Inventory & End-to-End Rating Lineage
- Classify every input/table cell by pricing role: `Exposure Base` | `Base Rate` | `Multiplicative Relativity` | `ILF / Deductible Factor` | `Fixed Expense Fee` | `Min Premium / Renewal Cap-Collar`.
- Trace the exact hand-replicable quote chain:

$$
P_{\text{tech}} = E \cdot R_{\text{base}} \cdot \prod_{j=1}^m r_j \cdot \text{ILF}(L, D) + F_{\text{fixed}}, \qquad P_{\text{charged}} = \text{clip}(\max(P_{\min}, P_{\text{tech}}(1 - d_{\text{uw}})), P_{\text{exp}}(1 + c_{\min}), P_{\text{exp}}(1 + c_{\max}))
$$

### 2. Part 3 — Formula Governance & Hygiene Flags
Audit and flag: (1) **Embedded Magic Constants** (`* 1.075` or `/ 0.85` hardcoded inside formulas), (2) **Unguarded Lookups** (`VLOOKUP(..., TRUE)` or missing `IFERROR`/referral bounds), (3) **Orphan/Stale Tables** unreferenced by active formulas, and (4) **Volatile Links** (`OFFSET`, `INDIRECT`, external paths).

### 3. Part 4 — Required One-Way Sensitivity, Elasticity & Cap-Leakage Formulas
Hold all other inputs fixed at $\mathbf{x}_{-i}^{\text{base}}$ and vary one factor $x_i$ at a time:
- **Marginal Impact & Arc Elasticity:**

$$
\Delta P(x_i) = P(x_i, \mathbf{x}_{-i}^{\text{base}}) - P(\mathbf{x}^{\text{base}}), \qquad \varepsilon_i = \frac{\Delta P / P(\mathbf{x}^{\text{base}})}{\Delta x_i / x_i^{\text{base}}}
$$

  Classify regimes: **Multiplicative Pass-Through** ($\varepsilon_i = 1.0$), **Additive Fee Dilution** ($0 < \varepsilon_i < 1.0$), or **Flatlined / Clipped** ($\varepsilon_i = 0$ because quote hits $P_{\min}$ or renewal collar $[c_{\min}, c_{\max}]$).
- **Capping Leakage & Off-Balance Verification:**

$$
\text{Net Capping Leakage} = \sum_q \left(P_{\text{charged}, q} - P_{\text{tech}, q}\right), \qquad \text{Collar Breach Rate} = \frac{\#\{q : P_{\text{charged}, q} \neq P_{\text{tech}, q}\}}{N_{\text{quotes}}}
$$

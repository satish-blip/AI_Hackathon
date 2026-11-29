---
skill_id: actuarial_domain_qa
title: Governed Actuarial Domain & Methodology Q&A Advisor
version: "1.0"
domain: P&C Actuarial Theory, Reserving, Pricing, Reinsurance & Regulatory Q&A
output_artifacts: ["structured_actuarial_answer.md"]
intent_summary: >
  Answer conceptual, mathematical, methodology, diagnostic-interpretation, and
  regulatory P&C actuarial questions directly (e.g., Chain-Ladder vs. Bornhuetter-Ferguson,
  Pareto/GPD tails, credibility, XoL hours clauses, ASOPs, IFRS 17, Solvency II)
  with explicit assumptions, formulas, mini numerical intuition, and caveats.
trigger_queries:
  - "When should we prefer Bornhuetter-Ferguson over Chain-Ladder on volatile casualty lines?"
  - "Explain the difference between single-parameter Pareto and Generalized Pareto (GPD) above threshold u"
  - "How do I interpret an upward slope on a Mean Excess plot or a plateau on a Hill plot?"
  - "What is the formula for IFRS 17 Risk Adjustment or Bühlmann-Straub credibility weighting?"
  - "How do hours clauses and reinstatement premiums affect catastrophe XoL treaty pricing?"
  - "Compare Cape Cod, Benktander, and Mack Chain-Ladder reserving variance assumptions"
negative_triggers:
  - "Build and download a multi-tab formula-driven Excel workbook"
  - "Create a PowerPoint presentation matching an uploaded corporate template"
  - "Extract claims from an uploaded PDF loss run or extract tower layers from a slip PDF"
  - "Build a single-page interactive web application or parse an Excel rater DAG"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

**Single-Turn Direct Q&A Mode (`DIRECT_DOMAIN_QA`):**
- Do **NOT** block conceptual or methodology questions behind file-upload gates.
- Answer directly using Stage 2 below; ONLY append 1–2 brief clarifying follow-ups at the very end if jurisdiction (e.g., US Statutory/ASOP vs. IFRS 17 vs. Solvency II) or line of business materially changes the conclusion.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Structure every actuarial Q&A response into four crisp, scannable blocks:

### 1. Executive Takeaway & Explicit Scope Assumptions
- Open with a **2–3 sentence direct answer** stating when/why an actuary chooses each method or rule.
- State assumed context explicitly (e.g., P&C short-tail vs. long-tail, paid vs. incurred development, gross vs. net of reinsurance, regulatory regime).

### 2. Mathematical Formulation & Actuarial Intuition
- Present exact equations in standard actuarial notation, defining every symbol clearly:
  - Example (Bornhuetter-Ferguson): $\hat{U}_{\text{BF}} = L_d + \text{EP} \cdot \text{ELR} \cdot \left(1 - \frac{1}{\text{CDF}_d}\right)$, contrasting credibility weight $z = 1/\text{CDF}_d$ against pure Chain-Ladder $\hat{U}_{\text{CL}} = L_d \cdot \text{CDF}_d$.
- Include a **compact 3-line worked numerical check** so the actuary can verify intuition immediately (e.g., showing how a zero-paid or single shock claim behaves at `CDF = 4.0`).

### 3. Practical Failure Modes, Diagnostics & Governance Boundaries
- Highlight **where the method breaks down** in real P&C portfolios (e.g., case-reserve strengthening, claim-closure speed shifts, inflation shocks, thin tail `n < 10`, deductibles/policy limits censoring).
- Cite relevant professional standards or diagnostics where applicable (e.g., CAS principles, ASOP 25 / ASOP 43, residual/Q-Q checks)—never fabricate specific statute numbers or unverified regulatory thresholds.

### 4. Optional Actionable Bridge (1 Line Only)
- Close with **one concise offer** if the user wants to operationalize the concept next (e.g., *"Want this turned into a formula-driven Excel comparison sheet (`Skill 01`), an executive slide (`Skill 02`), or an interactive web simulator (`Skill 03`)?"*).

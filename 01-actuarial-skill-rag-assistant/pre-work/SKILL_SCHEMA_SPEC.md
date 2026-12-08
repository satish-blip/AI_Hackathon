# Cost-Effective & Actuary-First Skill Schema Specification (`v2.3`)

This document defines the standardized **3-Block Markdown Schema** and **Hybrid Retrieval + Pre-Flight Router Contract** used across all **16 actuarial RAG skills (`01`–`16`)** in [`skills/`](./skills/). It is designed specifically for **Pricing, Reserving, Reinsurance & Valuation Actuaries**—keeping system prompts focused on the single matched workflow rather than stuffing all 16 playbooks at once, embedding explicit actuarial & statistical calculation formulas, preventing unrequested code dumps, and stopping false-positive template hijacking.

---

## 1. File Structure Overview

Every skill file MUST contain three clearly delimited blocks and keep its runtime payload (`Stage 1 + Stage 2`) under **1,100 tokens** (and YAML index header `<= 440` tokens) as internal context-hygiene caps:

```markdown
---
skill_id: unique_snake_case_id
title: Human-Readable Actuarial Skill Name
version: "2.3"
owner: "TBD"
last_peer_review: "TBD"
sources: ["Werner & Modlin", "ASOP 13"]
domain: P&C Actuarial Domain Category
output_artifacts: [".xlsx", ".md"]
intent_summary: >
  Crisp 1-2 sentence description of what actuarial deliverable this skill governs.
when_not_to_use: >
  Explicit boundary telling the Pre-Flight Router when NOT to enforce this skill's
  deliverable template (e.g., general onboarding, conceptual understanding, or review questions).
trigger_queries:
  - "Realistic pricing/reserving actuary build or extraction request 1"
  - "Realistic pricing/reserving actuary build or extraction request 2"
negative_triggers:
  - "Intent that shares keywords (e.g., rater or Excel) but belongs to another skill or advisory Q&A"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE
[Compact ~150-260 token actuarial scoping questions with concrete options & recommended defaults.]

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT
[Compact ~500-880 token actuarial deliverable structure, Required Actuarial & Statistical Calculation
Formulas, worked numerical spot-check, and PASS/FAIL governance checks — ZERO Python/HTML boilerplate.]
```

---

## 2. Three-Step Hybrid Retrieval & Pre-Flight Skill-Need Gate (`v2.3`)

| Pipeline Step | What Runs | Accuracy & Context Benefit |
| :--- | :--- | :--- |
| **Step 1 — Selectable Retriever (`hybrid_rrf`, `lexical_only`, `semantic_only`, `llm_full_catalog`)** | Combines `$0` Sparse Lexical (`IDF + asym + -0.30*neg + AnchorBoost`) with optional calibrated Dense Cosine + Weighted RRF (`k=60`, `0.40/0.40/0.20`). | Scales cleanly across all **16 skills**; rescues zero-overlap synonyms while keeping `$0` offline precision. |
| **Step 2 — Pre-Flight Skill-Need Router** | Evaluates **Top-3** candidates (or **All 16** in `llm_full_catalog` / auto-fallback) against `intent_summary`, `when_not_to_use`, `ONBOARD_OR_GOVERNANCE`, and `PURE_THEORY_QA` guards to choose: **`ENFORCE_SKILL`**, **`REFERENCE_ONLY`**, or **`NO_SKILL_NEEDED`**. | **Prevents "When Skills Harm":** Onboarding/sign-off queries (*"how to understand our rater"*) get P&C domain context (`REFERENCE_ONLY`); pure math Q&A routes directly to `NO_SKILL_NEEDED`. |
| **Turn 1 / Turn 2 Execution** | Injects only the Common Orchestrator + matched Skill (Stage 1 intake → Stage 2 execution blueprint). | Avoids stuffing all 16 playbooks into one prompt, preventing context dilution and instruction drift. |

---

## 3. Authoring Guardrails for Actuarial Skills

1. **Write for Actuaries & Specify Exact Statistical Math:** Describe workbook tabs, slide storyboards, rating flows, live Excel formulas (`SUMIFS`, `INDEX/MATCH`, `MIN/MAX`), and include a **`Required Actuarial & Statistical Calculation Formulas`** block (e.g., Volume-Weighted LDFs, CRLF, leveraged XoL trend, GLM Off-Balance, RARC/Mix-Shift, OEP/AEP TVaR, IFRS 17 LRC/LIC/RA, Day-Count Earned Exposure). **Never** instruct the LLM to dump `python-pptx`, `openpyxl`, or HTML/JS scripts unless the user explicitly asks for code.
2. **Always Define `when_not_to_use`:** Clearly state when a topic match should downgrade from `ENFORCE_SKILL` to `REFERENCE_ONLY` or `NO_SKILL_NEEDED`.
3. **Keep Token Budgets Lean:** `YAML Header <= 440` tokens, `Stage 1 <= 320` tokens, `Stage 1 + Stage 2 <= 1,100` tokens.
4. **Validate Before Committing:** Run `python3 01-actuarial-skill-rag-assistant/pre-work/scripts/verify_skills_and_tokens.py` to confirm all 16 YAML schemas/budgets, **77/77** Top-1 disambiguations, **25/25** Pre-Flight Router gates, **5/5** Hybrid RRF unit tests, and **19/19** worked-example math checks pass at `$0` API cost.

# Cost-Effective & Actuary-First Skill Schema Specification (`v2.0`)

This document defines the standardized **3-Block Markdown Schema** and **Pre-Flight Router Contract** used across all actuarial RAG skills in [`skills/`](./skills/). It is designed specifically for **Pricing & Reserving Actuaries**—minimizing token costs, preventing unrequested code dumps, and stopping false-positive template hijacking when the skill library is compact.

---

## 1. File Structure Overview

Every skill file MUST contain three clearly delimited blocks and keep its runtime payload (`Stage 1 + Stage 2`) under **1,100 tokens**:

```markdown
---
skill_id: unique_snake_case_id
title: Human-Readable Actuarial Skill Name
version: "2.0"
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
[Compact ~130-240 token actuarial scoping questions with concrete options & recommended defaults.]

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT
[Compact ~350-650 token actuarial deliverable structure, formula & tie-out standards,
plain-English communication rules, and PASS/FAIL governance checks — ZERO Python/library boilerplate.]
```

---

## 2. Two-Step Routing & Pre-Flight Skill-Need Gate

| Pipeline Step | What Runs | Accuracy & Cost Benefit |
| :--- | :--- | :--- |
| **Step 1 — Local Vector Shortlist (`ingest.py`)** | Scores `title + domain + intent_summary + trigger_queries` (contrasted with `negative_triggers`) locally. | **`$0.00` embedding API cost.** Shortlists Top-2 candidate skills in `< 1 ms`. |
| **Step 2 — Pre-Flight Skill-Need Router** | Evaluates the actuary's exact question against `intent_summary` + `when_not_to_use` to decide: **`ENFORCE_SKILL`**, **`REFERENCE_ONLY`**, or **`NO_SKILL_NEEDED`**. | **Prevents "When Skills Harm":** Advisory/onboarding queries (*"how to understand our rater"*) get P&C domain context (`REFERENCE_ONLY`) without forcing an unrequested HTML/PPT/Excel template. |
| **Turn 1 / Turn 2 Execution** | Injects only the needed stage (`STAGE 1` intake gate, `STAGE 2` blueprint, or `REFERENCE_ONLY` domain guardrails). | **~80%+ token savings** vs. stuffing all 7 skills, with zero unrequested Python/HTML code dumps. |

---

## 3. Authoring Guardrails for Actuarial Skills

1. **Write for Actuaries, Never Software Engineers:** Describe workbook tabs, slide storyboards, rating flows, Excel formulas (`SUMIFS`, `INDEX/MATCH`, `MIN/MAX`), and actuarial tie-outs in plain P&C language. **Never** instruct the LLM to dump `python-pptx`, `openpyxl`, or HTML/JS scripts unless the user explicitly asks for code.
2. **Always Define `when_not_to_use`:** Clearly state when a topic match should downgrade from `ENFORCE_SKILL` to `REFERENCE_ONLY`.
3. **Keep Token Budgets Lean:** `YAML Header <= 400` tokens (local index only), `Stage 1 <= 320` tokens, `Stage 1 + Stage 2 <= 1,100` tokens.
4. **Validate Before Committing:** Run `python3 01-actuarial-skill-rag-assistant/pre-work/scripts/verify_skills_and_tokens.py` to verify schema compliance, token budgets, Top-1 disambiguation, and Pre-Flight Router classifications.

# Cost-Effective Actuarial Skill Schema Specification (`v1.0`)

This document defines the standardized **3-Block Markdown Schema** used across all actuarial RAG skills in [`skills/`](./skills/). It is engineered specifically to minimize **embedding costs**, **runtime LLM input/output token spend**, and **retrieval false-positives** while enforcing strict actuarial governance.

---

## 1. File Structure Overview

Every skill file MUST contain three clearly delimited blocks and stay under **1,000 total tokens**:

```markdown
---
skill_id: unique_snake_case_id
title: Human-Readable Skill Name
version: "1.0"
domain: Actuarial Domain Category
output_artifacts: [".xlsx", ".md"]
intent_summary: >
  Crisp 1-2 sentence semantic description of what this skill does and when to trigger it.
trigger_queries:
  - "Realistic actuary query 1"
  - "Realistic actuary query 2"
negative_triggers:
  - "Intent that looks similar (e.g. mentions Excel) but belongs to another skill"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE
[Compact ~150-230 token rules instructing the AI to pause, ask scope/context questions,
present explicit numbered options, or request reference uploads BEFORE generating code/files.]

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT
[Compact ~500-700 token imperative rules, workbook/slide/UI schemas, formula & color standards,
audit trail requirements, and mandatory self-review / reconciliation checks.]
```

---

## 2. How the RAG Pipeline Uses This Schema to Cut Costs

| Pipeline Step | What Gets Embedded / Sent to the LLM | Cost & Accuracy Benefit |
| :--- | :--- | :--- |
| **Offline Indexing (`ingest.py`)** | Embed **only** `title + domain + intent_summary + trigger_queries` (plus `negative_triggers` for boundary contrast) using local `all-MiniLM-L6-v2` (ChromaDB default ONNX). Store Stage 1 and Stage 2 text in Chroma metadata. | **`$0.00` embedding API cost.** Prevents boilerplate governance rules from diluting vector similarity across Excel-heavy skills. |
| **Turn 1 — Intake Gate** | Retrieve Top-1 skill and inject **only `STAGE 1`** (~180 tokens) into a fast, low-cost model tier (e.g., `gpt-4o-mini`, `gemini-2.5-flash`, `claude-haiku`). | **~65–75% fewer input tokens** on Turn 1; avoids generating a complex deliverable on guessed requirements. |
| **Turn 2 — Governed Build** | Once the actuary answers Stage 1 questions (or explicitly says *"use defaults"*), inject **`STAGE 2`** (~550 tokens) alongside confirmed decisions. | Zero wasted retries; deterministic Python code generation (`openpyxl`, `python-pptx`, HTML/JSON) saves **3x–4x output tokens** vs. raw data streaming. |

---

## 3. Authoring Guardrails for New Skills

1. **Keep LLM Runtime Payload (`Stage 1 + Stage 2`) `<= 1,100` Tokens** (`Stage 1 <= 320` tokens, `Stage 2 <= 850` tokens; YAML frontmatter `<= 400` tokens is indexed locally and never sent to the LLM).
2. **Use Imperative Rules (`MUST`, `NEVER`), Tables, and Formula Patterns** instead of conversational prose.
3. **Include Explicit `negative_triggers`** whenever multiple skills share an output medium (such as `.xlsx` or `.html`).
4. **Always Include Both Human Governance & Automated Self-Review:**
   - Upfront clarification gate in `STAGE 1`.
   - Formula/visual audit trail + `PASS`/`FAIL` reconciliation checks in `STAGE 2`.
5. **Validate Before Committing:** Run `python3 01-actuarial-skill-rag-assistant/pre-work/scripts/verify_skills_and_tokens.py` to check schema compliance, token budgets, and Top-1 query routing.

# Project 01 (`pre-work`) — Governed Actuarial Skill Library for RAG

This `pre-work/` directory contains our team's **curated, token-optimized Markdown Skill Library** (`v1.0`) designed for the **Actuarial Skill-Augmented RAG Assistant**. While the engineering track builds the core RAG pipeline, these **6 production-minded actuarial skills** establish our institutional standards across Excel modeling, executive presentations, interactive web apps, policy analysis, loss run extraction, and rater lineage mapping.

---

## 1. Included Actuarial Skills (`skills/`)

| # | Skill File | `skill_id` | Target Output(s) | Core Governance & Actuarial Capabilities |
| :--- | :--- | :--- | :--- | :--- |
| **01** | [`01_excel_governance_modeling.md`](./skills/01_excel_governance_modeling.md) | `excel_governance_modeling` | `.xlsx` + Audit Notes | Left-to-right `Docs -> Inputs -> Calc -> Outputs -> Checks` flow, strict color coding, 100% formula-driven (zero VBA, zero PivotTables, zero external links), complex formula guide, and automated `PASS`/`FAIL` checks. |
| **02** | [`02_consulting_ppt_builder.md`](./skills/02_consulting_ppt_builder.md) | `consulting_ppt_builder` | `.pptx` + Storyboard | Prompts for `>=1` company reference `.pptx` (with color-override option), locks to corporate theme, asks `Low`/`Medium`/`High` text-vs-infographic density, uses CoT storyboarding + flowcharts/infographics, and ends with a design justification. |
| **03** | [`03_governed_web_app_builder.md`](./skills/03_governed_web_app_builder.md) | `governed_web_app_builder` | Web App + `AUDIT_TRAIL.md` + `.xlsx` Mirror | Adapts the Project 02 governance blueprint: mandatory Human Decision Handover, single-page calm UI, dual-method checks, top-right `ⓘ` chart reading guides, and a seed-matched formula-driven Excel mirror. |
| **04** | [`04_policy_document_analyzer.md`](./skills/04_policy_document_analyzer.md) | `policy_document_analyzer` | `.xlsx` + Chat Highlights | Contextualized for P&C/Reinsurance actuaries; upfront scope picker (`Structure`, `Coverages`, `Exclusions`, `All`); outputs Schedule, Perils, Limits & Aggregate Deductibles by Peril/Region, Insurance Tower View, Exclusions/Amendments, and Premium/Share in Excel. |
| **05** | [`05_loss_run_extractor.md`](./skills/05_loss_run_extractor.md) | `loss_run_extractor` | `.xlsx` + Chat Summary | Extracts granular claims in English from PDF/Excel loss runs, ties out totals against source control figures (`PASS`/`FAIL`), and delivers both a chat summary and **100% formula-driven** Excel sheets by Year, Peril, Location, and Largest Losses. |
| **06** | [`06_excel_rater_dependency_graph.md`](./skills/06_excel_rater_dependency_graph.md) | `excel_rater_dependency_graph` | Interactive `.html` + `.xlsx` Lineage | Parses Excel raters across 4 views: `Factors`, `Factor Relations`, `Full Dependency Graph` (flagging magic numbers/orphans), and `Ceteris Paribus Premium Impact` (one-way sensitivity holding all other inputs fixed). |

---

## 2. Why This Library Is Cost-Effective for RAG

See [`SKILL_SCHEMA_SPEC.md`](./SKILL_SCHEMA_SPEC.md) for the full specification:
- **`$0.00` Local Embedding Index:** Only the compact YAML frontmatter (`intent_summary` + `trigger_queries` + `negative_triggers`) is embedded using local `all-MiniLM-L6-v2` (ChromaDB default ONNX), maximizing cosine disambiguation across the four Excel-related skills without paid API calls.
- **Two-Stage Runtime Prompt Injection (`<!-- STAGE_SPLIT -->`):**
  - **Turn 1 (Intake Gate):** Injects only `STAGE 1` (~180–230 tokens) into a fast/low-cost LLM tier to ask mandatory clarifying/scope questions first—saving **~65–75% of input tokens** and preventing wasted full-artifact retries.
  - **Turn 2 (Execution Blueprint):** Injects `STAGE 2` (~500–700 tokens) only after user confirmation, using code-offloaded generation (`openpyxl`, `python-pptx`, HTML/JSON) to cut expensive LLM output tokens by **3x–4x**.

---

## 3. Local Verification & Routing Benchmark (`$0` API Cost)

Run the standalone standard-library verification script from the repository root to validate YAML metadata, `<!-- STAGE_SPLIT -->` delimiters, token budgets, and Top-1 retrieval accuracy across 24 realistic actuarial test queries:

```bash
python3 01-actuarial-skill-rag-assistant/pre-work/scripts/verify_skills_and_tokens.py
```

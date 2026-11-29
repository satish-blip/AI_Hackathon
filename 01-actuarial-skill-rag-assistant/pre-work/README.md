# Project 01 (`pre-work` `v2.0`) — Pre-Flight Skill-Need Router, Actuary-First Skills & Live Gemini Studio

This `pre-work/` directory contains our **7 Actuary-First `v2.0` RAG Skills**, **Pre-Flight Skill-Need Router**, **Common Actuarial Orchestrator (`v1.1`)**, **3-Sheet Pipeline Architecture PDF**, **15-Query Pricing Actuary Benchmark (`RAG_vs_Raw_Benchmark.xlsx`)**, and the **Live Gemini Comparison Studio**.

---

## 1. Quick Start — Open the Live Multi-Provider LLM Comparison Studio

- **Open Live Web App (GitHub Pages):** **[Launch Actuarial Skill-RAG Live Proof Studio ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/app/standalone_studio.html?v=multiprovider)** *(source at [`app/standalone_studio.html`](./app/standalone_studio.html))*.

### Key Capabilities in `v2.0`
1. **Multi-Provider LLM Support (8 Providers + Custom Gateway):** Switch seamlessly between **Google Gemini, OpenAI (GPT / o-series), Anthropic (Claude), OpenRouter, Groq, Mistral AI, DeepSeek, and Azure OpenAI / Custom OpenAI-Compatible Gateways**, with per-provider `sessionStorage` key memory, live model sync, and custom model ID override.
2. **Pre-Flight Skill-Need Router (Prevents "When Skills Harm"):** Before generating a response, the router evaluates the exact question against candidate skills and `when_not_to_use` boundaries to choose one of three lanes:
   - **`ENFORCE_SKILL`:** User explicitly wants that skill's deliverable planned, built, or extracted.
   - **`REFERENCE_ONLY`:** Question touches a skill topic (e.g., *"how can I go about understanding our new rater model"*), borrowing P&C domain concepts **without** forcing unrequested HTML/PPT/Excel templates.
   - **`NO_SKILL_NEEDED`:** Direct P&C pricing/reserving Q&A with standard actuarial formulas and worked numerical intuition.
3. **Actuary-First `v2.0` Skills (Zero Unrequested Python/Code Bloat):** All 7 skills are written in plain P&C actuarial language—producing slide storyboards, sheet-by-sheet workbook layouts, Excel formulas, slip towers, and tie-out checks rather than dumping raw Python/HTML scripts.
4. **Static `50% / 50%` Colored Scrollable UI:** Both boxes start blank at a locked `620px` height with internal scrolling—**Warm Amber** for *Without RAG (Raw Prompt)* vs. **Crisp Emerald/Teal** for *With Actuarial Skill-RAG*.
5. **Built-In 15-Query Pricing Actuary Benchmark (`.xlsx`):** Click **📊 15-Query Actuary Benchmark (.xlsx)** in the Studio header (or run [`scripts/run_benchmark.py`](./scripts/run_benchmark.py) with `--provider gemini|openai|anthropic|openrouter|groq|mistral|deepseek|custom`) to test 5 Analyst, 5 Mid-Level, and 5 Senior pricing queries live and export [`benchmark/RAG_vs_Raw_Benchmark.xlsx`](./benchmark/RAG_vs_Raw_Benchmark.xlsx).

---

## 2. Pipeline Architecture PDF, Benchmark Workbook & Sample Outputs

- **Pipeline Deck (`v2.0`):** **[`docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf`](./docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf)** ([Open Direct PDF in Browser ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf))
- **15-Query Pricing Actuary Benchmark Workbook:** [`benchmark/RAG_vs_Raw_Benchmark.xlsx`](./benchmark/RAG_vs_Raw_Benchmark.xlsx) (`Query Level | Query | Without RAG | With RAG` + live `COUNTIFS` scorecard tab)
- **Saved Reference Deliverables (`app/sample_outputs/`):**
  - [`governed_excel_pricing_demo.xlsx`](./app/sample_outputs/governed_excel_pricing_demo.xlsx) — 5-tab left-to-right formula-driven pricing workbook
  - [`policy_tower_analysis_demo.xlsx`](./app/sample_outputs/policy_tower_analysis_demo.xlsx) — Actuarial policy schedule, peril/region deductibles, formula-checked Insurance Tower & exclusions
  - [`loss_run_reconciled_demo.xlsx`](./app/sample_outputs/loss_run_reconciled_demo.xlsx) — Standardized English claims, carrier control tie-out (`PASS`), and `SUMIFS`/`COUNTIFS` summary sheets
  - **[Launch Interactive Rater Dependency Explorer Demo ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/app/sample_outputs/rater_dependency_explorer_demo.html)** *(source: [`rater_dependency_explorer_demo.html`](./app/sample_outputs/rater_dependency_explorer_demo.html))*
- **Schema & Orchestrator:** [`SKILL_SCHEMA_SPEC.md`](./SKILL_SCHEMA_SPEC.md) & [`prompts/00_common_orchestrator.md`](./prompts/00_common_orchestrator.md)

---

## 3. Complete `v2.0` Actuary-First 7-Skill Registry (`skills/`)

| # | Skill File | `skill_id` | Target Output(s) | Actuary-First Governance & `when_not_to_use` Boundary |
| :--- | :--- | :--- | :--- | :--- |
| **01** | [`01_excel_governance_modeling.md`](./skills/01_excel_governance_modeling.md) | `excel_governance_modeling` | `.xlsx` Blueprint | Left-to-right `Notes -> Inputs -> Calculations -> Summary -> Checks`, standard color rules, 100% live Excel formulas (no PivotTables/VBA), worked check. |
| **02** | [`02_consulting_ppt_builder.md`](./skills/02_consulting_ppt_builder.md) | `consulting_ppt_builder` | Slide Storyboard | **Zero Python scripts.** Executive Pyramid storyline, Action-Title Storyboard Table, rate-change waterfalls, sample quote walks & underwriter takeaways. |
| **03** | [`03_governed_web_app_builder.md`](./skills/03_governed_web_app_builder.md) | `governed_web_app_builder` | Tool Spec + `.xlsx` Mirror | Upfront assumption sign-off, plain-English `AUDIT_TRAIL.md`, MLE vs. Method-of-Moments check, `ⓘ` chart reading guides & shared-seed Excel mirror. |
| **04** | [`04_policy_document_analyzer.md`](./skills/04_policy_document_analyzer.md) | `policy_document_analyzer` | Slip & Tower Tables | 4 review scopes; tabulates Schedule, Perils, Peril×Region Deductibles, formula-checked Insurance Tower (Exhaustion, ROL, Continuity) & Exclusions. |
| **05** | [`05_loss_run_extractor.md`](./skills/05_loss_run_extractor.md) | `loss_run_extractor` | Tie-Out + `SUMIFS` Tabs | Standardized English claims, carrier control-total tie-out (`PASS`/`FAIL`), and 100% formula-driven Year, Peril, Location, and Top-10 sheets. |
| **06** | [`06_excel_rater_dependency_graph.md`](./skills/06_excel_rater_dependency_graph.md) | `excel_rater_dependency_graph` | Rater Lineage Audit | Factor Inventory, Lookup Walk, magic-constant flags & One-Way (*Ceteris Paribus*) sensitivity (`REFERENCE_ONLY` on rater onboarding queries). |
| **07** | [`07_actuarial_domain_qa.md`](./skills/07_actuarial_domain_qa.md) | `actuarial_domain_qa` | Direct P&C Advisory | Single-turn conceptual, pricing, reserving, credibility & reinsurance Q&A with formulas, 3-line numerical checks, and portfolio caveats. |

---

## 4. Verification & Live 15-Query Benchmark Commands

```bash
# 1. Verify v2.0 schemas, zero-code hygiene, token budgets, 41 disambiguation queries & 16 router gates ($0 API cost)
python3 01-actuarial-skill-rag-assistant/pre-work/scripts/verify_skills_and_tokens.py

# 2. Execute all 15 Analyst / Mid-Level / Senior queries live on Gemini & generate RAG_vs_Raw_Benchmark.xlsx
GEMINI_API_KEY="your_key_here" python3 01-actuarial-skill-rag-assistant/pre-work/scripts/run_benchmark.py
```

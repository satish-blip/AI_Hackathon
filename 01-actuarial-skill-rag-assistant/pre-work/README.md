# Project 01 (`pre-work`) — Governed Actuarial Skill Library & Zero-API RAG Studio

This `pre-work/` directory contains our complete **7-Skill Actuarial RAG Library**, **Common Multi-Turn & Q&A Orchestrator**, **3-Sheet Pipeline Architecture PDF**, and an interactive **Zero-API-Key View B Web Studio** featuring live custom query testing, two-method comparisons, copy-ready governed prompts, real downloadable `.xlsx`/`.html` reference outputs, and a **live reactive `<svg>` pipeline visualizer**.

---

## 1. Quick Start — Open the Live Interactive View B Studio (`$0` / No API Key)

- **Option A — Open Live Web Page (GitHub Pages — Zero Install):** **[Launch Actuarial Skill-RAG Studio ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/app/standalone_studio.html)** *(opens directly as a rendered interactive web app in your browser; HTML source at [`app/standalone_studio.html`](./app/standalone_studio.html))*.
- **Option B — Local Python Server (with persistent disk `queries.jsonl` logging):**
  ```bash
  python3 01-actuarial-skill-rag-assistant/pre-work/app/server.py --port 8505
  ```

Inside the Studio you can:
1. **Try It Yourself (Live Query Sandbox):** Type any arbitrary P&C actuarial request or conceptual question—or click 8 starter presets—and compare **Ungoverned Baseline vs. Two-Stage Skill-RAG** (and **Naive Keyword vs. Block-0 Contrastive Router**).
2. **Walk Through Stage 1 → Stage 2 (or Fast-Path Q&A):** Select Stage-1 clarification options, copy the assembled governed prompt in 1 click for any internal corporate LLM, and download pre-verified `.xlsx` / `.html` outputs.
3. **Inspect the Live Reactive `<svg>` Pipeline:** Watch active nodes, threshold gates (`τ = 0.32`), and token telemetry update dynamically underneath as you interact above.

---

## 2. Pipeline Architecture PDF & Saved Reference Outputs

- **Pipeline Deck:** **[`docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf`](./docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf)** ([Open Direct PDF in Browser ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf)) — 3-sheet executive visual walkthrough of offline `$0` indexing, dual-lane runtime routing, 7-skill disambiguation, token cost math, and View B Studio architecture.
- **Saved Reference Deliverables (`app/sample_outputs/`):**
  - [`governed_excel_pricing_demo.xlsx`](./app/sample_outputs/governed_excel_pricing_demo.xlsx) — 5-tab left-to-right formula-driven pricing workbook (`Docs`, `Inputs`, `Calculations`, `Outputs`, `Checks`)
  - [`policy_tower_analysis_demo.xlsx`](./app/sample_outputs/policy_tower_analysis_demo.xlsx) — Actuarial policy schedule, peril/region aggregate deductibles, formula-checked Insurance Tower & exclusions
  - [`loss_run_reconciled_demo.xlsx`](./app/sample_outputs/loss_run_reconciled_demo.xlsx) — Standardized English claims, PDF control tie-out (`PASS`), and `SUMIF`/`COUNTIF` summary sheets
  - **[Launch Interactive Rater Dependency Explorer Demo ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/app/sample_outputs/rater_dependency_explorer_demo.html)** *(source: [`rater_dependency_explorer_demo.html`](./app/sample_outputs/rater_dependency_explorer_demo.html))* — Interactive 4-tab Excel Rater DAG & *Ceteris Paribus* premium sensitivity explorer
- **Schema & Orchestrator:** [`SKILL_SCHEMA_SPEC.md`](./SKILL_SCHEMA_SPEC.md) & [`prompts/00_common_orchestrator.md`](./prompts/00_common_orchestrator.md)

---

## 3. Complete 7-Skill Registry (`skills/`)

| # | Skill File | `skill_id` | Target Output(s) | Core Governance & Actuarial Capabilities |
| :--- | :--- | :--- | :--- | :--- |
| **01** | [`01_excel_governance_modeling.md`](./skills/01_excel_governance_modeling.md) | `excel_governance_modeling` | `.xlsx` + Audit Notes | Left-to-right `Docs -> Inputs -> Calc -> Outputs -> Checks` flow, color coding, 100% formulas (zero VBA, zero PivotTables, zero external links), complex formula guide, and `PASS`/`FAIL` checks. |
| **02** | [`02_consulting_ppt_builder.md`](./skills/02_consulting_ppt_builder.md) | `consulting_ppt_builder` | `.pptx` + Storyboard | Prompts for `>=1` company reference `.pptx` (+ color override), `Low`/`Medium`/`High` text-vs-infographic density, CoT storyboarding + flowcharts/infographics, and closing design justification. |
| **03** | [`03_governed_web_app_builder.md`](./skills/03_governed_web_app_builder.md) | `governed_web_app_builder` | Web App + `AUDIT_TRAIL.md` + `.xlsx` Mirror | Human Decision Handover gate, calm single-page UI, dual-method checks, top-right `ⓘ` chart reading guides, and seed-matched formula-driven Excel mirror. |
| **04** | [`04_policy_document_analyzer.md`](./skills/04_policy_document_analyzer.md) | `policy_document_analyzer` | `.xlsx` + Chat Highlights | Actuarial wording/slip analyzer; upfront scope options (`Structure`, `Coverages`, `Exclusions`, `All`); outputs Schedule, Perils, Peril/Region Aggregate Deductibles, Insurance Tower View, Exclusions, and Premium/Share in Excel. |
| **05** | [`05_loss_run_extractor.md`](./skills/05_loss_run_extractor.md) | `loss_run_extractor` | `.xlsx` + Chat Summary | Standardized English claim extraction, PDF/Excel control tie-out (`PASS`/`FAIL`), chat digest, and **100% formula-driven** Excel sheets by Year, Peril, Location, and Largest Losses. |
| **06** | [`06_excel_rater_dependency_graph.md`](./skills/06_excel_rater_dependency_graph.md) | `excel_rater_dependency_graph` | Interactive `.html` + `.xlsx` Lineage | 4-view Excel rater explorer: `Factors`, `Factor Relations`, `Full Dependency Graph` (flagging magic numbers/orphans), and `Ceteris Paribus Premium Impact` (one-way sensitivity holding others constant). |
| **07** | [`07_actuarial_domain_qa.md`](./skills/07_actuarial_domain_qa.md) | `actuarial_domain_qa` | Direct Structured Q&A | Single-turn conceptual, mathematical, diagnostic & regulatory Q&A (plus `< 0.32` safety threshold fallback so domain questions never trigger false file-upload gates). |

---

## 4. Run the Automated 30-Query Benchmark (`$0` API Cost)

```bash
python3 01-actuarial-skill-rag-assistant/pre-work/scripts/verify_skills_and_tokens.py
```

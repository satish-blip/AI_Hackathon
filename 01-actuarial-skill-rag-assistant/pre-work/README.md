# Project 01 (`pre-work`) — Governed Actuarial Skill Library & Zero-API RAG Studio

This `pre-work/` directory contains our complete **7-Skill Actuarial RAG Library**, **Common Multi-Turn & Q&A Orchestrator**, **3-Sheet Pipeline Architecture PDF**, and an interactive **Zero-API-Key View B Web Studio** featuring live custom query testing, two-method comparisons, copy-ready governed prompts, real downloadable `.xlsx`/`.html` reference outputs, and a **live reactive `<svg>` pipeline visualizer**.

---

## 1. Quick Start — Open the Live Gemini Comparison Studio

- **Open Live Web App (GitHub Pages):** **[Launch Actuarial Skill-RAG Live Proof Studio ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/app/standalone_studio.html)** *(source at [`app/standalone_studio.html`](./app/standalone_studio.html))*.

### How the Live Proof Works
1. **Starts Completely Blank:** Both **Without Skill-RAG** and **With Actuarial Skill-RAG** panels open empty—zero pre-baked or canned outputs.
2. **Connect Your Gemini API Key (Browser Memory Only):** Paste your Gemini key (`sessionStorage` only—never sent to GitHub), pick `gemini-2.5-flash` (or `flash-lite` / `pro`), and choose **Execution Plan & Formula Spec (Low Credit Cost)** or **Full Deliverable Generation**.
3. **Run Live Parallel Comparison:** Type any actuarial task or domain question and click **Run Live Gemini Comparison →** to watch the exact same Gemini model answer **unassisted** on the left vs. **Skill-RAG governed** on the right in real time, complete with live millisecond latency, real `usageMetadata` token counts, inspectable raw prompts, and the reactive `<svg>` pipeline below.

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

# Project 01 (`pre-work` `v2.3`) — 16-Skill Hybrid Lexical + Semantic RRF, Blind Human Arena & Pre-Flight Router

This `pre-work/` directory contains our **16 Actuary-First `v2.3` RAG Skills**, **Optional Hybrid Retrieval (`Lexical + Dense Semantic RRF Fusion`)**, **Anti-Hijacking Pre-Flight Skill-Need Router**, **Common Actuarial Orchestrator**, **Zero-Leak Blind Human Scoring Mode & Human Preference Database (`🗂️ Human Database`)**, **Technical Architecture Deep-Dive Docs (`.md` + 5-Page `.pdf`)**, **15-Query Side-by-Side Actuary Test Pack (`Actuary_SideBySide_Human_Test_Pack.xlsx`)**, and the **Live Multi-Provider Comparison Studio**.

---

## 1. Quick Start — Open the Live Multi-Provider Hybrid-RAG Studio

- **Open Live Web App (GitHub Pages):** **[Launch Actuarial Skill-RAG Live Proof Studio ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/app/standalone_studio.html?v=v2.3-blind-arena)** *(source at [`app/standalone_studio.html`](./app/standalone_studio.html))*.

### Key Capabilities in `v2.3`
1. **16 Specialized P&C Actuarial Skills (`01`–`16`) with Explicit Statistical Equations:** Refined original `01`–`07` (fixing edge cases on loss triangles & Bühlmann-Straub estimators, raising generation cap to `2,800`) and added **9 core P&C workflows (`08`–`16`)**: *Loss Triangles & IBNR, Portfolio Rate Indication, Reinsurance XoL Treaty Pricing, GLM Relativity & Retention Optimization, Portfolio `RARC` & `AvE` Monitoring, Nat Cat `OEP`/`AEP` `PML`, IFRS 17 `LRC`/`LIC`/`RA`, `ASOP 23` Policy-Claims Data Audit, and Non-Technical Stakeholder Communication*.
2. **Selectable 4-Mode Retrieval Pipeline (`Retrieval` Dropdown):**
   - **`hybrid_rrf` (Default):** Combines `$0` Sparse Lexical (`IDF + asym + -0.30·neg + AnchorBoost`) with calibrated **Dense Embeddings** via **Weighted Reciprocal Rank Fusion (`k=60`, `S_hybrid = 0.40·S_lex + 0.40·S_sem + 0.20·RRF_norm`)** and renders `Lex / Sem / RRF` sub-tags in a scrollable 16-skill rail.
   - **`lexical_only`:** Strict `$0` deterministic TF-IDF + Anchor routing (`< 2 ms`).
   - **`semantic_only`:** Dense cosine calibrated via `clamp((cos - 0.35) / 0.55, 0, 0.98)`.
   - **`llm_full_catalog`:** Passes **all 16 skills** directly to the Pre-Flight Router LLM.
   - **Graceful Auto-Fallback:** Providers without browser embeddings (`Anthropic`, `Groq`, `DeepSeek`, or blocked custom gateways) automatically fall back to **Lexical + Full-Catalog (All 16) Pre-Flight LLM Router**.
3. **Zero-Leak Blind Human Scoring Mode (`🙈 Blind Scoring Mode`) & Preference Database (`🗂️ Human Database`):** Actuaries can type any query, inspect two randomized neutral panels (**Response A** vs. **Response B**) with hidden styling, routing badges, timing, and prompt details until voting, choose the winner (`Response A`, `Response B`, `Tie`, or `Both Weak`), reveal true identities post-vote, persist `{question, output_without_rag, output_with_rag, winner, notes}` to browser `localStorage` (and local `human_evaluations.jsonl` via `server.py`), merge team files, and export to `.xlsx`, `.csv`, or `.jsonl`.
4. **Dual-Guard Pre-Flight Router:** Separates **`ENFORCE_SKILL`**, **`REFERENCE_ONLY`** (onboarding/governance sign-off via `ONBOARD_OR_GOVERNANCE`), and **`NO_SKILL_NEEDED`** (theory/formulas via `PURE_THEORY_QA`).
5. **Multi-Provider LLM Support (8 Providers + Locked `50% / 50%` `620px` UI):** Google Gemini, OpenAI, Anthropic Claude, OpenRouter, Groq, Mistral AI, DeepSeek, and Azure/Custom Gateways (`sessionStorage` key isolation).
6. **15-Query Side-by-Side Actuary Test Pack (`.xlsx`):** Click **🧪 15-Query Actuary Test Pack (.xlsx)** to run all 15 queries across Unassisted Raw vs. Skill-RAG and export `Actuary_SideBySide_Human_Test_Pack.xlsx` with blank human-scoring sheets for actuaries to test and judge directly.

---

## 2. Technical Architecture Docs, Pipeline Deck & Sample Outputs

- **Plain-English Guide (Non-Technical Overview + Decision Math):**
  - **6-Page PDF Guide:** **[`docs/How-Actuarial-Skill-RAG-Works-Plain-English-Guide.pdf`](./docs/How-Actuarial-Skill-RAG-Works-Plain-English-Guide.pdf)** ([Open Direct PDF in Browser ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/docs/How-Actuarial-Skill-RAG-Works-Plain-English-Guide.pdf)) — *Background on AI/RAG/Skills, 6-term glossary, plain-English decision table + math, worked rank/floor examples, verbatim Router prompt, 16-skill map, and one-click Excel/PPT/Graph guide.*
- **Deep Technical Architecture Specification (`v2.3`):**
  - **Markdown Spec:** **[`docs/TECHNICAL_ARCHITECTURE.md`](./docs/TECHNICAL_ARCHITECTURE.md)** *(16-skill registry, lexical/dense/RRF math, Pre-Flight Router dual guards, and Section 9 human evaluation methodology vs. AI screening background)*
  - **Executive 5-Page PDF Deep-Dive:** **[`docs/Technical-Architecture-Deep-Dive.pdf`](./docs/Technical-Architecture-Deep-Dive.pdf)** ([Open Direct PDF in Browser ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/docs/Technical-Architecture-Deep-Dive.pdf?v=v2.2-human-eval))
- **Downloadable 16-Skill Pack (`.zip`):**
  - **All 16 `v2.3` Skills + Orchestrator + Schema:** **[`downloads/actuarial-rag-skills-v2.3.zip`](./downloads/actuarial-rag-skills-v2.3.zip)** ([Direct Download `.zip` ⬇](https://github.com/satish-blip/AI_Hackathon/raw/main/01-actuarial-skill-rag-assistant/pre-work/downloads/actuarial-rag-skills-v2.3.zip)) — *Drop-in bundle containing `skills/01..16_*.md`, `prompts/00_common_orchestrator.md`, and `SKILL_SCHEMA_SPEC.md` for passing directly to another coding agent or Codespace.*
- **Codespace End-to-End Replication Prompts (`.md`):**
  - **Prompt 1 — Base Static Studio + Local FLAN-T5 → Qwen2.5 Models:** **[`docs/CODESPACE_REPLICATION_PROMPT.md`](./docs/CODESPACE_REPLICATION_PROMPT.md)** *(recreates the full `v2.3` static baseline Studio inside a GitHub Codespace with local HuggingFace/Ollama models alongside the 8 cloud API-key providers)*
  - **Prompt 2 — Dual-Version Showcase (`v1` Static vs. `v2` Dynamic Router Calibration + GitHub DB):** **[`docs/DYNAMIC_ROUTER_CALIBRATION_PROMPT.md`](./docs/DYNAMIC_ROUTER_CALIBRATION_PROMPT.md)** *(extends the Codespace build to serve both `/v1` Static Baseline and `/v2` Dynamic Router Calibration side by side, with a GitHub-hosted `calibration-data` branch database so router learning persists across closed tabs and sessions)*
  - **Prompt 3 — Replicated Repo Alignment & Copilot Self-Review Fix Prompt:** **[`docs/COPILOT_ALIGNMENT_FIX_PROMPT.md`](./docs/COPILOT_ALIGNMENT_FIX_PROMPT.md)** *(surgical fix prompt for `hackathon-brown-sheep-86/Actuarial-Skill-Augmented-RAG-Assistant` covering non-Gemini cloud API fixes, Local Model Skill-RAG injection, exact UI colors/usability parity, real CI verifier, docs/PPTX alignment, and a mandatory self-review gate)*
- **Editable Executive & Technical Appendix Deck (`.pptx`):**
  - **11-Slide Editable PowerPoint:** **[`docs/Actuarial-Skill-RAG-Executive-Deck.pptx`](./docs/Actuarial-Skill-RAG-Executive-Deck.pptx)** *(4-slide executive deck: Cover, Problem, 4-Stage Solution & Pipeline, Blind Test Outputs & Recommendation + 7-slide Technical Appendix covering intuitive approach, math, implementation & design rationale for every stage; built via [`scripts/build_executive_deck.py`](./scripts/build_executive_deck.py) and verified via [`scripts/gate_check_pptx.py`](./scripts/gate_check_pptx.py))*
- **Animated Assembly-Line Pipeline Prototype (SVG + Presentation Mode + `.mp4` Videos):**
  - **Interactive Presentation Animation:** **[`docs/rag_assembly_line_animation.html`](./docs/rag_assembly_line_animation.html)** ([Open Live Animation in Browser ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/docs/rag_assembly_line_animation.html)) — *Lemo-Opuscar Assembly-Line Diagram SVG prototype showing a query dropping from STN 01, scanning & pushing the skill down onto the middle roller at STN 02, router inspection at STN 03, hydraulic skill press at STN 04, and full chamber entry at STN 05.*
  - **PowerPoint-Ready `.mp4` Video (20s — Scenario 1: Skill 08 Build):** **[`docs/Actuarial-Skill-RAG-Assembly-Line.mp4`](./docs/Actuarial-Skill-RAG-Assembly-Line.mp4)** ([Download `.mp4` ⬇](https://github.com/satish-blip/AI_Hackathon/raw/main/01-actuarial-skill-rag-assistant/pre-work/docs/Actuarial-Skill-RAG-Assembly-Line.mp4)) — *`1280×620` @ 24fps H.264, ready to drop straight onto Slide 3.*
  - **PowerPoint-Ready `.mp4` Video (60s — All 3 Scenarios):** **[`docs/Actuarial-Skill-RAG-Assembly-Line-All-Scenarios.mp4`](./docs/Actuarial-Skill-RAG-Assembly-Line-All-Scenarios.mp4)** ([Download `.mp4` ⬇](https://github.com/satish-blip/AI_Hackathon/raw/main/01-actuarial-skill-rag-assistant/pre-work/docs/Actuarial-Skill-RAG-Assembly-Line-All-Scenarios.mp4)) — *Full 3-scenario showcase (`Skill 08 Build` → `Bypass Theory` → `Skill 16 CFO`).*
- **Overview Pipeline Deck:** **[`docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf`](./docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf)** ([Open Direct PDF in Browser ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf))
- **Reference Comparison Workbook:** [`benchmark/RAG_vs_Raw_Benchmark.xlsx`](./benchmark/RAG_vs_Raw_Benchmark.xlsx) *(prior automated screening dataset — not used as project KPIs)*
- **Saved Reference Deliverables (`app/sample_outputs/`):**
  - [`governed_excel_pricing_demo.xlsx`](./app/sample_outputs/governed_excel_pricing_demo.xlsx) — 5-tab left-to-right formula-driven pricing workbook
  - [`policy_tower_analysis_demo.xlsx`](./app/sample_outputs/policy_tower_analysis_demo.xlsx) — Actuarial policy schedule, peril/region deductibles, formula-checked Insurance Tower & exclusions
  - [`loss_run_reconciled_demo.xlsx`](./app/sample_outputs/loss_run_reconciled_demo.xlsx) — Standardized English claims, carrier control tie-out (`PASS`), and `SUMIFS`/`COUNTIFS` summary sheets
  - **[Launch Interactive Rater Dependency Explorer Demo ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/app/sample_outputs/rater_dependency_explorer_demo.html)** *(source: [`rater_dependency_explorer_demo.html`](./app/sample_outputs/rater_dependency_explorer_demo.html))*
- **Schema & Orchestrator:** [`SKILL_SCHEMA_SPEC.md`](./SKILL_SCHEMA_SPEC.md) & [`prompts/00_common_orchestrator.md`](./prompts/00_common_orchestrator.md)

---

## 3. Complete `v2.3` Actuary-First 16-Skill Registry (`skills/`)

| # | Skill File | `skill_id` | Target Output(s) | Core Actuarial Scope & Encoded Statistical Math |
| :- | :--- | :--- | :--- | :--- |
| **01** | [`01_excel_governance_modeling.md`](./skills/01_excel_governance_modeling.md) | `excel_governance_modeling` | `.xlsx` Blueprint | Left-to-right 5-tab pricing model, on-level exposure, mid-point trend, basic-limit cap + ILF, `(1-V-Q)` gross-up. |
| **02** | [`02_consulting_ppt_builder.md`](./skills/02_consulting_ppt_builder.md) | `consulting_ppt_builder` | Slide Storyboard | Pyramid storyline, Action Titles & sequential multiplicative-to-additive rate-change waterfalls (zero plug). |
| **03** | [`03_governed_web_app_builder.md`](./skills/03_governed_web_app_builder.md) | `governed_web_app_builder` | Tool Spec + `.xlsx` Mirror | Upfront sign-off, Lognormal MLE/MoM, Gamma, Pareto Hill $`\hat{\alpha}`$ & `SE`, `VaR`/`TVaR`, shared-seed Excel mirror. |
| **04** | [`04_policy_document_analyzer.md`](./skills/04_policy_document_analyzer.md) | `policy_document_analyzer` | Slip & Tower Tables | Schedule, Peril×Region Deductibles, Continuity Check, Implied `ROL`, Coinsurance & Pro-Rata Reinstatement math. |
| **05** | [`05_loss_run_extractor.md`](./skills/05_loss_run_extractor.md) | `loss_run_extractor` | Tie-Out + `SUMIFS` Tabs | Standardized English claims, carrier tie-out (`PASS/FAIL`), Ex-CWOP non-zero severity, CWOP ratio & Excess Share. |
| **06** | [`06_excel_rater_dependency_graph.md`](./skills/06_excel_rater_dependency_graph.md) | `excel_rater_dependency_graph` | Rater Lineage Audit | Factor inventory, rating chain, magic-constant flags, arc elasticity $`\varepsilon_i`$, capping leakage & collar breach rate. |
| **07** | [`07_actuarial_domain_qa.md`](./skills/07_actuarial_domain_qa.md) | `actuarial_domain_qa` | Direct P&C Q&A | Concise (`350–550w`) front-loaded BF/CL, Bühlmann-Straub ($`\hat{v},\hat{a},k,Z`$), and excess/reinst formulas + check. |
| **08** | [`08_loss_reserving_triangle_ibnr.md`](./skills/08_loss_reserving_triangle_ibnr.md) | `loss_reserving_triangle_ibnr` | Reserving `.xlsx` | Paid/Incurred triangles, Volume-Weighted/Medial LDFs, Tail, `CL`, `BF` & `Cape Cod` IBNR, `AvE` emergence check. |
| **09** | [`09_rate_indication_onlevel_trending.md`](./skills/09_rate_indication_onlevel_trending.md) | `rate_indication_onlevel_trending` | Rate Filing `.xlsx` | Parallelogram/Extension `CRLF`, trend alignment, Cat/LAE, $`Z=\min(1,\sqrt{n/1082})`$, `PLR` & indicated rate change. |
| **10** | [`10_reinsurance_treaty_xol_pricing.md`](./skills/10_reinsurance_treaty_xol_pricing.md) | `reinsurance_treaty_xol_pricing` | Treaty XoL `.xlsx` | Leveraged ground-up burn, ALAE treatment, ILF/Riebesell exposure rating, paid reinstatement `ROL` & sliding scale. |
| **11** | [`11_glm_relativity_and_retention_opt.md`](./skills/11_glm_relativity_and_retention_opt.md) | `glm_relativity_and_retention_opt` | GLM & Retention `.xlsx` | Log-link $`\exp(\hat{\beta})`$, 95% Wald CI, 10-decile Double-Lift, exact Off-Balance Factor & logistic retention margin. |
| **12** | [`12_portfolio_monitoring_ave_pack.md`](./skills/12_portfolio_monitoring_ave_pack.md) | `portfolio_monitoring_ave_pack` | Portfolio KPI `.xlsx` | Lloyd's `RARC` / `RPI` bridge, centered 2-way mix-shift vs. pure LR attribution, cohort `AvE` early-warning alerts. |
| **13** | [`13_catastrophe_pml_accumulation.md`](./skills/13_catastrophe_pml_accumulation.md) | `catastrophe_pml_accumulation` | Nat Cat PML `.xlsx` | `YLT`/`ELT` `OEP` vs `AEP`, `1-in-100/250` `PML` (`VaR`) & `TVaR`, `AAL`, peril diversification & Net Cat tower check. |
| **14** | [`14_ifrs17_paa_gmm_valuation.md`](./skills/14_ifrs17_paa_gmm_valuation.md) | `ifrs17_paa_gmm_valuation` | IFRS 17 Valuation `.xlsx` | `PAA` `LRC`, Onerous `LC`, discounted `LIC` (`BEL` & `IFIE`), Quantile vs. `CoC` Risk Adjustment (`RA`) & roll-forward. |
| **15** | [`15_actuarial_data_reconciliation_qa.md`](./skills/15_actuarial_data_reconciliation_qa.md) | `actuarial_data_reconciliation_qa` | ASOP 23 Audit `.xlsx` | Policy-to-Claims relational join, pro-rata day-count earned exposure, orphan claims, window & `GL` tie-outs. |
| **16** | [`16_non_technical_stakeholder_communication.md`](./skills/16_non_technical_stakeholder_communication.md) | `non_technical_stakeholder_communication` | Briefing Note / Talking Points | Plain-English board & executive messaging: headline-first, `<= 3` key messages, jargon translation, range/booking trade-off & after-tax impact, bad-news protocol (CAS *Communication Skills for Actuaries*, 2023). |

---

## 4. Verification & Live 15-Query Benchmark Commands

```bash
# 1. Verify all 16 v2.3 schemas, hygiene, budgets, 77 disambiguation queries, 25 router gates, 5 Hybrid RRF unit tests & 19 worked-example math checks ($0 API cost)
python3 01-actuarial-skill-rag-assistant/pre-work/scripts/verify_skills_and_tokens.py

# 2. Rebuild v2.2 index payload (14,075 tok full catalog) and zero-backend standalone_studio.html
python3 01-actuarial-skill-rag-assistant/pre-work/app/build_standalone.py

# 3. Execute all 15 Analyst / Mid-Level / Senior queries live on any provider + retrieval mode
GEMINI_API_KEY="your_key_here" python3 01-actuarial-skill-rag-assistant/pre-work/scripts/run_benchmark.py --provider gemini --retrieval-mode hybrid_rrf
```

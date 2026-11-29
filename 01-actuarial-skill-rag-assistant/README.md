# Project 01 — Actuarial Skill-Augmented RAG Assistant

> **Hackathon Track:** 4–5 Hour Rapid Proof of Concept  
> **Reference Deck:** [Actuarial-Skill-Augmented-RAG-Assistant-Deck.pdf](./docs/Actuarial-Skill-Augmented-RAG-Assistant-Deck.pdf)

---

## Executive Summary

General Insurance (P&C) actuarial teams often hesitate to adopt generative AI because generic prompts produce inconsistent spreadsheets with hardcoded numbers, missing formula lineage, and no corporate audit controls—while expecting busy actuaries to write lengthy, defensive prompts creates a major adoption barrier.

The **Actuarial Skill-Augmented RAG Assistant** decouples P&C domain governance from prompt writing:
- Senior actuaries maintain a lightweight folder of standardized Markdown **"Actuarial Skills"** (`skills/*.md`) encoding loss-triangle development rules, trending and retention checks, formula traceability standards, and rater dependency-graph templates.
- When an actuary enters a short, plain-language request (e.g., *"Build an incurred claims triangle and project ultimate losses"*), the backend embeds the query, retrieves the top-matching skill blueprint from a local **ChromaDB** vector store, logs the match (`logs/queries.jsonl`), injects the domain guardrails into the LLM system prompt, and outputs governed, audit-ready files.
- A **Split-Screen Streamlit UI** lets hackathon judges toggle **Raw LLM vs. Skill-Augmented Output** side by side to see the difference immediately.

---

## 1. Visual RAG Architecture

```mermaid
flowchart LR
    subgraph Offline["Phase A: One-Time Skill Indexing (30 mins)"]
        S1["Skill Library (skills/*.md)\nGI Pricing, Loss Triangles, Rater Graph"] --> S2["Embedding Model\n(text-embedding-3-small / MiniLM)"]
        S2 --> S3["Local Vector Store (./chroma_db/)\nSkill Vectors + Full Markdown Rules"]
    end

    subgraph Runtime["Phase B: Live Runtime Execution"]
        R1["Step 1: Actuary Web UI\nPlain-English GI Request"] --> R2["Step 2: Embed & Cosine Search\nTop-1 Skill Match + Confidence Badge"]
        R2 --> R3["Step 3: Prompt Augmentation\nSystem Rules + User Query + Dummy CSV"]
        R3 --> R4["Step 4: Governed Output & Split-Screen\nDynamic .xlsx / .html + Raw vs. RAG Toggle"]
    end

    S3 -. "Top-1 Retrieval" .-> R2
    R1 -. "Audit Log" .-> LOG["logs/queries.jsonl\n(Timestamp, Query, Matched Skill)"]
```

---

## 2. Initial General Insurance Skill Library (`skills/*.md`)

| Skill Blueprint | Actuarial Domain | Sample Trigger Query | Encoded Guardrails & Output Structure |
| :--- | :--- | :--- | :--- |
| `gi_pricing_retention.md` | **Policy Pricing & Retention** | *"Price a motor/property renewal book with retention elasticity"* | Enforces separate `Inputs`, `Calculation`, and `Audit Reconciliation` tabs; dynamic Excel formulas (zero hardcoded totals); loss-ratio and retention-curve sensitivity checks. |
| `loss_triangulation.md` | **Trending & Reserving Development** | *"Build an incurred claims triangle and project ultimate losses"* | Generates `Accident-Year × Development-Month` triangle, volume-weighted Link Ratios (LDFs), tail factor assumptions, on-level premium trending, and IBNR summary table. |
| `rater_dependency_graph.md` | **Rater Logic Visualization** | *"Map dependencies across our rating factors and base tables"* | Parses rating rules into a clean, self-contained `.html` dependency diagram highlighting upstream base rates, territory/class relativities, caps/collars, and final premium output. |

---

## 3. Timeboxed 4.5-Hour PoC Build Plan

| Workstream & Timebox | Scope | Key Deliverables |
| :--- | :--- | :--- |
| **1. GI Skill Store & Dummy Data** *(Hour 0.0 – 1.0)* | Author 3 GI Markdown skills plus 1 synthetic claims & exposure CSV so the pipeline runs end-to-end with zero external data dependencies. | `skills/*.md`, `data/dummy_gi_claims.csv`, and `ingest.py` persisting embeddings to `./chroma_db/`. |
| **2. Retrieval & Prompt Engine** *(Hour 1.0 – 2.5)* | Clean Top-1 cosine similarity lookup—no complex re-ranking, multi-agent routing, or fine-tuning needed for the PoC. | `run_skill_rag(query)` function that retrieves the matching skill, augments the system prompt, appends to `logs/queries.jsonl`, and invokes the LLM API. |
| **3. Web UI & Split-Screen Demo** *(Hour 2.5 – 4.5)* | Single-page Streamlit interface with preset trigger buttons, matched-skill confidence badge, *"Raw LLM vs. Skill-Augmented"* comparison toggle, and pre-cached fallback files. | `app.py` supporting live execution plus verified `.xlsx` and `.html` downloads. |

---

## 4. Hackathon Presentation & Demo Playbook (5 Slides)

1. **Slide 1 — The Hook (*Why Actuaries Hesitate on AI*):** Contrast messy hardcoded AI spreadsheets against governed actuarial workbooks; prompt engineering shouldn't be a prerequisite for actuaries.
2. **Slide 2 — The Solution (*Invisible Skill-RAG*):** Walk through the RAG pipeline showing how modular Markdown skills inject institutional audit standards automatically.
3. **Slide 3 — Live Split-Screen Demo (*Raw vs. Skill-Augmented*):** Showcase two contrasting outputs in 60 seconds—one quantitative `.xlsx` loss triangle workbook (highlighting live Excel formulas, LDF checks, and the reconciliation tab) and one visual `.html` rater dependency graph.
4. **Slide 4 — Self-Growing Governance Loop:** Show the lightweight 3-step lifecycle: *Actuary Authors `.md` Skill → Peer Review → Auto-Indexed into ChromaDB*.
5. **Slide 5 — Roadmap to Production:** `4-Hr PoC (3 GI Skills)` → `Department Rollout (20+ Skills)` → `Enterprise Rater & Reserving Integration`.

---

## Files & Folders in Project 01

- **[`pre-work/`](./pre-work/README.md)** — **7-Skill Actuarial RAG Library, Pipeline Architecture PDF & Live Zero-API View B Studio**:
  - **[Launch Live Actuarial Skill-RAG Studio Web App ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/app/standalone_studio.html)** — Live browser test bench (*Try It Yourself* custom query runner, two-method comparison & reactive `<svg>` pipeline)
  - [`docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf`](./pre-work/docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf) — 3-sheet visual pipeline, 7-skill disambiguation & token-economy deck
  - [`prompts/00_common_orchestrator.md`](./pre-work/prompts/00_common_orchestrator.md) & [`SKILL_SCHEMA_SPEC.md`](./pre-work/SKILL_SCHEMA_SPEC.md) — Shared 4-state orchestrator & 3-block RAG schema
  - [`skills/01_excel_governance_modeling.md`](./pre-work/skills/01_excel_governance_modeling.md) — Governance-Driven Excel Modeling
  - [`skills/02_consulting_ppt_builder.md`](./pre-work/skills/02_consulting_ppt_builder.md) — Consulting-Grade & Infographic PPT Builder
  - [`skills/03_governed_web_app_builder.md`](./pre-work/skills/03_governed_web_app_builder.md) — Governance-Led Interactive Actuarial Web App Builder
  - [`skills/04_policy_document_analyzer.md`](./pre-work/skills/04_policy_document_analyzer.md) — Actuarial Insurance Policy & Slip Document Analyzer
  - [`skills/05_loss_run_extractor.md`](./pre-work/skills/05_loss_run_extractor.md) — Loss Run Extractor & Formula-Driven Summary
  - [`skills/06_excel_rater_dependency_graph.md`](./pre-work/skills/06_excel_rater_dependency_graph.md) — Excel Rater Dependency Graph & *Ceteris Paribus* Sensitivity Mapper
  - [`skills/07_actuarial_domain_qa.md`](./pre-work/skills/07_actuarial_domain_qa.md) — Governed Actuarial Domain & Methodology Q&A Advisor (`τ = 0.32` gate)
  - [`scripts/verify_skills_and_tokens.py`](./pre-work/scripts/verify_skills_and_tokens.py) — Zero-cost 30-query Top-1 & Q&A threshold verifier
- [`docs/Actuarial-Skill-Augmented-RAG-Assistant-Deck.pdf`](./docs/Actuarial-Skill-Augmented-RAG-Assistant-Deck.pdf) — Original 3-sheet hackathon pitch brief and developer handoff spec.

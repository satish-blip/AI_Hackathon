# Office AI Hackathon — Governed AI for General Insurance Actuaries

Welcome to the central repository for two **Office AI Hackathon** project proposals focused on a shared mission: **enabling General Insurance (P&C) actuarial teams to adopt Generative AI rapidly without compromising formula transparency, statistical rigor, or corporate governance.**

---

## Why These Two Proposals?

Actuarial teams rarely reject AI out of skepticism toward technology—they hesitate because generic LLM interactions produce **unverified "black-box" outputs**, hardcoded spreadsheet cells, and silent statistical assumptions that fail peer review. Meanwhile, expecting every pricing or reserving actuary to master complex prompt engineering or full-stack software development creates a steep adoption barrier.

This repository presents **two complementary architectural patterns** that solve that challenge from both ends of the actuarial workflow:

1. **[01 — Actuarial Skill-Augmented RAG Assistant](./01-actuarial-skill-rag-assistant/)**: *Invisible Governance via Retrieval* — Turns institutional P&C best practices into modular Markdown "Actuarial Skills" indexed in a local vector store, automatically augmenting plain-English queries into formula-driven Excel workbooks and interactive HTML rater visualizations.
2. **[02 — Governance-Led Actuarial Pricing Tool](./02-governance-led-actuarial-pricing-tool/)**: *Human-in-the-Loop Stochastic Tooling* — Empowers actuaries as "Domain Architects" using a modular governance prompt blueprint (`[A]`–`[F]`) to build a 100,000-year spliced Poisson + Lognormal/Pareto stochastic pricing web app backed by mandatory human decision gates, dual-method parameter checks, and a seed-matched live-formula Excel mirror.

---

## Side-by-Side Comparison

| Dimension | [01 — Actuarial Skill-Augmented RAG Assistant](./01-actuarial-skill-rag-assistant/) | [02 — Governance-Led Actuarial Pricing Tool](./02-governance-led-actuarial-pricing-tool/) |
| :--- | :--- | :--- |
| **Primary Use Case** | Everyday P&C pricing, loss triangulation, and rater dependency visualization from plain-English requests | Interactive heavy-tailed stochastic pricing (100k-year Monte Carlo simulation) from uploaded yearly loss data |
| **Core AI Pattern** | **Skill-RAG Pipeline:** Local ChromaDB cosine retrieval of curated Markdown skill blueprints (`skills/*.md`) | **Structured Prompt Governance:** Modifiable `[A]`–`[F]` blueprint enforcing human sign-off before code generation |
| **Actuarial Domain Scope** | Policy renewal retention elasticity, Accident-Year × Dev-Month loss triangles (LDFs, trending, IBNR), and rater factor graphs | Spliced frequency-severity modeling: Poisson frequency (`λ`) + right-truncated Lognormal body (`X ≤ u`) + 1-param Pareto tail (`X > u`, `α`) |
| **Built-In Governance** | Dynamic Excel formulas (no hardcoded totals), Audit Reconciliation tab, matched-skill UI badge, and `queries.jsonl` audit log | (1) Human Decision Handover, (2) Formula & Worked-Example `AUDIT_TRAIL.md`, (3) MLE vs. Analytical/Hill checks + `ⓘ` chart guides, (4) Shared-seed Excel mirror |
| **Target Build Footprint** | 4–5 Hour Rapid PoC (Python, ChromaDB, OpenPyXL, Streamlit Split-Screen UI) | Single-page Web App + 100k-Year `.csv` + Cell-for-Cell Formula `.xlsx` Mirror |

---

## Repository Structure & Quick Links

```text
AI_Hackathon/
├── README.md                                                                 # Overview & comparison of both proposals
├── LICENSE                                                                   # MIT License
├── 01-actuarial-skill-rag-assistant/
│   ├── README.md                                                             # Project 1 architecture, GI skill specs & 4.5-hr build plan
│   ├── pre-work/                                                             # 16-skill RAG library, Pipeline PDF & Zero-API View B Studio
│   │   ├── README.md
│   │   ├── SKILL_SCHEMA_SPEC.md
│   │   ├── prompts/00_common_orchestrator.md
│   │   ├── skills/ (01..16_*.md)
│   │   ├── docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf
│   │   ├── app/ (server.py, rag_engine.py, ingest.py, static/)
│   │   └── scripts/verify_skills_and_tokens.py
│   └── docs/
│       └── Actuarial-Skill-Augmented-RAG-Assistant-Deck.pdf                  # 3-sheet visual architecture & pitch brief
└── 02-governance-led-actuarial-pricing-tool/
    ├── README.md                                                             # Project 2 governance pillars, spliced math & demo workflow
    ├── prompts/
    │   └── Modifiable-Prompt-Blueprint-Spliced-Pricing-Tool.md               # Copy-paste customizable [A]-[F] actuarial governance prompt
    └── docs/
        └── Governance-Led-Actuarial-Tool-Development-Case-Study.pdf          # 5-sheet case study, architecture & presentation playbook
```

### Explore Each Project

- **Project 1 — Actuarial Skill-Augmented RAG Assistant**
  - **[Launch Live Actuarial Skill-RAG Studio (Web App) ↗](https://satish-blip.github.io/AI_Hackathon/01-actuarial-skill-rag-assistant/pre-work/app/standalone_studio.html)**
  - [Project Overview & Build Specification (`README.md`)](./01-actuarial-skill-rag-assistant/README.md)
  - [Pre-Work: 16 Governed RAG Skills & Studio Docs (`pre-work/`)](./01-actuarial-skill-rag-assistant/pre-work/README.md)
  - [Pre-Work Pipeline Architecture & Cost Engineering Deck (PDF)](./01-actuarial-skill-rag-assistant/pre-work/docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf)
  - [Original Pitch Brief (PDF)](./01-actuarial-skill-rag-assistant/docs/Actuarial-Skill-Augmented-RAG-Assistant-Deck.pdf)
- **Project 2 — Governance-Led Actuarial Pricing Tool**
  - [Project Overview & Governance Architecture (`README.md`)](./02-governance-led-actuarial-pricing-tool/README.md)
  - [Modifiable Master Prompt Blueprint (`[A]`–`[F]` Markdown)](./02-governance-led-actuarial-pricing-tool/prompts/Modifiable-Prompt-Blueprint-Spliced-Pricing-Tool.md)
  - [Case Study & Pitch Playbook (PDF)](./02-governance-led-actuarial-pricing-tool/docs/Governance-Led-Actuarial-Tool-Development-Case-Study.pdf)

---

## How the Two Projects Fit Together

```mermaid
flowchart TD
    ACTUARY["P&C Actuary / Pricing Team"] --> CHOICE{"What type of actuarial task?"}
    CHOICE -- "Standardized recurring workflows\n(Triangles, Renewal Pricing, Rater Maps)" --> P1["Project 01: Skill-Augmented RAG Assistant"]
    CHOICE -- "Custom bespoke analytical tools\n(Spliced Heavy-Tail 100k Stochastic Sim)" --> P2["Project 02: Governance-Led Tool Development"]

    P1 --> OUT1["Auto-injected Markdown Skill Blueprints\n-> Formula-Driven .xlsx + HTML Rater Graph"]
    P2 --> OUT2["Human Decision Gate + Dual-Method Checks\n-> Interactive Web App + Shared-Seed .xlsx Mirror"]

    OUT1 --> AUDIT["100% Auditable, Peer-Review-Ready Outputs"]
    OUT2 --> AUDIT
```

---

## License

Released under the [MIT License](./LICENSE).

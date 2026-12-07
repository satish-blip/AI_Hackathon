# Actuarial Skill-RAG Studio (`v2.2`) — Technical Architecture & Retrieval Specification

> **Document Purpose:** Deep engineering and actuarial specification explaining the **Actuarial Skill-RAG Studio (`v2.2`)** runtime pipeline — explicitly distinguishing **what deterministic Python/JavaScript code computes**, **what each AI model computes**, **how Sparse Lexical search and Dense Semantic Embeddings work**, **how Reciprocal Rank Fusion (RRF) & Score Fusion merge rankings**, **how the Pre-Flight Skill-Need Router prevents skill hijacking across 15 actuarial skills**, and **how every headline KPI, retrieval score, and blind-benchmark figure is calculated mathematically**.

---

## 1. Executive Architecture & Design Philosophy

Traditional "prompt library" or "all-skills-in-system-prompt" assistants suffer from two production failure modes in P&C actuarial workflows:

1. **Context Stuffing Bloat:** Injecting all **15** actuarial skill playbooks simultaneously burns **14,075 input tokens** per call (`496` Common Orchestrator + `13,579` across 15 skills; even the earlier 7-skill catalog consumed `6,331` tokens), diluting attention across unrelated domain rules.
2. **Deliverable Hijacking ("When Skills Harm"):** Passing an operational template skill to an exploratory or conceptual question (*"How can I go about understanding the new rater model?"* or *"When should I use Bornhuetter-Ferguson vs. Chain-Ladder?"*) causes the model to dump unrequested HTML apps, PowerPoint scripts, or rigid workbook outlines instead of giving concise actuarial guidance.

**Actuarial Skill-RAG (`v2.2`)** resolves both failures via a **Four-Stage Hybrid Pipeline** implemented identically in Python ([`app/rag_engine.py`](../app/rag_engine.py)) and in the zero-backend browser bundle ([`app/build_standalone.py`](../app/build_standalone.py) -> `app/standalone_studio.html`):

```
[Actuary Query]
      │
      ├──► Stage 1: Selectable Retriever (`hybrid_rrf` | `lexical_only` | `semantic_only` | `llm_full_catalog`)
      │       ├─ Stage 1A: $0 Sparse Lexical Engine (TF-IDF + Bi-grams + Contrastive Block-0 + Anchor Boosts)
      │       ├─ Stage 1B: Optional Dense Semantic Embeddings (Cosine Similarity + Calibration)
      │       └─ Stage 1C: Hybrid Rank & Score Fusion (Weighted RRF k=60 + 0.40/0.40/0.20 Linear Fusion)
      │
      ├──► Stage 2: Anti-Hijacking Pre-Flight Skill-Need Router (LLM Gate + Dual Regex Safety Guards)
      │       ├─ Evaluates Top-3 Candidates (Vector/Hybrid) OR All 15 Skills (`llm_full_catalog` / fallback)
      │       └─ Routes into 3 Lanes: ENFORCE_SKILL | REFERENCE_ONLY | NO_SKILL_NEEDED
      │
      └──► Stage 3: Dual-Lane Execution & Two-Stage Progressive Disclosure
              ├─ Left Lane  (Amber): Raw prompt -> exact same LLM (zero Skill-RAG)
              └─ Right Lane (Teal) : Common Orchestrator (`496 tok`) + Routed Skill Stage 2 (`avg 701.5 tok`)
                                      (91.5% Stage-2 reduction vs. 14,075-token 15-skill stuffing; 90.0% 1-Click)
```

---

## 2. Responsibility Split: Deterministic Code vs. AI Models

| Pipeline Component | Executor | Input / Output | Latency & Cost | What It Guarantees |
| :--- | :--- | :--- | :--- | :--- |
| **Stage 0: Index Builder** (`ingest.py`) | **Deterministic Python** | `skills/01..15_*.md` $\to$ `skill_index.json` (`v2.2`) | Build time (`< 70 ms`, `$0`) | Parses YAML frontmatter, estimates BPE tokens, builds TF-IDF + Block-0 vectors, builds `embedding_text`. |
| **Stage 1A: Sparse Lexical Scorer** | **Deterministic Python/JS** | Query text + 15 skill records $\to$ `S_lex` $\in [0, 0.98]$ | `< 2 ms`, **`$0`** | Exact acronym/workflow matching (`IBNR`, `CRLF`, `XoL`, `GLM`, `RARC`, `OEP/AEP`, `IFRS 17`, `ASOP 23`) + negative penalties. |
| **Stage 1B: Dense Semantic Embedder** | **Embedding Model** *(optional)* | 15 `embedding_text` docs (cached) + 1 query $\to$ $\mathbb{R}^d$ vectors | `~150–400 ms` *(query only)* | Captures zero-lexical paraphrases & conceptual synonyms (*"underwriting contract clauses"* $\leftrightarrow$ `policy_document_analyzer`). |
| **Stage 1C: RRF & Score Fusion** | **Deterministic Math** | Ranked lists `S_lex`, `S_sem` $\to$ `S_hybrid` | `< 0.5 ms`, **`$0`** | Eliminates scale sensitivity via Reciprocal Rank Fusion (`k=60`) and prevents Top-2 misses via Top-3 / All-15 expansion. |
| **Stage 2: Pre-Flight Router** | **Router LLM + Regex Guards** | Query + Top-3 (or All-15) candidate summaries $\to$ `{decision, skill_id, reason}` | `~250–600 ms`, `~110 out tok` | Separates *deliverable build intent* (`ENFORCE_SKILL`) from *onboarding/sign-off* (`REFERENCE_ONLY`) and *pure theory Q&A* (`NO_SKILL_NEEDED`). |
| **Stage 3: Governed Response Generator** | **Selected Chat LLM** | System Orchestrator + Skill Stage 1/2 (or clean Q&A persona) $\to$ Output | Full generation (`<= 2,800 tok`) | Produces formula-verified workbooks, triangle projections, treaty burn sheets, GLM tables, and un-truncated derivations. |

---

## 3. Stage 0 — Zero-Cost Offline Ingestion & Measured 15-Skill Token Budgets (`ingest.py`)

In **`v2.2` (`schema_version: "2.2"`)**, `build_index()` in [`app/ingest.py`](../app/ingest.py) indexes all 15 actuary-first skills, capping every YAML index header at `<= 440` tokens, Stage 1 intake at `<= 320` tokens, and full Stage 1+2 runtime payload (`LLM_Tot`) at `<= 1,100` tokens. Each skill now includes a mandatory **`Required Actuarial & Statistical Calculation Formulas`** block so statistical definitions are never left implicit.

### Measured `v2.2` 15-Skill Library Token Footprint (`app/index/skill_index.json`)

- **Common Orchestrator (`prompts/00_common_orchestrator.md`):** **`496 tokens`**
- **Full 15-Skill Stuffing Baseline (`496 + Σ LLM_Tot`):** **`14,075 tokens`** *(Legacy `v2.1` 7-skill baseline was `6,331 tokens`)*
- **Average Routed Injection:** **`1,197.5 tokens`** Stage-2 only (`496 + 701.5`, **`91.5%` reduction**); **`1,401.3 tokens`** in 1-Click Stg1+Stg2 mode (`496 + 905.3`, **`90.0%` reduction**); **`~82.4%`** Stage-2 savings on the 7-skill cohort (`1,117` vs `6,331`).

| # | `skill_id` | Domain Coverage | `IdxHdr` | `Stg 1` | `Stg 2` | `LLM_Tot` | `Turn-1 Save` |
| :- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **01** | `excel_governance_modeling` | Account experience pricing, capping, `1-V-Q` gross-up | `430` | `221` | `653` | `874` | `74.7%` |
| **02** | `consulting_ppt_builder` | Executive Pyramid storyline & zero-plug waterfalls | `369` | `234` | `573` | `807` | `71.0%` |
| **03** | `governed_web_app_builder` | Interactive curve-fitting tool, MLE vs MoM, Hill `SE`, `VaR/TVaR` | `408` | `199` | `609` | `808` | `75.4%` |
| **04** | `policy_document_analyzer` | Slip extraction, tower continuity, ROL, coinsurance, reinstatements | `409` | `214` | `652` | `866` | `75.3%` |
| **05** | `loss_run_extractor` | Claim row tie-out, `CWOP` separation, Ex-CWOP severity, `SUMIFS` | `401` | `153` | `596` | `749` | `79.6%` |
| **06** | `excel_rater_dependency_graph` | Rating chain audit, arc elasticity, capping leakage & collar breach | `414` | `163` | `506` | `669` | `75.6%` |
| **07** | `actuarial_domain_qa` | Front-loaded BF/CL, Bühlmann-Straub $\hat{v},\hat{a}$, excess/reinst Q&A | `430` | `72` | `542` | `614` | `88.3%` |
| **08** | `loss_reserving_triangle_ibnr` | `AY × Dev` paid/inc triangles, VW/Medial LDFs, CL/BF/Cape Cod IBNR | `431` | `232` | `862` | `1094` | `78.8%` |
| **09** | `rate_indication_onlevel_trending` | Parallelogram `CRLF`, trend alignment, Cat/LAE, $Z=\sqrt{n/1082}$, PLR | `432` | `258` | `758` | `1016` | `74.6%` |
| **10** | `reinsurance_treaty_xol_pricing` | Ground-up leveraged burn, ALAE basis, ILF/Riebesell, paid reinst ROL | `422` | `214` | `860` | `1074` | `80.1%` |
| **11** | `glm_relativity_and_retention_opt` | Log-link GLM $\exp(\hat{\beta})$, 95% CI, Double-Lift, exact Off-Balance, logit retention | `423` | `220` | `830` | `1050` | `79.0%` |
| **12** | `portfolio_monitoring_ave_pack` | Matched-policy `RARC`/`RPI`, centered 2-way mix-shift attribution, `AvE` | `421` | `211` | `881` | `1092` | `80.7%` |
| **13** | `catastrophe_pml_accumulation` | `YLT`/`ELT` `OEP` vs `AEP`, 1-in-250 `PML` & `TVaR`, `AAL`, Gross-to-Net | `436` | `242` | `739` | `981` | `75.3%` |
| **14** | `ifrs17_paa_gmm_valuation` | `PAA` `LRC`, Onerous `LC`, discounted `LIC` (`BEL`), Quantile & `CoC` `RA` | `416` | `201` | `655` | `856` | `76.5%` |
| **15** | `actuarial_data_reconciliation_qa` | ASOP 23 GL tie-out, pro-rata day-count earned exposure, orphan/window checks | `431` | `223` | `806` | `1029` | `78.3%` |

---

## 4. Stage 1A — Sparse Lexical Search Engine (`$0` Tier)

Implemented identically in [`SkillRAGEngine.evaluate_query`](../app/rag_engine.py) and `routeQueryLocally()` ([`build_standalone.py`](../app/build_standalone.py)):

1. **Normalization, Bi-Grams & Smoothed IDF:** Query and skill texts are lowercased, lightly stemmed (`normalize_stem`), expanded into unigrams + adjacent bi-grams (`tokenize_features`), and weighted across $N=15$ skills via:
   $$\text{IDF}(t) = \ln\!\left(\frac{1 + N}{1 + \text{df}(t)}\right) + 1.0, \qquad w(t) = \big(1 + \ln(\text{tf}(t))\big) \cdot \text{IDF}(t)$$
2. **Asymmetric Containment Similarity (`asymmetric_sim`):** Normalizes predominantly by query-vector norm $\|q\|_2$ with damped document norm $\|d\|_2^{0.55}$ so concise 8–12 word queries do not lose magnitude against detailed skill headers:
   $$\text{asym}(\mathbf{q}, \mathbf{d}) = \frac{\mathbf{q} \cdot \mathbf{d}}{\|\mathbf{q}\|_2 \cdot \|\mathbf{d}\|_2^{0.55}}$$
3. **Contrastive Negative-Trigger Penalty (`neg_vec`) & Anchor Boosts (`SKILL_ANCHOR_PATTERNS`):**
   $$S_{\text{lex}}(q, d) = \text{clip}\!\Big(\big(\text{asym}(\mathbf{q}, \mathbf{d}_{\text{pos}}) - 0.30\,\text{asym}(\mathbf{q}, \mathbf{d}_{\text{neg}})\big) \cdot 0.72 + \text{AnchorBoost}(q, d),\;\; 0.0,\;\; 0.98\Big)$$
   where `AnchorBoost = 0.38 + 0.08 * min(2, hits - 1)` when specialized domain anchors match (and pure theory queries matching `PURE_THEORY_QA_REGEX` without deliverable intent boost `actuarial_domain_qa` by `+0.36` cleanly).

---

## 5. Stage 1B — Optional Dense Semantic Embeddings Tier

Dense embeddings run **only when selected** (`hybrid_rrf` or `semantic_only`) and **only on supported endpoints**:

| Provider | Embedding Protocol | Endpoint | Default Embedding Models |
| :--- | :--- | :--- | :--- |
| **Google Gemini** | Gemini REST (`batchEmbedContents`) | `.../v1beta/models/{model}:batchEmbedContents` | `gemini-embedding-001` $\to$ `text-embedding-004` |
| **OpenAI** | OpenAI `/embeddings` | `https://api.openai.com/v1/embeddings` | `text-embedding-3-small` $\to$ `text-embedding-3-large` |
| **OpenRouter** | OpenAI `/embeddings` | `https://openrouter.ai/api/v1/embeddings` | `openai/text-embedding-3-small` |
| **Mistral AI** | OpenAI `/embeddings` | `https://api.mistral.ai/v1/embeddings` | `mistral-embed` |
| **Custom / Azure** | OpenAI / Azure (`api-key` header) | User `#custom-embed-endpoint-input` (`--embed-endpoint`) | User `#custom-embed-model-input` (`--embed-model`) |
| **Anthropic / Groq / DeepSeek** | *None publicly hosted* | Automatic Graceful Fallback | Falls back to Lexical + Full-Catalog (All-15) Router |

- **Lazy In-Session Caching (`skillEmbeddingCache` / `_SKILL_EMBED_CACHE`):** Batches all 15 `embedding_text` strings once (`RETRIEVAL_DOCUMENT`); every live query sends **1 query vector request** (`RETRIEVAL_QUERY`) under an `8,000 ms` `AbortController` timeout.
- **Cosine Similarity & Linear Calibration (`calibrate_semantic_cosine`):**
  $$\cos(\mathbf{q}, \mathbf{d}) = \frac{\sum_i q_i d_i}{\|\mathbf{q}\|_2 \|\mathbf{d}\|_2}, \qquad S_{\text{sem}}(q, d) = \text{clip}\!\left(\frac{\cos(\mathbf{q}, \mathbf{d}) - 0.35}{0.55},\; 0.0,\; 0.98\right)$$

---

## 6. Stage 1C — Reciprocal Rank Fusion (RRF) & Triple Score Fusion

Given skill rankings $r_{\text{lex}}(d), r_{\text{sem}}(d) \in \{1..15\}$:

1. **Weighted RRF Rank Consensus (`rrf_k = 60`, `w_lex = 0.45`, `w_sem = 0.55`):**
   $$\text{RRF}_{\text{raw}}(d) = \frac{0.45}{60 + r_{\text{lex}}(d)} + \frac{0.55}{60 + r_{\text{sem}}(d)}, \qquad \text{RRF}_{\text{norm}}(d) = \min\!\left(1.0,\; \text{RRF}_{\text{raw}}(d) \cdot (60 + 1)\right)$$
2. **Hybrid Linear Score Fusion (`applyHybridFusion` / `compute_hybrid_fusion`):**
   $$S_{\text{hybrid}}(d) = \min\!\left(0.98,\; 0.40 \cdot S_{\text{lex}}(d) + 0.40 \cdot S_{\text{sem}}(d) + 0.20 \cdot \text{RRF}_{\text{norm}}(d)\right)$$

| Mode ID | Retrieval & Scoring Mechanism | Router Input | Operational Profile |
| :--- | :--- | :--- | :--- |
| **`hybrid_rrf`** *(Default)* | Lexical TF-IDF/Anchors + Calibrated Dense Cosine + RRF (`k=60`) | **Top-3** *(All-15 fallback)* | Best synthesis of exact P&C acronyms & zero-overlap synonyms. |
| **`lexical_only`** | Strict `$0` deterministic TF-IDF + Negative Triggers + Anchors | **Top-3** | Zero API cost, `< 2 ms`, offline / air-gap safe. |
| **`semantic_only`** | Calibrated Dense Cosine similarity only (`S_sem`) | **Top-3** | Evaluates pure semantic paraphrase matching. |
| **`llm_full_catalog`** | Lexical telemetry bars + full **15-skill** catalog sent to Router | **All 15** skills | Maximum reasoning recall across full library. |

---

## 7. Stage 2 & 3 — Anti-Hijacking Pre-Flight Router & Progressive Disclosure

- **Dual Safety Regex Architecture:** `rag_engine.py` and `build_standalone.py` split advisory handling into **`ONBOARD_OR_GOVERNANCE_REGEX`** (onboarding / understanding / sign-off queries touching a workflow $\to$ **`REFERENCE_ONLY`**) and **`PURE_THEORY_QA_REGEX`** (conceptual / formula / comparison queries $\to$ **`NO_SKILL_NEEDED`**), alongside **`EXPLICIT_DELIVERABLE_REGEX`** (**`ENFORCE_SKILL`**). Any mistaken LLM `ENFORCE_SKILL` proposal on an exploratory/theory prompt is deterministically overridden.
- **Anti-Truncation Generation Budget:** Default output budget raised from `2,100` to **`2,800` tokens** across both Raw and Skill-RAG lanes (and `260` tokens for Judge JSON) so multi-step derivations (e.g., Bühlmann-Straub estimators, LDF matrices) complete without cutting off.

---

## 8. Multi-Provider Unified Gateway & Browser Safety

All **8 providers** (`Google Gemini`, `OpenAI`, `Anthropic Claude`, `OpenRouter`, `Groq`, `Mistral AI`, `DeepSeek`, `Custom / Azure OpenAI`) run directly in the browser (`sessionStorage` key isolation, shared `AbortController` stop button, `max_completion_tokens` normalization for `o1/o3/o4/gpt-5`) with zero middleware or server key exposure.

---

## 9. Empirical Benchmark Results (`RAG_vs_Raw_Benchmark (1).xlsx`) & `v2.2` Verification

- **Live 15-Query Pricing Actuary Blind Benchmark:** **With Skill-RAG wins `12 / 15` (`80.0%`)**, Without RAG `2 / 15` (Q5 LDF triangle & Q12 Bühlmann-Straub estimators — both directly addressed in `v2.2` via new Skill `08` + Skill `07` front-loaded formulas + `2,800`-token ceiling), Tie `1 / 15`. Mean blind-judge score improves from **`3.99` $\to$ `4.56 / 5.0` (`+0.57` lift)**:
  - Analyst `4-1-0` (`3.90 -> 4.44`, `+0.54`) | Mid-Level `4-0-1` (`3.90 -> 4.68`, `+0.78`) | Senior `4-1-0` (`4.16 -> 4.56`, `+0.40`).
  - `ENFORCE_SKILL`: `6-1-0` (`3.67 -> 4.44`, **`+0.77`**) | `REFERENCE_ONLY`: `2-0-0` (`4.25 -> 4.85`, `+0.60`) | `NO_SKILL_NEEDED`: `4-1-1` (`4.27 -> 4.60`, `+0.33`).
- **`v2.2` Automated CI Suite (`scripts/verify_skills_and_tokens.py`):** Verifies all 15 YAML schemas/budgets, **73/73 (`100.0%`)** Top-1 disambiguation queries, **24/24 (`100.0%`)** Pre-Flight Router gates, and **5/5** Hybrid RRF fusion unit tests at `$0` API cost. UI grid locks `.score-list` (`max-height: 332px` scrollable) and `.method-card` (`507x620 px`).

---

## 10. Complete Audit of How Headline KPIs & Benchmark Stats Are Calculated

| Headline KPI / Metric | Exact Derivation & Mathematical Formula | Source & Code Pointer |
| :--- | :--- | :--- |
| **Token Count & `% Reduction`** (`91.5%` / `82.4%`) | Offline BPE estimator: $\text{tok}(s)=\max\!\big(\text{round}(1.33\cdot\text{Words}),\,\text{round}(\text{Chars}/4.2)\big)$. Live runs read API `promptTokenCount`/`prompt_tokens`. Common Orchestrator = `496`. **15-Skill Full Stuffing** = `496 + 13,579 = 14,075`. Avg Stage-2 = `496 + 701.5 = 1,197.5` $\implies 1 - 1,197.5/14,075 = \mathbf{91.49\%}$ (**`90.04%`** for 1-Click Stg1+Stg2 `1,401.3`; **`82.35%`** vs. `v2.1` 7-skill `6,331`). Pre-Flight Router adds `~110–250` tokens when enabled. | [`ingest.py#L102-L105`](../app/ingest.py#L102-L105), [`build_standalone.py#L2490-L2492`](../app/build_standalone.py#L2490-L2492) |
| **`12 / 15` Blind Wins (`80.0%`)** | Deterministic A/B coin-flip `Random(100 + qid)` assigns Raw vs. RAG anonymously to Response A/B (preventing position bias). Chief Actuary judge scores `1.0–5.0` across 4 criteria (`Accuracy`, `Relevance/No-Code`, `Governance Checks`, `Clarity`). Winner uses `better` flag or `±0.15` tie band (`\|RAG - Raw\| <= 0.15` = `Tie`). Ex-2 JSON-fallback rows: `10/13` Skill-RAG wins (`76.9%`). | [`blind_judge_pair`](../scripts/run_benchmark.py#L539-L590), Sheet `02_Executive_Scorecard` (`COUNTIF`/`COUNTIFS`) in [`build_benchmark_xlsx.py`](../scripts/build_benchmark_xlsx.py#L207-L290) |
| **`+0.57` Mean Quality Lift** (`3.99 -> 4.56 / 5.0`) | Arithmetic mean across all 15 queries: $\overline{\text{Raw}} = \frac{59.8}{15} = 3.9867 \to \mathbf{3.99}$; $\overline{\text{RAG}} = \frac{68.4}{15} = \mathbf{4.5600}$; Net Lift $= 4.5600 - 3.9867 = \mathbf{+0.5733 \approx +0.57}$ (`+14.4%` relative gain). Ex-2 fallback rows: `4.0615 -> 4.6462` (`+0.5846` lift). | `AVERAGE` / `AVERAGEIF` formulas (`G5 - F5`) in `02_Executive_Scorecard` |
| **`4 Modes`** | Exact count of selectable retrieval tiers: `hybrid_rrf` (Lex+Sem+RRF `k=60`), `lexical_only` (`$0` TF-IDF+Anchors), `semantic_only` (Calibrated Cosine), and `llm_full_catalog` (All 15 skills). | [`rag_engine.py#L150-L209`](../app/rag_engine.py#L150-L209), `#retrieval-mode-select` |
| **`8 APIs` / `15 Skills`** | **5** Native Embedding + Chat providers (`Gemini`, `OpenAI`, `OpenRouter`, `Mistral`, `Custom/Azure`) + **3** Auto-Fallback Chat providers (`Anthropic`, `Groq`, `DeepSeek`) = **8 Unified Backends** gating **15 `v2.2` Actuarial Skills** (`01`–`15`). | `PROVIDER_CATALOG`, `skills/01..15_*.md` |

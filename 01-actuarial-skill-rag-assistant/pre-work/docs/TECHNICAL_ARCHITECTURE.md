# Actuarial Skill-RAG Studio (`v2.1`) — Technical Architecture & Retrieval Specification

> **Document Purpose:** Deep engineering and actuarial specification explaining the **Actuarial Skill-RAG Studio (`v2.1`)** runtime pipeline — explicitly distinguishing **what deterministic Python/JavaScript code computes**, **what each AI model computes**, **how Sparse Lexical search and Dense Semantic Embeddings work**, **how Reciprocal Rank Fusion (RRF) & Score Fusion merge rankings**, **how the Pre-Flight Skill-Need Router prevents skill hijacking**, and **how 8 multi-provider LLM APIs remain browser-safe and fault-tolerant**.

---

## 1. Executive Architecture & Design Philosophy

Traditional "prompt library" or "all-skills-in-system-prompt" assistants suffer from two production failure modes in P&C actuarial workflows:

1. **Context Stuffing Bloat:** Injecting all 7 actuarial skill playbooks simultaneously burns **6,331 input tokens** per call (`496` orchestrator + `5,835` across 7 skills), diluting attention across irrelevant instructions (for example, policy tower rules distracting an Excel loss-trending task).
2. **Deliverable Hijacking ("When Skills Harm"):** Passing an operational template skill to an exploratory or conceptual question (*"How can I go about understanding the new rater model?"* or *"When should I use Bornhuetter-Ferguson vs. Chain-Ladder?"*) causes the model to dump unrequested HTML apps, PowerPoint scripts, or rigid workbook outlines instead of giving concise actuarial guidance.

**Actuarial Skill-RAG (`v2.1`)** resolves both failures via a **Four-Stage Hybrid Pipeline** implemented identically in Python ([`app/rag_engine.py`](../app/rag_engine.py)) and in the zero-backend browser bundle ([`app/build_standalone.py`](../app/build_standalone.py) -> `app/standalone_studio.html`):

```
[Actuary Query]
      │
      ├──► Stage 1: Selectable Retriever (`hybrid_rrf` | `lexical_only` | `semantic_only` | `llm_full_catalog`)
      │       ├─ Stage 1A: $0 Sparse Lexical Engine (TF-IDF + Bigrams + Contrastive Block-0 + Anchor Boosts)
      │       ├─ Stage 1B: Optional Dense Semantic Embeddings (Cosine Similarity + Calibration)
      │       └─ Stage 1C: Hybrid Rank & Score Fusion (Weighted RRF k=60 + 0.40/0.40/0.20 Linear Fusion)
      │
      ├──► Stage 2: Anti-Hijacking Pre-Flight Skill-Need Router (LLM Gate + Regex Safety Net)
      │       ├─ Evaluates Top-3 Candidates (Vector/Hybrid) OR All 7 Skills (`llm_full_catalog` / fallback)
      │       └─ Routes into 3 Lanes: ENFORCE_SKILL | REFERENCE_ONLY | NO_SKILL_NEEDED
      │
      └──► Stage 3: Dual-Lane Execution & Two-Stage Progressive Disclosure
              ├─ Left Lane  (Amber): Raw prompt -> exact same LLM (zero Skill-RAG)
              └─ Right Lane (Teal) : Common Orchestrator (`496 tok`) + Routed Skill Stage 1/2 (`474–955 tok`)
                                      (~82.4% average token reduction vs. 6,331-token full-library stuffing)
```

---

## 2. Responsibility Split: Deterministic Code vs. AI Models

A frequent architectural question is: *"Why use sparse lexical search and dense embeddings if an LLM router sits immediately downstream?"*

Each component serves a strictly bounded computational role:

| Pipeline Component | Executor | Input / Output | Latency & Cost | What It Guarantees |
| :--- | :--- | :--- | :--- | :--- |
| **Stage 0: Index Builder** (`ingest.py`) | **Deterministic Python** | `skills/*.md` $\to$ `index_payload.json` (`v2.1`) | Build time (`< 50 ms`, `$0`) | Parses YAML frontmatter, estimates BPE tokens, builds TF-IDF + Block-0 vectors, builds `embedding_text`. |
| **Stage 1A: Sparse Lexical Scorer** | **Deterministic Python/JS** | Query text + 7 skill records $\to$ `S_lex` $\in [0, 0.98]$ | `< 2 ms`, **`$0`** | Exact acronym/filetype matching (`IBNR`, `IFRS 17`, `SUMIFS`, `.xlsx`, `.pptx`, `Bühlmann-Straub`) + negative-trigger penalties. |
| **Stage 1B: Dense Semantic Embedder** | **Embedding Model** *(optional)* | 7 `embedding_text` docs (cached) + 1 query $\to$ $\mathbb{R}^d$ vectors | `~150–400 ms` *(query only)* | Captures zero-lexical paraphrases & conceptual synonyms (*"underwriting contract clauses"* $\leftrightarrow$ `policy_document_analyzer`). |
| **Stage 1C: RRF & Score Fusion** | **Deterministic Math** | Ranked lists `S_lex`, `S_sem` $\to$ `S_hybrid` | `< 0.5 ms`, **`$0`** | Eliminates scale sensitivity via Reciprocal Rank Fusion (`k=60`) and fixes the Top-2 shortlist blind spot via Top-3 / All-7 expansion. |
| **Stage 2: Pre-Flight Router** | **Router LLM + Regex Guard** | Query + Top-3 (or All-7) candidate summaries $\to$ `{decision, skill_id, reason}` | `~250–600 ms`, `~110 out tok` | Separates *intent to build a deliverable* (`ENFORCE_SKILL`) from *exploratory learning* (`REFERENCE_ONLY`) and *direct Q&A* (`NO_SKILL_NEEDED`). |
| **Stage 3: Governed Response Generator** | **Selected Chat LLM** | System Orchestrator + Skill Stage 1/2 (or clean persona) $\to$ Final output | Full generation (`<= 2,100 tok`) | Produces audit-checked actuarial workbooks specs, slide storyboards, slips, loss-run tie-outs, or conceptual answers. |

**Why Embeddings Complement the Pre-Flight LLM Router:**
1. At larger skill counts ($N \ge 20\text{–}100+$), passing every full skill definition into the Pre-Flight Router exceeds latency and context budgets; fast pre-retrieval (`Lexical + Dense RRF`) ensures the true target enters the Top-3 candidate window.
2. Even at $N = 7$ skills, **synonym-heavy queries** (*"review commercial contract retentions"*) can score near zero on bag-of-words lexical search (`policy_document_analyzer` relies on *"slip"*, *"tower"*, *"wording"*). Hybrid RRF lifts that skill cleanly into rank #1 before the Router decides deliverables vs. advice.
3. Crucially, the Retrieval Selector still lets an operator switch to **`llm_full_catalog`** to bypass heuristic pre-filtering and let the Pre-Flight LLM evaluate **all 7 skills directly**, or drop to **`lexical_only`** for strict `$0`/air-gapped environments.

---

## 3. Stage 0 — Zero-Cost Offline Ingestion & Skill Budgets (`ingest.py`)

Each skill under `skills/*.md` uses YAML frontmatter separated from progressive instructions (`Stage 1` clarify/outline vs. `Stage 2` full execution specification via `<!-- STAGE_2_DELIMITER -->`).

In **`v2.1` (`schema_version: "2.1"`)**, `build_index()` in [`app/ingest.py`](../app/ingest.py) constructs both:
- **Sparse Contrastive Block-0 Representation:** Weighted unigrams + bigrams (`title`, `domain`, `intent_summary`, `output_artifacts`, `trigger_queries`) minus penalized `negative_triggers`.
- **Dense Semantic Document String (`embedding_text`):** A compact, natural-language synthesis designed specifically for dense embedding encoders without noisy punctuation or code tokens:
  $$\text{embedding\_text}(d) = \text{title} \mathbin{.} \text{domain} \mathbin{.} \text{intent\_summary} \mathbin{\vert} \text{Deliverables: } \text{output\_artifacts} \mathbin{\vert} \text{Example queries: } \text{trigger\_queries}$$

### Measured `v2.1` Skill Library Token Footprint

- **Common Orchestrator (`prompts/00_common_orchestrator.md`):** **`496 tokens`**
- **Full-Library Stuffing Baseline (Orchestrator + all 7 `LLM_Tot` payloads):** **`6,331 tokens`**

| # | `skill_id` | Local Index YAML (`IdxHdr`) | Stage 1 (`<= 320`) | Stage 2 | `LLM_Tot` (`Stg1+Stg2 <= 1,100`) | Turn-1 Savings vs. Full Skill |
| :- | :--- | :---: | :---: | :---: | :---: | :---: |
| **01** | `excel_governance_modeling` | `395` | `229` | `719` | `948` | `75.8%` |
| **02** | `consulting_ppt_builder` | `360` | `260` | `695` | `955` | `72.8%` |
| **03** | `governed_web_app_builder` | `411` | `230` | `640` | `870` | `73.6%` |
| **04** | `policy_document_analyzer` | `398` | `242` | `618` | `860` | `71.9%` |
| **05** | `loss_run_extractor` | `402` | `169` | `651` | `820` | `79.4%` |
| **06** | `excel_rater_dependency_graph` | `417` | `293` | `615` | `908` | `67.7%` |
| **07** | `actuarial_domain_qa` | `409` | `64` | `410` | `474` | `86.5%` |

Injecting the Common Orchestrator (`496 tok`) plus the average routed Stage 2 payload (`~621 tok`) totals **`~1,117 tokens` (~82.4% reduction** vs. stuffing all 7 skills at `6,331 tok`).

---

## 4. Stage 1A — Sparse Lexical Search Engine (`$0` Tier)

Implemented in [`SkillRAGEngine.evaluate_query`](../app/rag_engine.py) and `routeQueryLocally()` ([`build_standalone.py`](../app/build_standalone.py)):

1. **Normalization & Bi-Gram Expansion:** Query and skill texts are lowercased, lightly domain-stemmed (plural stripping + actuarial token normalization), and expanded into unigrams + adjacent bigrams (`loss run`, `hours clause`, `rating factor`, `iceberg` / `chain ladder`).
2. **Asymmetric Containment Similarity (`asymmetric_sim`):** Standard symmetric cosine penalizes rich skill descriptions when the user asks a short 8-word question. Asymmetric similarity normalizes predominantly by query-vector magnitude while retaining light document length regularization.
3. **Contrastive Negative-Trigger Penalty:** Matches between query tokens/bigrams and a skill's YAML `negative_triggers` apply a negative weight, separating adjacent deliverables (e.g., preventing *"waterfall chart in PowerPoint"* from misrouting to Excel, or *"Chain-Ladder vs. Bornhuetter-Ferguson"* from triggering a spreadsheet template).
4. **Domain Anchor Patterns (`SKILL_ANCHOR_PATTERNS`):** Curated deterministic boosts (+disambiguators) reward hard actuarial/deliverable anchors such as `SUMIFS`/`COUNTIFS` (`loss_run_extractor`), `.pptx`/`underwriter deck`/`waterfall slide` (`consulting_ppt_builder`), `insurance tower`/`attachment`/`sub-limit`/`wording` (`policy_document_analyzer`), and `ceteris paribus`/`magic number`/`rating factor` (`excel_rater_dependency_graph`).
5. **Output:** Produces normalized lexical confidence $S_{\text{lex}}(q, d) \in [0, 0.98]$.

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
| **Anthropic / Groq / DeepSeek** | *None publicly hosted* | Automatic Graceful Fallback | Falls back to Lexical + Full-Catalog (All-7) Router |

### Optimization & Calibration Mechanics
- **Lazy In-Session Caching (`skillEmbeddingCache` / `_SKILL_EMBED_CACHE`):** On the first semantic/hybrid query for a `(provider, embedModel)` pair, all 7 `embedding_text` strings are embedded in a **single batched request** (`taskType: RETRIEVAL_DOCUMENT` on Gemini) and cached in memory. Every subsequent query (including all 15 queries in the batch benchmark) sends **only 1 vector request** for the user query (`RETRIEVAL_QUERY`).
- **8-Second Guarded Timeout (`EMBED_TIMEOUT_MS = 8000`):** Bound cleanly to the user's `AbortController` (`Stop Generation`). Any CORS rejection, network error, or timeout triggers automatic fallback without failing the LLM run.
- **Cosine Similarity & Linear Calibration (`calibrate_semantic_cosine`):** Raw dense embedding cosines for English text rarely fall below `0.30` even for unrelated topics and saturate around `0.90`. To align dense scores onto `[0, 0.98]` while preventing out-of-distribution inflation before score fusion:
  $$\cos(\mathbf{q}, \mathbf{d}) = \frac{\sum_i q_i d_i}{\|\mathbf{q}\|_2 \|\mathbf{d}\|_2}$$
  $$S_{\text{sem}}(q, d) = \text{clip}\!\left(\frac{\cos(\mathbf{q}, \mathbf{d}) - 0.35}{0.55},\; 0,\; 0.98\right)$$
  Thus $\cos \le 0.35 \mapsto 0.00$, $\cos = 0.625 \mapsto 0.50$, and $\cos \ge 0.89 \mapsto 0.98$.

---

## 6. Stage 1C — Hybrid Retrieval & Reciprocal Rank Fusion (RRF) Mathematics

Raw lexical scores and dense semantic cosines follow mismatched probability distributions. **Reciprocal Rank Fusion (RRF)** converts both signals into rank-invariant consensus before blending calibrated continuous intensities.

Given the set of skills ordered descending by $S_{\text{lex}}$ (assigning integer rank $\text{rank}_{\text{lex}}(d) \in \{1..7\}$) and descending by calibrated $S_{\text{sem}}$ (assigning $\text{rank}_{\text{sem}}(d) \in \{1..7\}$):

1. **Weighted Reciprocal Rank Fusion (`rrf_k = 60`, `w_lex = 0.45`, `w_sem = 0.55`):**
   $$\text{RRF}_{\text{raw}}(d) = \frac{0.45}{60 + \text{rank}_{\text{lex}}(d)} + \frac{0.55}{60 + \text{rank}_{\text{sem}}(d)}$$
   Normalizing by the theoretical rank-1/rank-1 maximum $\frac{0.45 + 0.55}{60 + 1} = \frac{1}{61}$:
   $$\text{RRF}_{\text{norm}}(d) = \min\!\left(1.0,\; \text{RRF}_{\text{raw}}(d) \cdot (60 + 1)\right)$$

2. **Hybrid Confidence Fusion (`applyHybridFusion` / `compute_hybrid_fusion`):**
   $$S_{\text{hybrid}}(d) = \min\!\left(0.98,\; 0.40 \cdot S_{\text{lex}}(d) + 0.40 \cdot S_{\text{sem}}(d) + 0.20 \cdot \text{RRF}_{\text{norm}}(d)\right)$$

### Why This Triple Balance Works
- **40% Lexical (`0.40 * S_lex`):** Preserves sharp precision on exact P&C domain tokens (`SUMIFS`, `Chain-Ladder`, `IFRS 17`, `.xlsx`).
- **40% Calibrated Semantic (`0.40 * S_sem`):** Rescues valid queries worded with zero matching surface keywords (e.g., *"commercial insurance contract clauses and retentions"* $\to$ `policy_document_analyzer`).
- **20% RRF Rank Consensus (`0.20 * RRF_norm`):** Prevents single-channel outliers from dominating and awards consistent Top-1/Top-2 placement across both retrievers.

### Four Selectable Retrieval Modes

| Mode ID | Retrieval Mechanism | Router Candidate Set | When to Choose |
| :--- | :--- | :--- | :--- |
| **`hybrid_rrf`** *(Default)* | Lexical TF-IDF/Anchors + Calibrated Dense Cosine + RRF (`k=60`) | **Top-3** skills *(All-7 on auto-fallback)* | Best balance of exact actuarial acronym accuracy and paraphrase recall. |
| **`lexical_only`** | Pure `$0` TF-IDF + Contrastive Block-0 + Anchor Boosts | **Top-3** skills | Zero API cost, zero extra latency, offline/strict air-gapped reproducibility. |
| **`semantic_only`** | Dense Embedding Cosine `Calibrated((cos - 0.35) / 0.55)` | **Top-3** skills | Evaluating pure neural paraphrase matching vs. lexical cues. |
| **`llm_full_catalog`** | Bypasses heuristic narrowing for routing; keeps Lex scores for UI telemetry | **All 7** skills evaluated by Router LLM | Maximum reasoning coverage when small catalog fits cleanly inside `~220 tok`. |

---

## 7. Stage 2 & 3 — Anti-Hijacking Pre-Flight Router & Progressive Disclosure

### Candidate Expansion Fix (`Top-2` $\to$ `Top-3 / All-7`)
Previously, sending only Top-2 local candidates to the Router LLM created a hard blind spot if lexical heuristics ranked the right skill `#3`. In `v2.1`:
- **`hybrid_rrf`, `lexical_only`, `semantic_only`:** Send the **Top-3 candidates** along with each candidate's full score breakdown (`score`, `Lex`, `Sem`, `RRF`), deliverable artifacts, `intent_summary`, and `when_not_to_use` boundaries.
- **`llm_full_catalog` & automatic `semantic_fallback`:** Send **all 7 skills** directly to the Router LLM so zero recall is ever lost even when a provider has no browser embeddings API.

### Three-Lane Pre-Flight Decision + Deterministic Safety Override
Before generation begins, `runPreFlightRouterLLM` (Browser) / `run_preflight_router_llm` (CLI) classifies the query into one of three lanes:
1. **`ENFORCE_SKILL`:** User explicitly asks to plan, build, structure, or extract a concrete artifact (`EXPLICIT_DELIVERABLE_REGEX` matches `.xlsx`, `.pptx`, web app, slip tower, loss-run reconciliation, rater map).
2. **`REFERENCE_ONLY`:** Question touches a specialized workflow conceptually or asks *how to understand/audit/sign off* a tool (`ADVISORY_OR_UNDERSTAND_REGEX`, without explicit build request). Injects P&C domain concepts (`Domain Concepts Only`) while explicitly **forbidding** unrequested build templates/scripts.
3. **`NO_SKILL_NEEDED`:** Conceptual, mathematical, credibility, or reinsurance theory query (`actuarial_domain_qa`). Delivers crisp takeaway, formula, 3-line numerical check, and portfolio caveats.

**Hard Deterministic Guardrail:** Even if the Pre-Flight Router LLM erroneously proposes `ENFORCE_SKILL` on an exploratory prompt matching `ADVISORY_OR_UNDERSTAND_REGEX` without matching `EXPLICIT_DELIVERABLE_REGEX`, code deterministically downgrades the verdict back to the safe lane (`REFERENCE_ONLY` or `NO_SKILL_NEEDED`).

---

## 8. Multi-Provider Unified Gateway & Browser Safety

All 8 providers execute directly from the browser (`standalone_studio.html`) or CLI (`scripts/run_benchmark.py`) with zero proprietary middleware:

- **Providers:** Google Gemini, OpenAI (`GPT-4o` / `4.1` / `o1` / `o3` / `o4` / `gpt-5` parameter normalization), Anthropic Claude (`anthropic-dangerous-direct-browser-access: true`), OpenRouter (`HTTP-Referer` + `X-Title`), Groq, Mistral AI, DeepSeek, and Custom / Azure OpenAI (`api-key` auto-detection).
- **Security Guarantee:** API keys reside strictly in browser `sessionStorage` per-provider (`llm_api_key_<provider>`), never written to disk, logs, or repository commits.
- **Cross-Lane Fairness:** Raw baseline (Left/Amber) and Skill-RAG (Right/Teal) execute in parallel (`Promise.allSettled`) against the **exact same selected provider and resolved model** with shared `AbortController` cancellation (`⏹ Stop Generation`).

---

## 9. Empirical Benchmark Results & Automated Verification

### Live 15-Query Pricing Actuary Blind Benchmark (`RAG_vs_Raw_Benchmark (1).xlsx`)
Evaluated blind (randomized A/B order) across 5 Analyst, 5 Mid-Level, and 5 Senior P&C Pricing Actuary questions by Chief Pricing Actuary rubric (`1.0–5.0`):

- **Overall Scoreboard (`n = 15`):** **With Skill-RAG wins `12 / 15` (80.0%)**, Without RAG `2 / 15`, Tie `1 / 15`.
- **Mean Blind Judge Score:** Without RAG **`3.99 / 5.0`** $\to$ With Skill-RAG **`4.56 / 5.0`** (**`+0.57`** net quality lift).

| Breakdown Slice | Queries | With Skill-RAG Wins | Without RAG Wins | Ties | Raw Avg | Skill-RAG Avg | Lift |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Analyst** *(0–2 yrs)* | 5 | 4 | 1 | 0 | `3.90` | `4.44` | `+0.54` |
| **Mid-Level** *(3–6 yrs)* | 5 | 4 | 0 | 1 | `3.90` | `4.68` | `+0.78` |
| **Senior** *(7+ yrs / FCAS)* | 5 | 4 | 1 | 0 | `4.16` | `4.56` | `+0.40` |
| **Lane: `ENFORCE_SKILL`** | 7 | 6 | 1 | 0 | `3.67` | `4.44` | **`+0.77`** |
| **Lane: `REFERENCE_ONLY`** | 2 | 2 | 0 | 0 | `4.25` | `4.85` | `+0.60` |
| **Lane: `NO_SKILL_NEEDED`** | 6 | 4 | 1 | 1 | `4.27` | `4.60` | `+0.33` |

Notice especially **`REFERENCE_ONLY` (`+0.60`, `4.85` avg)** and **`NO_SKILL_NEEDED` (`4.60` avg)**: anti-hijacking prevents template pollution on rater-onboarding and theory questions while **`ENFORCE_SKILL` (`+0.77`)** drives structured actuarial rigor on real deliverables.

### Zero-API-Cost Verification & UI Invariant Checks
1. **Unit & Regression Suite (`scripts/verify_skills_and_tokens.py`):** Verifies YAML schema compliance, zero-code hygiene, per-skill token budgets, **41/41** Top-1 skill disambiguation accuracy, **16/16** Pre-Flight Router gate decisions, and **Hybrid RRF unit tests** (cosine calibration boundaries, Synonym Rescue, Acronym Precision preservation, and Out-of-Distribution rejection).
2. **UI Layout Invariant (`app/static/styles.css`):** Comparison grid locks `.methods-grid` (`minmax(0, 1fr) minmax(0, 1fr)`) and `.method-card` (`height: 620px; min-height: 620px; max-height: 620px`) with internal `.card-body` scrollbars so `Lex`/`Sem`/`RRF` tags and arbitrarily long model outputs never asymmetrically distort side-by-side layout.

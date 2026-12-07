# Actuarial Skill-RAG Studio (`v2.2`) — Technical Architecture & Retrieval Specification

> **Document Purpose:** Engineering and actuarial specification explaining the **Actuarial Skill-RAG Studio (`v2.2`)** runtime pipeline — explicitly distinguishing **what deterministic Python/JavaScript code computes**, **what each AI model computes**, **how Sparse Lexical search and Dense Semantic Embeddings work**, **how Reciprocal Rank Fusion (RRF) & Score Fusion merge rankings**, **how the Pre-Flight Skill-Need Router prevents skill hijacking across 15 actuarial skills**, and **how optional automated quality checks work vs. why we rely exclusively on practicing actuaries' human-defined evaluations rather than AI-assessed scores or token-reduction KPIs**.

---

## 1. Executive Architecture & Design Philosophy

Traditional "prompt library" or "all-skills-in-system-prompt" assistants suffer from two production failure modes in P&C actuarial workflows:

1. **Context Stuffing Dilution:** Injecting all **15** actuarial skill playbooks simultaneously inflates prompt size (`496` Common Orchestrator + `13,579` across 15 skills) and dilutes attention across unrelated reserving, pricing, reinsurance, and reporting rules.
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
              └─ Right Lane (Teal) : Common Orchestrator + Routed Skill (Stage 1 intake -> Stage 2 blueprint)
```

---

## 2. Responsibility Split: Deterministic Code vs. AI Models

| Pipeline Component | Executor | Input / Output | Latency & Cost | What It Guarantees |
| :--- | :--- | :--- | :--- | :--- |
| **Stage 0: Index Builder** (`ingest.py`) | **Deterministic Python** | `skills/01..15_*.md` $\to$ `skill_index.json` (`v2.2`) | Build time (`< 70 ms`, `$0`) | Parses YAML frontmatter, checks prompt-size hygiene caps, builds TF-IDF + Block-0 vectors and `embedding_text`. |
| **Stage 1A: Sparse Lexical Scorer** | **Deterministic Python/JS** | Query text + 15 skill records $\to$ `S_lex` $\in [0, 0.98]$ | `< 2 ms`, **`$0`** | Exact acronym/workflow matching (`IBNR`, `CRLF`, `XoL`, `GLM`, `RARC`, `OEP/AEP`, `IFRS 17`, `ASOP 23`) + negative penalties. |
| **Stage 1B: Dense Semantic Embedder** | **Embedding Model** *(optional)* | 15 `embedding_text` docs (cached) + 1 query $\to$ $\mathbb{R}^d$ vectors | `~150–400 ms` *(query only)* | Captures zero-lexical paraphrases & conceptual synonyms (*"underwriting contract clauses"* $\leftrightarrow$ `policy_document_analyzer`). |
| **Stage 1C: RRF & Score Fusion** | **Deterministic Math** | Ranked lists `S_lex`, `S_sem` $\to$ `S_hybrid` | `< 0.5 ms`, **`$0`** | Eliminates scale sensitivity via Reciprocal Rank Fusion (`k=60`) and prevents Top-2 misses via Top-3 / All-15 expansion. |
| **Stage 2: Pre-Flight Router** | **Router LLM + Regex Guards** | Query + Top-3 (or All-15) candidate summaries $\to$ `{decision, skill_id, reason}` | `~250–600 ms` | Separates *deliverable build intent* (`ENFORCE_SKILL`) from *onboarding/sign-off* (`REFERENCE_ONLY`) and *pure theory Q&A* (`NO_SKILL_NEEDED`). |
| **Stage 3: Governed Response Generator** | **Selected Chat LLM** | System Orchestrator + Skill Stage 1/2 (or clean Q&A persona) $\to$ Output | Full generation (`<= 2,800` cap) | Produces formula-verified workbooks, triangle projections, treaty burn sheets, GLM tables, and un-truncated derivations. |

---

## 3. Stage 0 — Zero-Cost Offline Ingestion & 15-Skill Context-Budget Hygiene (`ingest.py`)

In **`v2.2` (`schema_version: "2.2"`)**, `build_index()` in [`app/ingest.py`](../app/ingest.py) indexes all 15 actuary-first skills, capping every YAML index header at `<= 440` tokens, Stage 1 intake at `<= 320` tokens, and full Stage 1+2 runtime payload (`LLM_Tot`) at `<= 1,100` tokens (`496` Common Orchestrator). These limits act strictly as **engineering context-hygiene bounds** so loading a matched skill avoids diluting model attention—not as evaluation metrics. Each skill now includes a mandatory **`Required Actuarial & Statistical Calculation Formulas`** block so statistical definitions are never left implicit.

| # | `skill_id` | Domain Coverage | `IdxHdr` | `Stg 1` | `Stg 2` | `LLM_Tot` |
| :- | :--- | :--- | :---: | :---: | :---: | :---: |
| **01** | `excel_governance_modeling` | Account experience pricing, capping, `1-V-Q` gross-up | `430` | `221` | `653` | `874` |
| **02** | `consulting_ppt_builder` | Executive Pyramid storyline & zero-plug waterfalls | `369` | `234` | `573` | `807` |
| **03** | `governed_web_app_builder` | Interactive curve-fitting tool, MLE vs MoM, Hill `SE`, `VaR/TVaR` | `408` | `199` | `609` | `808` |
| **04** | `policy_document_analyzer` | Slip extraction, tower continuity, ROL, coinsurance, reinstatements | `409` | `214` | `652` | `866` |
| **05** | `loss_run_extractor` | Claim row tie-out, `CWOP` separation, Ex-CWOP severity, `SUMIFS` | `401` | `153` | `596` | `749` |
| **06** | `excel_rater_dependency_graph` | Rating chain audit, arc elasticity, capping leakage & collar breach | `414` | `163` | `506` | `669` |
| **07** | `actuarial_domain_qa` | Front-loaded BF/CL, Bühlmann-Straub $\hat{v},\hat{a}$, excess/reinst Q&A | `430` | `72` | `542` | `614` |
| **08** | `loss_reserving_triangle_ibnr` | `AY × Dev` paid/inc triangles, VW/Medial LDFs, CL/BF/Cape Cod IBNR | `431` | `232` | `862` | `1094` |
| **09** | `rate_indication_onlevel_trending` | Parallelogram `CRLF`, trend alignment, Cat/LAE, $Z=\sqrt{n/1082}$, PLR | `432` | `258` | `758` | `1016` |
| **10** | `reinsurance_treaty_xol_pricing` | Ground-up leveraged burn, ALAE basis, ILF/Riebesell, paid reinst ROL | `422` | `214` | `860` | `1074` |
| **11** | `glm_relativity_and_retention_opt` | Log-link GLM $\exp(\hat{\beta})$, 95% CI, Double-Lift, exact Off-Balance, logit retention | `423` | `220` | `830` | `1050` |
| **12** | `portfolio_monitoring_ave_pack` | Matched-policy `RARC`/`RPI`, centered 2-way mix-shift attribution, `AvE` | `421` | `211` | `881` | `1092` |
| **13** | `catastrophe_pml_accumulation` | `YLT`/`ELT` `OEP` vs `AEP`, 1-in-250 `PML` & `TVaR`, `AAL`, Gross-to-Net | `436` | `242` | `739` | `981` |
| **14** | `ifrs17_paa_gmm_valuation` | `PAA` `LRC`, Onerous `LC`, discounted `LIC` (`BEL`), Quantile & `CoC` `RA` | `416` | `201` | `655` | `856` |
| **15** | `actuarial_data_reconciliation_qa` | ASOP 23 GL tie-out, pro-rata day-count earned exposure, orphan/window checks | `431` | `223` | `806` | `1029` |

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
- **Anti-Truncation Generation Budget:** Default output budget raised from `2,000` to **`2,800`** across both Raw and Skill-RAG lanes (and `260` tokens for optional JSON screening notes) so multi-step derivations (e.g., Bühlmann-Straub estimators, LDF matrices) complete cleanly in human side-by-side tests.

---

## 8. Multi-Provider Unified Gateway & Browser Safety

All **8 providers** (`Google Gemini`, `OpenAI`, `Anthropic Claude`, `OpenRouter`, `Groq`, `Mistral AI`, `DeepSeek`, `Custom / Azure OpenAI`) run directly in the browser (`sessionStorage` key isolation, shared `AbortController` stop button, `max_completion_tokens` normalization for `o1/o3/o4/gpt-5`) with zero middleware or server key exposure.

---

## 9. Evaluation Methodology: How AI Models Assess Quality (Background Only) vs. Human Actuary Evaluation

We intentionally **remove automated AI-judge win counts and token-reduction percentages from project metrics**. Instead, we document clearly how the optional automated quality check works behind the scenes and why practicing actuaries run the real side-by-side evaluation using human-defined metrics.

1. **Background — How Models Assess Output Quality (`blind_judge_pair` in [`scripts/run_benchmark.py`](../scripts/run_benchmark.py) / `judgeBlindPair` in [`build_standalone.py`](../app/build_standalone.py)):**
   - **Blinded A/B Pairing:** Flips a deterministic PRNG (`Random(100 + idx)`) in Python or `Math.random() < 0.5` in JS so Response A and Response B cannot be identified by slot position.
   - **Prompted Chief P&C Pricing Actuary Persona:** Truncates each output (`3,400–3,600` chars) and asks a fast LLM to score `1.0–5.0` across 4 unweighted criteria: *(1) P&C Actuarial Accuracy & Technical Soundness, (2) Direct Relevance (penalizing unrequested Python/HTML code dumps or forced templates), (3) Actuarial Governance & Reconciliation Controls, (4) Practical Clarity for Actuaries / Underwriters*.
   - **Structured Verdict Parsing:** Returns `{score_a, score_b, better, reason}` (`<= 260` output allowance) with a `±0.15` tie band.
2. **Why We Do NOT Use AI Scores or Token Counts as Project Metrics:**
   - **LLM Self-Preference & Formatting Bias:** Automated model judges tend to reward structured headings, length, and phrasing aligned with their own generation style—overstating quality compared to real actuarial judgment.
   - **No Real Portfolio or Filing Validation:** Scoring truncated text excerpts cannot check whether formulas, reserving tails, rate indications, or IFRS 17 disclosures satisfy company experience data or ASOP / regulatory review.
   - **Token Counts Measure Prompt Hygiene Only:** Keeping retrieved skills compact prevents context drift, but shorter prompts do not imply greater actuarial usefulness or trustworthiness.
3. **Human-Led Side-by-Side Actuary Testing Protocol:**
   - Practicing Pricing, Reserving, Reinsurance, and Valuation actuaries test queries in the locked **`50% / 50%` Studio** (**Without RAG [Amber]** vs. **With Skill-RAG [Teal]**) or via the exported **15-Query Side-by-Side Actuary Test Pack (`Actuary_SideBySide_Human_Test_Pack.xlsx`)**, entering their own human scores, preferred lane, and rework notes (`01_Side_by_Side_Test` -> `02_Human_Actuary_Scorecard`).
4. **Deterministic Routing & UI Verification (`scripts/verify_skills_and_tokens.py`):**
   - Verifies engineering correctness only at `$0` cost: all **15** YAML schemas & prompt-size hygiene bounds (`<= 440` header, `<= 320` Stg1, `<= 1,100` Stg1+2), **73/73 (`100.0%`)** Top-1 disambiguation queries, **24/24 (`100.0%`)** Pre-Flight Router gates, and **5/5** Hybrid RRF unit tests. UI CSS locks `.score-list` (`max-height: 332px`) and `.method-card` (`507x620 px`).

---

## 10. Retrieval Math & Engineering Reference

| Engineering Component | Exact Mathematical Formula / Specification | Code Pointer |
| :--- | :--- | :--- |
| **Sparse Lexical Routing (`S_lex`)** | $\text{IDF}(t)=\ln\!\left(\frac{1+15}{1+\text{df}(t)}\right)+1.0$, $\text{asym}(\mathbf{q},\mathbf{d})=\frac{\mathbf{q}\cdot\mathbf{d}}{\|\mathbf{q}\|_2\,\|\mathbf{d}\|_2^{0.55}}$, $S_{\text{lex}}=\text{clip}\!\big((\text{asym}_{\text{pos}}-0.30\,\text{asym}_{\text{neg}})\cdot 0.72+\text{AnchorBoost},\,0,\,0.98\big)$ | [`rag_engine.py#L205-L211`](../app/rag_engine.py#L205-L211), [`build_standalone.py`](../app/build_standalone.py) |
| **Dense Semantic Calibration (`S_sem`)** | $S_{\text{sem}}(q, d)=\text{clip}\!\left(\frac{\cos(\mathbf{q},\mathbf{d}) - 0.35}{0.55},\,0.0,\,0.98\right)$ | [`calibrate_semantic_cosine`](../app/rag_engine.py#L226-L232) |
| **Hybrid RRF & Blended Score (`S_hybrid`)** | $\text{RRF}_{\text{norm}}=\min\!\big(1.0,\,61\cdot[\frac{0.45}{60+r_{\text{lex}}}+\frac{0.55}{60+r_{\text{sem}}}]\big)$; $S_{\text{hybrid}}=\min(0.98,\,0.40\,S_{\text{lex}}+0.40\,S_{\text{sem}}+0.20\,\text{RRF}_{\text{norm}})$ | [`compute_hybrid_fusion`](../app/rag_engine.py#L235-L290) |
| **Prompt-Size Hygiene Estimator (`BPE_est`)** | $\text{tok}(s)=\max\!\big(\text{round}(1.33\cdot\text{Words}),\,\text{round}(\text{Chars}/4.2)\big)$ (build-time cap check only) | [`ingest.py#L174-L176`](../app/ingest.py#L174-L176) |
| **`4 Modes` & `8 APIs`** | **4 Modes:** `hybrid_rrf`, `lexical_only`, `semantic_only`, `llm_full_catalog`. **8 Providers:** `Gemini`, `OpenAI`, `Anthropic`, `OpenRouter`, `Groq`, `Mistral`, `DeepSeek`, `Custom/Azure`. | [`rag_engine.py`](../app/rag_engine.py), `PROVIDER_CATALOG` |

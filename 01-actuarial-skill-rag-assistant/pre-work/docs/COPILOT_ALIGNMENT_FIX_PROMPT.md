# Copilot Implementation & Self-Review Prompt — Full Alignment to Reference `v2.3` Actuarial Skill-RAG Studio

> **How to use this file:** Paste this entire document into **GitHub Copilot Chat / Agent Mode** inside your Codespace for **`hackathon-brown-sheep-86/Actuarial-Skill-Augmented-RAG-Assistant`** (audited at baseline commit `098b873`).
>
> **Goal:** Fix why only the Gemini API currently works, fix Local Model Skill-RAG execution, bring the Studio UI colors, layout, KaTeX rendering, and all interactive controls into full parity with the reference `v2.3` Studio, replace stubbed CI/doc/PPTX builders with real implementations, and **run the mandatory Self-Review Gate** before finishing.

---

## 0. Reference Baseline & Ground Rules

- **Target Repository:** `hackathon-brown-sheep-86/Actuarial-Skill-Augmented-RAG-Assistant`
- **Reference Implementation (`v2.3`):** `https://github.com/satish-blip/AI_Hackathon/tree/main/01-actuarial-skill-rag-assistant/pre-work`
- **Reference 16-Skill Bundle (`.zip`):** `https://github.com/satish-blip/AI_Hackathon/raw/main/01-actuarial-skill-rag-assistant/pre-work/downloads/actuarial-rag-skills-v2.3.zip`
- **Core Rule:** Preserve full **Local Model support** (`FLAN-T5` → `Qwen2.5` via HuggingFace / Ollama) alongside all **8 Cloud API-key providers**, while aligning every single component (API proxy, UI colors, controls, RAG engine, verifier, docs, and PPTX) to the reference `v2.3` build.
- **Do not leave placeholders, stubs, or tautology tests.** Every feature listed below must be implemented end-to-end and verified in Part 5.

---

## Part 1 (P0 — Critical): Fix All Non-Gemini Cloud APIs (Why Only Gemini Currently Works)

An audit of `app/server.py` and `app/build_standalone.py` identified **8 exact root causes** why Gemini works while OpenAI, Anthropic, OpenRouter, Groq, Mistral, DeepSeek, and Azure/Custom fail. Fix **all 8**:

### 1.1 Add a Browser-Safe `User-Agent` Header in `app/server.py` (`cloud_http_request()`)
- **Current bug:** `cloud_http_request()` sends only `Content-Type` + auth header, so Python `urllib` sends `User-Agent: Python-urllib/3.11`. Cloudflare/WAF in front of **Groq, OpenRouter, Mistral** (and some OpenAI/Anthropic edges) immediately returns **HTTP `403` (Cloudflare error `1010`)**. Google's `generativelanguage.googleapis.com` does not block `Python-urllib`, which is why only Gemini succeeds.
- **Fix:** Always attach:
  ```python
  headers.setdefault("User-Agent", "ActuarialSkillRAGStudio/2.3 (Codespace-Proxy)")
  headers.setdefault("Accept", "application/json")
  ```

### 1.2 Allow Safe HTTPS Redirects Instead of `_NoRedirectHandler` (`app/server.py`)
- **Current bug:** `cloud_http_request()` installs `_NoRedirectHandler` which returns `None` on every redirect, whereas `gemini_request()` uses default `urllib.request.urlopen()` (which follows redirects). Any provider or corporate gateway returning `301/302/307/308` fails immediately.
- **Fix:** Replace `_NoRedirectHandler` with a `_SafeHttpsRedirectHandler` that follows up to 3 `301/302/307/308` redirects **only to `https://` URLs**, stripping `Authorization` / `x-api-key` / `api-key` headers if the target hostname changes.

### 1.3 Remove the Hard `Verify & Sync Models` Blocker & Ship `PROVIDER_CATALOG` Defaults (`app/build_standalone.py`)
- **Current bug:** If `/models` fails (due to 1.1/1.2, a restricted key lacking `models:read`, or an Azure endpoint without `/models`), `syncedKey` is cleared and generation is hard-blocked (`"Verify & Sync ... models before generating"`).
- **Fix:**
  - Embed a pre-populated static `PROVIDER_CATALOG` default model list for **all 8 cloud providers**:
    - **Gemini:** `auto`, `gemini-2.5-flash`, `gemini-2.5-pro`, `gemini-2.5-flash-lite`, `gemini-2.0-flash`
    - **OpenAI:** `auto`, `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `gpt-4.1-mini`, `o3-mini`
    - **Anthropic:** `auto`, `claude-sonnet-4-20250514`, `claude-3-7-sonnet-latest`, `claude-3-5-haiku-latest`
    - **OpenRouter:** `auto`, `openai/gpt-4o-mini`, `anthropic/claude-3.5-sonnet`, `google/gemini-2.5-flash`, `qwen/qwen-2.5-72b-instruct`
    - **Groq:** `auto`, `llama-3.3-70b-versatile`, `llama-3.1-8b-instant`, `qwen-qwq-32b`
    - **Mistral:** `auto`, `mistral-large-latest`, `mistral-small-latest`
    - **DeepSeek:** `auto`, `deepseek-chat`, `deepseek-reasoner`
    - **Azure / Custom:** `auto` + Custom Model / Deployment ID input
  - Add a **`Custom Model ID…`** input option so any user can type a model or deployment name directly.
  - Make `Verify & Sync Models` **non-blocking**: if `/models` succeeds, merge live models into the dropdown; if `/models` fails, show a clear warning badge (`Sync failed — using default catalog`) and **still allow generation**.

### 1.4 Fix OpenRouter `/models` Query String & Required Headers (`app/server.py` & `app/build_standalone.py`)
- **Current bug:** Calls `/models?limit=500&endpoints=%2Fapi%2Fv1%2Fchat%2Fcompletions` (non-standard OpenRouter filter) and omits OpenRouter attribution headers.
- **Fix:** Call plain `https://openrouter.ai/api/v1/models` and send:
  ```python
  "HTTP-Referer": "http://localhost:8000",
  "X-Title": "Actuarial Skill-RAG Studio",
  ```

### 1.5 Fix Azure OpenAI Endpoint Validation (`app/server.py` & `app/build_standalone.py`)
- **Current bug:** Rejects standard Azure deployment URLs (`/openai/deployments/<deployment>/chat/completions?api-version=...`) and forces `/openai/v1/models`, which many Azure resources do not expose.
- **Fix:** Accept **both** `/openai/v1/...` and classic `/openai/deployments/<deployment>/chat/completions?api-version=...` endpoints using the `api-key` header, and never require `/models` sync to pass on Azure.

### 1.6 Allow Optional Corporate / Private Custom Gateways (`app/server.py`)
- **Current bug:** Unconditionally rejects RFC1918/private IP addresses (`not address.is_global`), blocking office/VPN LLM gateways.
- **Fix:** Keep SSRF host allowlists on standard named cloud providers, and allow private/corporate custom gateways when `ALLOW_PRIVATE_GATEWAYS=1` (env var) or when the user explicitly opts in via the Custom Gateway config.

### 1.7 Fix Non-Gemini Pre-Flight Router JSON Parsing & `maxTokens` Cap (`app/build_standalone.py`)
- **Current bug:** Gemini receives `response_mime_type: 'application/json'`, whereas other cloud providers return plain text (often wrapped in ```` ```json ... ``` ```` fences) and `classifyPreflight()` calls bare `JSON.parse(raw)` — silently failing pre-flight routing on non-Gemini providers. In addition, `providerGenerate()` defaults `maxTokens = 1024`, truncating actuarial formulas and tables.
- **Fix:**
  - Add `extractJsonObject(raw)` that strips markdown code fences and extracts the first balanced `{...}` object before `JSON.parse`.
  - Raise default `maxTokens` in `providerGenerate()` from `1024` to **`2800`**.
  - For OpenAI `o1`/`o3`/`o4`/`gpt-5` models, send `max_completion_tokens` instead of `max_tokens`.

### 1.8 Default Transport to `proxy` & Surface Exact Error Diagnostics (`app/build_standalone.py`)
- **Current bug:** Direct browser mode fails CORS on OpenAI, Groq, DeepSeek, Mistral, and Azure (only Gemini allows direct browser CORS).
- **Fix:** Auto-default `transport` to **`proxy`** whenever `window.location.protocol` is `http:`/`https:` on `localhost`, `127.0.0.1`, or `*.app.github.dev` (Codespace). Surface the exact HTTP status code + provider error body in the UI status pill, and show a reminder to restart `server.py` if `/api/providers/*` returns `404`.

---

## Part 2 (P0 — Critical): Fix Local Model Mode (`app/build_standalone.py`, `app/server.py`, `app/local_llm.py`)

1. **Run Real Sequential Raw vs. Skill-RAG Generation (Remove Placeholder Shortcut):**
   - Remove the `Placeholder · not model-generated` dummy text on the Left (Raw) card.
   - Run **two sequential** `POST /api/local/chat` calls:
     1. `Step 1/2 — Generating Unassisted Raw response…` (Left card: user question only, no orchestrator, no skill).
     2. `Step 2/2 — Generating Skill-RAG response…` (Right card: full `00_common_orchestrator.md` + routed Skill body).
2. **Inject Real Orchestrator + Routed Skill (Remove Hardcoded 1-Line Prompt):**
   - Remove `'Answer as a P&C actuary. State assumptions.'`.
   - Inject the real `00_common_orchestrator.md` + routed Skill (`stage1_body` / `stage2_body` / `full_body`). For small-context local models (`FLAN-T5-small`/`base`, `<= 1024` tokens), automatically use a compact summary + Stage 1/2 budget; for `Qwen2.5-1.5B/3B/7B+`, inject the full orchestrator + skill text.
3. **Add `Unload RAM` UI Button:**
   - Add an **`Unload RAM`** button in the Local Model bar wired to `POST /api/local/unload`, plus a live model/device/RAM status badge.
4. **Cache `SentenceTransformer` Singleton & Wire Local Embeddings:**
   - In `app/local_llm.py` / `app/server.py`, cache loaded `SentenceTransformer` instances in a module-level dict (`_EMBEDDER_CACHE[model_name]`) — never re-instantiate on every `POST /api/local/embeddings` request.
   - Wire `POST /api/local/embeddings` into the Studio's `hybrid_rrf` and `semantic_only` retrieval modes when Local Model mode (or an embedding-less cloud provider) is active.

---

## Part 3 (P1): Full UI Colors, Layout, KaTeX & Usability Parity (`app/static/styles.css`, `app/build_standalone.py`, `app/server.py`)

### 3.1 Exact Visual Color Palette (Match Reference `styles.css`)
Replace the identical white/navy cards with our exact color system:

```css
:root {
  --bg-canvas: hsl(214, 32%, 97%);
  --bg-surface: hsl(0, 0%, 100%);
  --bg-subtle: hsl(213, 28%, 95%);
  --bg-code: hsl(215, 35%, 13%);
  --text-code: hsl(210, 35%, 94%);

  --ink-900: hsl(213, 56%, 15%);
  --ink-700: hsl(213, 32%, 28%);
  --ink-500: hsl(213, 20%, 44%);
  --ink-400: hsl(213, 16%, 58%);

  --border-light: hsl(214, 24%, 88%);
  --border-strong: hsl(214, 22%, 78%);

  --brand-primary: hsl(207, 78%, 29%);
  --brand-primary-hover: hsl(207, 82%, 23%);
  --brand-soft: hsl(207, 68%, 94%);

  --teal-accent: hsl(164, 86%, 26%);
  --teal-soft: hsl(156, 64%, 94%);

  /* Left Card: Unassisted Raw Prompt (Warm Amber / Terracotta) */
  --raw-surface: #fff7ed;
  --raw-header: #ffedd5;
  --raw-body: #fffdf9;
  --raw-border: #d97706;
  --raw-border-soft: #fdba74;
  --raw-ink: #9a3412;

  /* Right Card: With Actuarial Skill-RAG (Crisp Emerald / Teal) */
  --rag-surface: #ecfdf5;
  --rag-header: #d1fae5;
  --rag-body: #f8fefb;
  --rag-border: #059669;
  --rag-border-soft: #6ee7b7;
  --rag-ink: #065f46;

  /* Reference-Only Indigo Accent */
  --ref-bg: #eef2ff;
  --ref-border: #6366f1;
  --ref-ink: #3730a3;
}
```

- **Open Explorer Mode:**
  - Left card uses Warm Amber (`--raw-surface`, `--raw-header`, `2px solid var(--raw-border)` or `4px` top border, badge `RAW PROMPT ONLY`).
  - Right card uses Crisp Emerald (`--rag-surface`, `--rag-header`, `var(--rag-border)`, badge `SKILL ENFORCED`, or indigo `REFERENCE ONLY` when routed as `REFERENCE_ONLY`).
- **Zero-Leak Blind Mode (`🙈 Blind Scoring Mode`):**
  - Neutralize **both** cards to slate (`#64748b` top border, `#f8fafc` header, `Response A` / `Response B`).
  - Hide all color coding, router badges, timing/model metadata, and prompt inspectors until the user submits a vote; reveal true Warm Amber vs. Crisp Emerald identities immediately post-vote.

### 3.2 Decluttered Comparison Cards & Clean Expand Modal
- Locked `50% / 50%` equal-height (`620px`) scrollable output cards (`grid-template-columns: minmax(0, 1fr) minmax(0, 1fr)`).
- Single-line `.api-meta-strip` (model name, latency in `ms`, token/fallback indicator).
- **One unified collapsed `<details class="card-tools-drawer">`** per card (closed by default) housing all non-reading controls:
  - Right card drawer: Router Decision summary, `Inspect Router Prompt / Verdict / Regex Guards`, `Build Deliverable in UI` (`.xlsx` / `.pptx` / `Dependency Graph`), and `Inspect Exact Prompt Sent`.
  - Left card drawer: `Inspect Exact Prompt Sent`.
- **`⤢ Expand`** button on each card + **`⤢ Fullscreen Compare`** button opening a `.expand-modal` (`96vw × 92vh`) with:
  - `Left | Right | Side-by-Side` tab switcher
  - Clean reading typography (`max-width: 920px` in single view)
  - Optional collapsible details footer
  - `Esc` key to close and full zero-leak Blind Mode parity.

### 3.3 Restore All Missing Studio UI Controls
1. **`Retrieval` 4-Mode Dropdown:** `hybrid_rrf` (default), `lexical_only`, `semantic_only`, `llm_full_catalog`, wired to real dense embeddings (Gemini / OpenAI / OpenRouter / Mistral / Local `/api/local/embeddings`) with automatic graceful fallback to `Lexical + Full-Catalog` for embedding-less providers (Anthropic, Groq, DeepSeek).
2. **`RAG Flow` Dropdown:** `1-Click Full Compare` vs. `2-Turn Gate` (renders Stage-1 numbered intake questions with clickable assumption chips, `Build Stage 2 →`, and `Use Defaults`).
3. **`Router Mode` Dropdown:** `Auto Pre-Flight Router` vs. `Force 01..16` (all 16 skills selectable).
4. **Left 16-Skill Score Rail:** Scrollable panel listing all 16 skills with live progress bars, `Lex / Sem / RRF` sub-tags, active skill highlight, and recent session run history.
5. **Real Top-5 Hybrid Fusion Inspector:**
   - Compute and display **true Lexical Rank**, **true Semantic Rank**, calibrated `S_lex`, `S_sem`, `RRF_norm`, and `S_hybrid = min(0.98, w_lex * S_lex + w_sem * S_sem + w_rrf * RRF_norm)` (never fake `i + 1` for both ranks!).
   - Changing `lexWeight` / `semWeight` / `rrfWeight` must dynamically recompute and re-sort the Top-5 table live.
   - Display explicit **Floor (`>= 0.32`)** and **Dominance (`top1 >= 1.75 * top2`)** pass/fail status.
6. **Full Human Preference Database Drawer (`🗂️ Human Database`):**
   - Inputs for **Reviewer Name**, **Experience Level** (`Analyst`, `Mid-Level`, `Senior / FIA / FCAS`, `Underwriter / Exec`), and **Notes**.
   - **4 Vote Options:** `Left`, `Right`, `Tie`, and **`Both Weak`**.
   - Persist to `localStorage` AND `POST /api/evaluations` (`logs/human_evaluations.jsonl`).
   - Full record table viewer, **Team JSONL Import / Merge**, and **`.xlsx` / `.csv` / `.jsonl` export**.
7. **15-Query Side-by-Side Actuary Test Pack Drawer:** Run all 15 benchmark queries across Raw vs. Skill-RAG and export `Actuary_SideBySide_Human_Test_Pack.xlsx`.
8. **Full Markdown + KaTeX Rendering:**
   - Vendor `katex.min.css` alongside `katex.min.js` (render HTML+CSS, not broken MathML-only fallback).
   - Upgrade `renderMarkdown()` to support GFM tables (`| col |`), blockquotes (`>`), `h1`–`h6`, nested bullet/numbered lists, fenced code blocks, links (`[text](url)`), and inline/display LaTeX (`$...$`, `$$...$$`, `\(...\)`, `\[...\]`).
9. **Dynamic Pure-JS Deliverable Builders:**
   - Replace the hardcoded `463050` `.xlsx`, `alert()` `.pptx`, and static 2-box SVG with real pure-JS builders that parse the live LLM output into a downloadable multi-tab formula-driven `.xlsx` (OOXML ZIP), downloadable `.pptx` storyboard, and interactive Ceteris Paribus SVG sensitivity graph with working sliders.
10. **Serve `/docs/*` in `app/server.py`:**
    - Add a static route serving `pre-work/docs/<filename>` at `/docs/<filename>` so clicking **"Plain-English Guide"** (`docs/How-Actuarial-Skill-RAG-Works-Plain-English-Guide.pdf` and `docs/plain_english_guide.html`) returns **HTTP 200** instead of `404`.

---

## Part 4 (P1): Backend Engine, Skills, Verifier, Docs, PPTX & Repo Hygiene

1. **Fix `app/ingest.py`:**
   - Fix line 49 bug: `" ".join(meta.get("domain", ""))` splits the string `"Reserving"` into `"R e s e r v i n g"`. Change to `str(meta.get("domain", ""))`.
   - Split each skill on `<!-- STAGE_SPLIT -->`, store `stage1_body`, `stage2_body`, and `full_body` in `skill_index.json`, and index YAML routing metadata cleanly without diluting it with the full Stage 2 body.
2. **Sync Orchestrator, Schema & Skills:**
   - Sync full `prompts/00_common_orchestrator.md` (`v1.2`, ~2.7 KB) and `SKILL_SCHEMA_SPEC.md` (~4.6 KB) from the reference repo.
   - Verify all 16 `skills/01_*.md` … `16_*.md` match `v2.3` (including governance fields `owner`, `last_peer_review`, `sources`).
3. **Replace Tautology Verifier (`scripts/verify_skills_and_tokens.py`):**
   - Replace stub assertions (like `abs(7450000 - 7450000) < 100`) with the real verifier that parses every `skills/*.md` file, enforces YAML keys and token budgets (`<= 440` YAML, `<= 320` Stage 1, `<= 1,100` Stage 1+2), bans forbidden code phrases (`python-pptx`, `openpyxl`, `RGBColor`, `data_only=False`), runs all 77 disambiguation queries + 25 router-gate tests + 5 Hybrid RRF unit tests + **19 worked-example arithmetic checks** against numbers parsed from the `.md` files, and regenerates `app/index/skill_index.json`.
4. **Upgrade Docs & Editable 11-Slide Light-Mode Executive PPTX:**
   - Sync full `docs/TECHNICAL_ARCHITECTURE.md`, 6-page `docs/How-Actuarial-Skill-RAG-Works-Plain-English-Guide.pdf`, and `docs/plain_english_guide.html` (peer-level, non-condescending tone — no "No PhD Required" or "black box" phrasing — with worked rank/floor examples).
   - Upgrade `scripts/build_executive_deck.py` and add `scripts/gate_check_pptx.py` to generate the full **11-slide light-mode (`#FFFFFF` background on every slide)** McKinsey executive + technical appendix deck (`docs/Actuarial-Skill-RAG-Executive-Deck.pptx`) with highlighted `[TBD]` / `[USER UPDATE REQUIRED]` blind-test placeholders and `0 errors, 0 warnings`.
5. **Repository Hygiene:**
   - Add `.gitignore` covering `__pycache__/`, `*.pyc`, `.venv/`, `logs/human_evaluations.jsonl`.
   - Untrack all committed `.pyc` files (`git rm -r --cached '**/__pycache__' '*.pyc'`).

---

## Part 5 (MANDATORY): Copilot Self-Review & Verification Gate

**Do NOT finish or report completion until you execute EVERY check below, inspect the actual output, fix any failure, and print a final Self-Review Alignment Scorecard with real command outputs:**

1. **Skill, Routing & Real Math Verification:**
   ```bash
   python3 01-actuarial-skill-rag-assistant/pre-work/scripts/verify_skills_and_tokens.py
   ```
   - Must end with `OVERALL STATUS: PASS`.
   - Confirm via grep that zero tautology checks (e.g., `7450000 - 7450000`) remain in `verify_skills_and_tokens.py`.

2. **Studio Build, Sync & JS Syntax Check:**
   ```bash
   python3 01-actuarial-skill-rag-assistant/pre-work/app/build_standalone.py
   diff -q 01-actuarial-skill-rag-assistant/pre-work/app/standalone_studio.html \
           01-actuarial-skill-rag-assistant/pre-work/app/static/index.html
   ```
   - Extract inline `<script>` from `standalone_studio.html` and run `node --check` (or `jsc`) → must exit `0` with zero syntax errors.

3. **Backend & Multi-Provider Proxy Test Suite (Automated Python Test):**
   Write and run a Python test script (e.g., `pytest` or `unittest`) verifying:
   - `cloud_http_request()` sends a non-empty custom `User-Agent` (never `Python-urllib`) and safely handles HTTPS redirects.
   - Mocked `POST /api/providers/chat` & `POST /api/providers/models` succeed for **all 8 cloud providers** (Gemini, OpenAI, Anthropic, OpenRouter, Groq, Mistral, DeepSeek, Azure), and generation is **not** blocked when `/models` returns `403`.
   - `POST /api/local/chat` receives real `00_common_orchestrator.md` + routed Skill content (not `'Answer as a P&C actuary'` and no `'Placeholder'` shortcut), and `SentenceTransformer` is cached across repeated `/api/local/embeddings` calls.
   - `GET /docs/How-Actuarial-Skill-RAG-Works-Plain-English-Guide.pdf` returns **HTTP 200**.
   - `POST /api/evaluations` + `GET /api/evaluations` round-trips `reviewer`, `reviewer_level`, `notes`, and `both_weak`.

4. **UI Color & Control Parity Audit:**
   Verify in `app/static/styles.css` and built `standalone_studio.html`:
   - Exact color tokens present: `#fff7ed`, `#d97706`, `#ecfdf5`, `#059669`, `#eef2ff`.
   - Single collapsed `.card-tools-drawer` per card and `.expand-modal` present.
   - All 10 required controls present and wired: `Retrieval` (4 modes), `RAG Flow` (1-Click / 2-Turn), `Router Mode` (Auto / Force 01..16), `16-Skill Score Rail`, `Top-5 Fusion Table` (real ranks + 0.32/1.75× floor), `Human Database Drawer` (with `Both Weak` + reviewer/level/notes + exports), `15-Query Test Pack`, `Expand / Fullscreen Compare`, `Blind Mode`, and `Unload RAM`.

5. **Executive PPTX Gate Check:**
   ```bash
   python3 01-actuarial-skill-rag-assistant/pre-work/scripts/build_executive_deck.py
   python3 01-actuarial-skill-rag-assistant/pre-work/scripts/gate_check_pptx.py \
           01-actuarial-skill-rag-assistant/pre-work/docs/Actuarial-Skill-RAG-Executive-Deck.pptx
   ```
   - Must output `passed: true`, `0 errors`, `0 warnings`, 11 slides, all `#FFFFFF` light background.

6. **Git Hygiene Check:**
   ```bash
   git ls-files '*.pyc'
   git status --short
   ```
   - `git ls-files '*.pyc'` must be empty.

7. **Output Final Self-Review Alignment Scorecard:**
   Present a concise markdown table listing every item in Parts 1–4 with `PASS / FAIL`, exact command/test evidence, and confirm that any item found `FAIL` or `PARTIAL` during self-review was fixed and re-verified before stopping.

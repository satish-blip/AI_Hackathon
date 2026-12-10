# Prompt 2 — Dual-Version Showcase: Static Studio (`v1`) + Dynamic Router Calibration Studio (`v2`)

> **Prerequisite:** Run [`CODESPACE_REPLICATION_PROMPT.md`](./CODESPACE_REPLICATION_PROMPT.md) first so the base `v2.3` Actuarial Skill-RAG Studio (16 skills, 4-stage Hybrid RAG + Pre-Flight Router, Local FLAN-T5 → Qwen2.5 models, and 8 cloud providers) is built and passing all verification gates.

You are extending the existing **Actuarial Skill-RAG Studio** inside this GitHub Codespace so we can **showcase TWO distinct versions side by side**:

1. **Version 1 — Static Studio (`v1` Baseline):** Keeps the current studio completely intact and frozen (fixed retrieval + static Pre-Flight Router + deterministic regex guards; zero live adaptation).
2. **Version 2 — Adaptive Studio (`v2` Dynamic Router Calibration):** Adds live, weight-free **Dynamic Router Calibration** driven by actuary feedback and blind votes — adapting routing boundaries without changing a single model weight.

Both versions must be served from the **same `server.py` (port `8505`)** and built into standalone HTML files so presenters can either open `/v1` and `/v2` in two side-by-side browser tabs or flip between them with one click during a live demo.

---

## 1. Dual-Version Architecture (Zero Regression on `v1`)

| Version | Route on `server.py` | Built HTML Artifacts | Behavior |
| :--- | :--- | :--- | :--- |
| **`v1` — Static Baseline** | `/` and `/v1` | `app/standalone_studio.html` & `app/static/index.html` | **Frozen baseline.** Identical static Hybrid Retrieval + static Pre-Flight Router + regex guards. Add only a clean top-bar switcher pill: `v1 Static Baseline (Active) | Open v2 Dynamic Calibrated ↗`. |
| **`v2` — Dynamic Calibrated** | `/v2` | `app/standalone_studio_adaptive.html` & `app/static/adaptive.html` | **Adaptive edition.** Same 16 skills, Local/Cloud models, Blind Arena, and builders — PLUS live Dynamic Router Calibration, Calibration Console drawer, post-vote 1-click routing feedback, and a live **Static vs. Calibrated Diff Badge** in the Router Trace Inspector. |

**Non-Negotiable Rule:** Do NOT break or alter `v1`'s routing math, token budgets, or existing `verify_skills_and_tokens.py` results (`16/16` schemas, `77/77` disambiguations, `25/25` router gates, `5/5` RRF tests, `19/19` worked-example math checks).

---

## 2. Backend Calibration Store & REST API (`app/router_calibration.py` + `app/server.py`)

### 2.1 Calibration Store (`app/router_calibration.py`)
Create `app/router_calibration.py` backed by a human-readable JSONL file at `app/logs/router_calibration.jsonl` (and mirrored in browser `localStorage` under `actuarial_router_calibration_v1` for standalone `file://` mode).

Each calibration record has this exact schema:
```json
{
  "id": "rc_1796800000_ab12c",
  "timestamp": "2026-12-10T11:30:00Z",
  "query": "Walk me through how to set up an IFRS 17 risk adjustment",
  "original_decision": "ENFORCE_SKILL",
  "original_skill": "ifrs17_paa_gmm_valuation",
  "preferred_decision": "REFERENCE_ONLY",
  "preferred_skill": "ifrs17_paa_gmm_valuation",
  "reason": "Actuary wanted concise methodology guidance, not a 5-tab workbook build",
  "confirmations": 2,
  "pinned": false,
  "reviewer_level": "Senior / FCAS",
  "active": true
}
```

Implement these functions in `router_calibration.py`:
- `load_records()` / `save_records()`
- `upsert_correction(record)`: If an active record already exists with identical normalized query + same `(preferred_decision, preferred_skill)`, increment `confirmations += 1` (and update `pinned`/`reason` if provided) instead of creating duplicates.
- `retrieve_calibration_examples(query, k=3, min_sim=0.28, min_confirmations=2, reviewer_level=None)`:
  - Filter to records where `active == True` AND (`confirmations >= min_confirmations` OR `pinned == True`).
  - Optionally boost or filter by `reviewer_level` when role-aware scoping is toggled on.
  - Score similarity between incoming `query` and each record's `query` using the exact `$0` TF-IDF + stemmed unigram/bigram cosine similarity from `ingest.py` (`< 1 ms`).
  - Return top `k` matches with `sim >= min_sim`, sorted by `(sim * (1.15 if pinned else 1.0))` descending.
- `format_calibration_prompt_block(examples, max_tokens=120)`:
  - Formats matched examples into a compact few-shot block (`<= 120` tokens) for Stage 2 Router injection.
- `export_ci_router_tests(min_confirmations=3)`:
  - Emits ready-to-paste Python tuples for `ROUTER_GATE_TESTS` in `scripts/verify_skills_and_tokens.py` so proven team corrections can graduate into permanent CI regression tests.

### 2.2 REST Endpoints in `app/server.py`
Add these endpoints to `server.py` without changing any existing routes:
- `GET /v1` → serves `static/index.html` (Static Baseline)
- `GET /v2` → serves `static/adaptive.html` (Dynamic Calibrated)
- `GET /api/calibration` → returns `{records: [...], active_count, pinned_count}`
- `POST /api/calibration` → calls `upsert_correction(payload)` and returns saved record
- `PATCH /api/calibration/<id>` → toggles `active` or `pinned`, or edits `reason`
- `DELETE /api/calibration/<id>` → removes a single record
- `POST /api/calibration/reset` → clears calibration store (useful for resetting between live demos)
- `GET /api/calibration/export-ci` → returns `{python_snippet: "...", count: N}`
- `GET /api/calibration/sync` & `POST /api/calibration/sync` → pulls/pushes `data/router_calibration.jsonl` (and optional `data/human_evaluations.jsonl`) against the GitHub-hosted `calibration-data` branch

### 2.3 GitHub-Hosted Persistent Database (Retain Router Learning Across Sessions)
So that router learning (and optionally blind human votes) **persists permanently even after closing the browser tab, clearing cache, or shutting down the Codespace**, implement a zero-server **GitHub-Hosted Database** backed by a dedicated data branch:

1. **Dedicated Data Branch (`calibration-data`):**
   - Store shared records on an orphan/data branch named `calibration-data` at `data/router_calibration.jsonl` (and optionally `data/human_evaluations.jsonl`).
   - Keeping live data on `calibration-data` keeps `main` code history clean, avoids triggering code CI on every vote, and gives every rule change a full immutable Git audit trail (`commit SHA`, `timestamp`, `author`, `diff`).
2. **Auto-Load on Page Open (`DOMContentLoaded`):**
   - When `v2` opens, automatically fetch the latest `data/router_calibration.jsonl` from GitHub (`GET https://api.github.com/repos/{owner}/{repo}/contents/data/router_calibration.jsonl?ref=calibration-data`, or via `server.py` `GET /api/calibration/sync` for private repos) and **union-merge** with any unsynced local `localStorage` records (deduplicating by `id` / normalized query and keeping the highest `confirmations`).
3. **Three Write Paths (Covers Codespaces, GitHub Pages & Strict Read-Only Office Policies):**
   - **Path A — Inside GitHub Codespace (`server.py`, Zero Manual Token Entry):** `server.py` automatically uses the Codespace's built-in `GITHUB_TOKEN` (or `gh auth token`) via `POST /api/calibration/sync` to fetch the latest `sha`, union-merge JSONL, and commit+push to `calibration-data`.
   - **Path B — Standalone Browser / GitHub Pages (Zero Backend):** Optional Fine-Grained GitHub PAT input (scoped *only* to `Contents: Read & Write` on this single repo, kept strictly in `sessionStorage` — never hardcoded or written to `localStorage`). On save or clicking **`☁️ Push to GitHub`**, call GitHub Contents API `GET` (read current `sha` + base64 content) → union-merge JSONL → `PUT /repos/{owner}/{repo}/contents/data/router_calibration.jsonl` with an automatic **`409 Conflict` retry loop (up to 3 retries)** so concurrent actuaries never overwrite each other.
   - **Path C — Zero-PAT Corporate Fallback (GitHub Action):** Include an optional `.github/workflows/sync_calibration.yml` workflow triggered on labeled GitHub Issues (`calibration-update`). Read-only reviewers click **`Submit Rule via GitHub Issue`** to open a pre-filled issue; the Action validates the JSON schema and commits the merged rule to `calibration-data` automatically.
4. **UI Sync Controls inside `v2` Calibration Console:**
   - Show target repo/branch (`owner/repo @ calibration-data`), live sync badge (`☁️ Synced with GitHub (N rules)` vs. `● Unsynced local changes`), **`🔄 Pull Latest`**, **`☁️ Push to GitHub`**, and the optional `sessionStorage` PAT input (auto-hidden when `server.py` detects Codespace auth).

---

## 3. Stage 2 Dynamic Calibration Mechanics (Dual Parity Python + Browser JS)

Implement identical calibration logic in `rag_engine.py` (when `use_calibration=True`) and inside the `v2` Studio bundle (`build_standalone.py --mode adaptive` or a shared builder that emits both `v1` and `v2`):

1. **Compute Static Baseline Verdict First (`< 1 ms` local / trace baseline):**
   - Always record `static_baseline: {decision, skill_id}` alongside the calibrated run so the `v2` UI can show an exact before/after diff.
2. **Retrieve Top `K = 3` Active Team Corrections (`sim >= 0.28`, `confirmations >= 2` or `pinned == true`):**
   - If zero examples match, `v2` behaves **100% identically to `v1`**.
3. **Inject Dynamic Few-Shot Block into `runPreFlightRouterLLM()` (Cloud LLMs + Local Qwen2.5):**
   - Right before `USER QUESTION:`, append (`<= 120` tokens):
     ```text
     TEAM CALIBRATION EXAMPLES (past actuary routing corrections for similar queries):
     1. Query: "<past_query>" -> Preferred: <preferred_decision> (<preferred_skill>) | Why: <reason>
     ...
     ```
4. **Offline / Tiny Local FLAN-T5 Fallback (`classifySkillNeedLocally()`):**
   - When no Router LLM runs (e.g., `lexical_only` offline mode, timeout, or tiny `google/flan-t5-small`/`base`), if the top matched calibration record has **high similarity (`sim >= 0.72`)**, deterministically apply its `preferred_decision` and `preferred_skill` and mark `router_source = "Local Rule + Team Calibration"`.
5. **Hard Safety Rail Preserved:**
   - The deterministic regex veto (`ONBOARD_OR_GOVERNANCE`, `PURE_THEORY_QA`, `EXPLICIT_DELIVERABLE`) still protects against accidental template hijacking — unless a Lead Actuary explicitly set `pinned: true` on a high-similarity (`>= 0.72`) override, which is transparently flagged in `router_trace`.

---

## 4. `v2` Adaptive Studio UI Additions (Keep Cards Decluttered & Blind Mode Zero-Leak)

Keep the exact decluttered card layout (collapsed `.card-tools-drawer` + `⤢ Expand` fullscreen modal) and add these `v2`-only controls:

1. **Top-Bar Version Switcher Pill (on both `v1` and `v2`):**
   - Clearly labels the active edition (`v1 — Static Router Baseline` vs. `v2 — Dynamic Router Calibration`) with a 1-click link to open/switch to the other version.
2. **Calibration Console Drawer (`🧭 Router Calibration (N active)` button in header):**
   - Collapsible full-width drawer (same clean style as `🗂️ Human Database`) with:
     - Live toggle: `Enable Dynamic Calibration` (on/off) + `Role-Aware Scoping (match reviewer_level)` checkbox
     - Table of all saved calibration records (`Query`, `Static → Preferred`, `Confirmations`, `Pinned`, `Active` toggle, `Delete`)
     - Action buttons: `⬇ Export .jsonl`, `⬆ Import / Merge`, `📋 Copy CI Tests (ROUTER_GATE_TESTS)`, and `↺ Reset Demo Store`
3. **1-Click Routing Calibration Feedback (Zero-Leak Safe):**
   - **In Blind Scoring Mode:** NEVER shown before voting! Appears **only after vote reveal** (especially highlighted when `Without RAG` or `Both Weak` won):
     - Quick pills: `Too heavy → Direct Q&A (NO_SKILL_NEEDED)` | `Concepts Only → REFERENCE_ONLY` | `Needed Full Build → ENFORCE_SKILL` | `Wrong Skill` (16-skill dropdown)
     - Optional 1-line `Reason` input + `📌 Pin Immediately (Lead Actuary)` checkbox + `Save Calibration Rule` button.
   - **In Open Explorer Mode:** Same compact `🧭 Calibrate Router for This Query` option tucked cleanly inside the collapsed `.card-tools-drawer` so the main reading area stays 100% uncluttered.
4. **Live "Static vs. Calibrated" Diff Badge in Router Trace Inspector:**
   - Inside `🔍 Inspect Exact Router Prompt, LLM Verdict & Regex Guards`, show:
     - Which calibration examples were retrieved (with similarity scores)
     - If calibrated routing differed from `v1` static routing, highlight a crisp pill:
       `⚡ Calibrated Shift: v1 Static (ENFORCE_SKILL) → v2 Calibrated (REFERENCE_ONLY)`

---

## 5. Built-In 5-Minute Live Showcase Script (Add to `pre-work/README.md`)

Document this 3-step live demo flow so presenters can showcase `v1` vs. `v2` cleanly in front of stakeholders:
1. **Run a borderline query in `v1 Static` (`/v1`):** e.g., *"Walk me through how to set up an IFRS 17 risk adjustment for our quarterly review"* → show how `v1` statically routes it (`ENFORCE_SKILL` full 5-tab workbook blueprint).
2. **Record 1 team preference in `v2 Adaptive` (`/v2`):** Run the same query, click `Concepts Only → REFERENCE_ONLY` + check `📌 Pin Immediately` (simulating Lead Actuary sign-off), and save to `router_calibration.jsonl`.
3. **Re-run a paraphrased query in `v2`:** e.g., *"Walk me through setting up an IFRS 17 risk adjustment"* → open the Router Trace Inspector to show **`⚡ Calibrated Shift: v1 Static (ENFORCE_SKILL) → v2 Calibrated (REFERENCE_ONLY)`** and the clean, concise actuarial answer — **with zero model weight updates**!

---

## 6. Automated Verification Gate (`scripts/verify_dynamic_router.py`)

Create and run `01-actuarial-skill-rag-assistant/pre-work/scripts/verify_dynamic_router.py` and confirm **100% PASS** on all checks:
1. Existing `verify_skills_and_tokens.py` still exits `0` (`OVERALL STATUS: PASS` — `16/16`, `77/77`, `25/25`, `5/5`, `19/19`).
2. `v1` Static Studio (`standalone_studio.html` == `static/index.html`) is byte-identical and parses with zero JS syntax errors.
3. `v2` Adaptive Studio (`standalone_studio_adaptive.html` == `static/adaptive.html`) is byte-identical, parses with zero JS syntax errors, and contains zero calibration/router leaks in unrevealed Blind Mode.
4. Unit tests on `router_calibration.py`:
   - Empty calibration store produces 100% identical decisions to `v1`.
   - Unconfirmed record (`confirmations=1, pinned=False`) is **ignored** by retrieval (consensus guardrail works).
   - Confirmed (`confirmations >= 2`) or `pinned=True` record is retrieved with `sim >= 0.28`, formats within `<= 120` tokens, and flips a high-similarity (`>= 0.72`) local fallback decision cleanly.
   - Toggling `active=False` or deleting a record immediately restores `v1` static behavior (instant rollback).
   - `export_ci_router_tests()` emits valid Python `ROUTER_GATE_TESTS` syntax.
5. `server.py` smoke test confirms `GET /v1`, `GET /v2`, `GET /api/calibration`, `POST /api/calibration`, `GET /api/calibration/sync`, and `POST /api/calibration/reset` all return HTTP `200`.
6. GitHub-hosted persistence unit tests verify JSONL union-merge deduplication (preserving highest `confirmations` and `pinned` flags) and mock `409 Conflict` retry handling on concurrent GitHub Contents API `PUT` writes.

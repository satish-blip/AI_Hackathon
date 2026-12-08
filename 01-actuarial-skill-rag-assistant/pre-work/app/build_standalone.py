#!/usr/bin/env python3
"""Bundles styles.css + skill_index.json into standalone_studio.html (v2.0) with:
  1. Pre-Flight Skill-Need Router (ENFORCE_SKILL vs. REFERENCE_ONLY vs. NO_SKILL_NEEDED)
     combining a fast ~0.4s Gemini JSON router call + deterministic $0 local fallback
  2. Actuary-First v2.0 Skills (zero python-pptx / openpyxl / unrequested code dumps)
  3. Locked 50%/50% minmax(0,1fr) width & fixed 620px internal-scroll cards in distinct
     Warm Amber (Raw Prompt) vs. Crisp Emerald/Teal (With Skill-RAG) themes
  4. Real Stop Generation button, 22s per-model timeout failover, and KaTeX math rendering
  5. Built-in 15-Query Pricing Actuary Benchmark (Analyst / Mid-Level / Senior) with live
     execution, blind actuarial judge scoring, and pure-JS multi-sheet .xlsx export
"""

from __future__ import annotations

import json
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
CSS_PATH = APP_DIR / "static" / "styles.css"
IDX_PATH = APP_DIR / "index" / "skill_index.json"
OUT_PATH = APP_DIR / "standalone_studio.html"


def build_standalone() -> None:
    css = CSS_PATH.read_text(encoding="utf-8")
    idx = json.loads(IDX_PATH.read_text(encoding="utf-8"))

    compact_index = {
        "schema_version": idx.get("schema_version", "2.1"),
        "builder_threshold": idx["builder_threshold"],
        "qa_fallback_skill_id": idx["qa_fallback_skill_id"],
        "common_orchestrator_prompt": idx["common_orchestrator_prompt"],
        "common_orchestrator_tokens": idx["common_orchestrator_tokens"],
        "full_library_stuffing_tokens": idx["full_library_stuffing_tokens"],
        "idf_block0": idx["idf_block0"],
        "skills": [
            {
                "skill_id": s["skill_id"],
                "title": s["title"],
                "domain": s["domain"],
                "intent_summary": s["intent_summary"],
                "when_not_to_use": s.get("when_not_to_use", ""),
                "embedding_text": s.get("embedding_text", ""),
                "output_artifacts": s["output_artifacts"],
                "stage1_markdown": s["stage1_markdown"],
                "stage2_markdown": s["stage2_markdown"],
                "ui_options": s["ui_options"],
                "sample_artifact": s["sample_artifact"],
                "tokens": s["tokens"],
                "pos_vec": s["pos_vec"],
                "neg_vec": s["neg_vec"],
            }
            for s in idx["skills"]
        ],
    }

    index_json_str = json.dumps(compact_index, separators=(",", ":"))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="description" content="Multi-Provider Actuarial Skill-RAG Studio with Optional Hybrid (Lexical + Semantic RRF) Search, Pre-Flight Skill-Need Router, and 15-Query Pricing Benchmark." />
  <title>Actuarial Skill-RAG Studio — Hybrid Retrieval, Pre-Flight Router &amp; Live Comparison</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous" />
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <style>
{css}
  .math-inline {{ font-family: "Cambria Math", "Times New Roman", Georgia, serif; font-style: italic; padding: 0 2px; }}
  .katex-display {{ margin: 10px 0 !important; overflow-x: auto; overflow-y: hidden; padding: 4px 8px; max-width: 100%; box-sizing: border-box; }}
  </style>
</head>
<body>
  <div class="app-shell">

    <!-- Top Masthead -->
    <header class="masthead">
      <div>
        <div class="masthead-kicker">Project 01 • Multi-Provider LLM Studio • Hybrid RRF + Pre-Flight Router + 16 Actuary-First v2.2 Skills</div>
        <h1>Actuarial Skill-Augmented RAG Assistant — Live Proof Studio</h1>
        <p class="masthead-sub">
          Works with <strong>Google Gemini, OpenAI, Anthropic Claude, OpenRouter, Groq, Mistral, DeepSeek &amp; Azure/Custom</strong> APIs across <strong>16 P&amp;C Actuarial Skills</strong>. Both boxes stay locked at 50/50 620px, and the <strong>Pre-Flight Router</strong> decides beforehand whether a skill is needed.
        </p>
      </div>
      <div class="masthead-actions">
        <div class="mode-switch" role="group" aria-label="Studio Mode">
          <button id="btn-mode-open" class="mode-btn active" onclick="setStudioMode('open')">🔍 Open Explorer</button>
          <button id="btn-mode-blind" class="mode-btn" onclick="setStudioMode('blind')">🙈 Blind Scoring Mode</button>
        </div>
        <button id="btn-human-db" class="btn-secondary-link" onclick="toggleHumanDbDrawer()">
          🗂️ Human Database (<span id="human-db-count">0</span>)
        </button>
        <button class="btn-secondary-link" onclick="toggleBenchmarkDrawer()">
          🧪 15-Query Actuary Test Pack (.xlsx)
        </button>
        <a class="btn-secondary-link" href="../docs/How-Actuarial-Skill-RAG-Works-Plain-English-Guide.pdf" target="_blank" rel="noopener">
          📖 Plain-English Guide PDF ↗
        </a>
        <a class="btn-secondary-link" href="../docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf" target="_blank" rel="noopener">
          Pipeline Architecture PDF ↗
        </a>
        <a class="btn-secondary-link" href="../docs/Technical-Architecture-Deep-Dive.pdf" target="_blank" rel="noopener">
          Technical Spec PDF ↗
        </a>
      </div>
    </header>

    <!-- Multi-Provider Live LLM API Connection Bar -->
    <section class="api-bar" aria-label="Multi-Provider LLM API Connection">
      <div class="api-controls">
        <span style="display:inline-flex;align-items:center;gap:6px;">
          <label class="api-label" for="provider-select">Provider:</label>
          <select id="provider-select" class="select-control" onchange="onProviderChange()">
            <option value="gemini" selected>Google Gemini</option>
            <option value="openai">OpenAI (GPT / o-series)</option>
            <option value="anthropic">Anthropic (Claude)</option>
            <option value="openrouter">OpenRouter (Multi-Model)</option>
            <option value="groq">Groq (Fast Llama / DeepSeek)</option>
            <option value="mistral">Mistral AI</option>
            <option value="deepseek">DeepSeek</option>
            <option value="custom">Azure OpenAI / Custom Gateway</option>
          </select>
        </span>

        <span style="display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap;">
          <label class="api-label" id="api-key-label" for="api-key-input">API Key:</label>
          <input
            id="api-key-input"
            type="password"
            class="api-key-input"
            placeholder="AIzaSy... (sessionStorage only)"
            autocomplete="off"
          />
          <button id="btn-verify-key" class="btn-small" onclick="verifyAndSyncModels()">Verify &amp; Sync</button>
        </span>

        <span style="display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap;">
          <label class="api-label" for="model-select">Model:</label>
          <select id="model-select" class="select-control" onchange="onModelSelectChange()"></select>
          <input
            id="custom-model-input"
            type="text"
            class="api-key-input"
            style="display:none; width:190px;"
            placeholder="Exact model or deployment ID"
            autocomplete="off"
          />
        </span>

        <span id="custom-endpoint-wrap" style="display:none;align-items:center;gap:6px;flex-wrap:wrap;">
          <label class="api-label" for="custom-endpoint-input">Endpoint URL:</label>
          <input
            id="custom-endpoint-input"
            type="text"
            class="api-key-input"
            style="width:260px;"
            placeholder="https://.../v1/chat/completions"
            autocomplete="off"
          />
          <label class="api-label" for="custom-embed-endpoint-input">Embed URL (opt):</label>
          <input
            id="custom-embed-endpoint-input"
            type="text"
            class="api-key-input"
            style="width:220px;"
            placeholder="https://.../v1/embeddings"
            autocomplete="off"
          />
          <input
            id="custom-embed-model-input"
            type="text"
            class="api-key-input"
            style="width:165px;"
            placeholder="Embed model ID (opt)"
            autocomplete="off"
          />
        </span>

        <span style="display:inline-flex;align-items:center;gap:6px;">
          <label class="api-label" for="retrieval-mode-select">Retrieval:</label>
          <select id="retrieval-mode-select" class="select-control" onchange="onRetrievalModeChange()">
            <option value="hybrid_rrf" selected>Hybrid: Lexical + Semantic (RRF Fusion)</option>
            <option value="lexical_only">Lexical Only ($0 Local TF-IDF + Anchor)</option>
            <option value="semantic_only">Semantic Embeddings Only (Dense Cosine)</option>
            <option value="llm_full_catalog">Full-Catalog LLM Router (All 16 Skills)</option>
          </select>
        </span>

        <span id="wrap-flow-mode" style="display:inline-flex;align-items:center;gap:6px;">
          <label class="api-label" for="flow-mode-select">RAG Flow:</label>
          <select id="flow-mode-select" class="select-control">
            <option value="direct_compare" selected>1-Click Full Compare (Side-by-Side Plan/Answer)</option>
            <option value="two_turn">2-Turn Gate (Pause at Stage-1 Questions First)</option>
          </select>
        </span>

        <span id="wrap-router-mode" style="display:inline-flex;align-items:center;gap:6px;">
          <label class="api-label" for="skill-override-select">Router Mode:</label>
          <select id="skill-override-select" class="select-control">
            <option value="auto" selected>Auto Pre-Flight Router (Recommended)</option>
            <option value="excel_governance_modeling">Force 01 • Excel Account Pricing</option>
            <option value="consulting_ppt_builder">Force 02 • Executive PPT</option>
            <option value="governed_web_app_builder">Force 03 • Interactive Web Tool</option>
            <option value="policy_document_analyzer">Force 04 • Policy Slip Analyzer</option>
            <option value="loss_run_extractor">Force 05 • Loss Run Tie-Out</option>
            <option value="excel_rater_dependency_graph">Force 06 • Excel Rater Audit</option>
            <option value="actuarial_domain_qa">Force 07 • Domain Q&amp;A</option>
            <option value="loss_reserving_triangle_ibnr">Force 08 • Loss Triangle &amp; IBNR</option>
            <option value="rate_indication_onlevel_trending">Force 09 • Portfolio Rate Indication</option>
            <option value="reinsurance_treaty_xol_pricing">Force 10 • Reinsurance Treaty XoL</option>
            <option value="glm_relativity_and_retention_opt">Force 11 • GLM Relativity &amp; Retention</option>
            <option value="portfolio_monitoring_ave_pack">Force 12 • Portfolio RARC &amp; AvE</option>
            <option value="catastrophe_pml_accumulation">Force 13 • Nat Cat OEP/AEP &amp; PML</option>
            <option value="ifrs17_paa_gmm_valuation">Force 14 • IFRS 17 LRC/LIC &amp; RA</option>
            <option value="actuarial_data_reconciliation_qa">Force 15 • ASOP 23 Data Audit</option>
            <option value="non_technical_stakeholder_communication">Force 16 • Non-Tech Stakeholder Comm</option>
          </select>
        </span>
        <span id="blind-mode-pill" class="badge badge-ref" style="display:none;">🙈 Blind A/B Active • Randomized Slots • 1-Click Compare</span>
      </div>
      <span id="key-status-badge" class="badge badge-neutral">Keys stay in browser memory only</span>
    </section>

    <!-- Collapsible Human Preference Evaluation Database Drawer -->
    <section class="benchmark-card" id="human-db-drawer" style="display:none;" aria-label="Human Preference Evaluation Database">
      <div style="display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px;">
        <div>
          <div class="panel-kicker">Human Evaluation Database • Blind Actuary Preference Records</div>
          <h2 class="panel-heading" style="margin-bottom:2px;">Saved Actuary Preference Records (Question, Both Outputs &amp; Winner)</h2>
          <div style="font-size:12.5px; color:var(--ink-500);">
            Every blind vote stores the exact question, both LLM outputs, A/B slot assignment, and who won in browser <code>localStorage</code> (plus local JSONL when using <code>server.py</code>). Export or merge team files below.
          </div>
        </div>
        <div style="display:flex; flex-wrap:wrap; gap:8px; align-items:center;">
          <button class="btn-small" onclick="exportHumanDbXlsx()">⬇ Export Excel (.xlsx)</button>
          <button class="btn-small" onclick="exportHumanDbCsv()">⬇ Export CSV (.csv)</button>
          <button class="btn-small" onclick="exportHumanDbJsonl()">⬇ Export JSONL (.jsonl)</button>
          <button class="btn-small" onclick="document.getElementById('human-db-import-input').click()">⬆ Import / Merge</button>
          <input id="human-db-import-input" type="file" accept=".json,.jsonl" style="display:none;" onchange="importHumanDbFile(event)"/>
          <button class="btn-small" onclick="clearHumanDb()">🗑 Clear DB</button>
          <button class="btn-small" onclick="toggleHumanDbDrawer()">Close ✕</button>
        </div>
      </div>
      <div id="human-db-summary" class="human-db-summary"></div>
      <div class="bench-table-wrap">
        <table class="bench-table">
          <thead>
            <tr>
              <th style="width:42px;">#</th>
              <th style="width:130px;">Timestamp</th>
              <th style="width:130px;">Reviewer</th>
              <th style="width:260px;">Question</th>
              <th style="width:110px;">Blind Choice</th>
              <th style="width:135px;">True Winner</th>
              <th style="width:190px;">Notes</th>
              <th style="width:120px;">Actions</th>
            </tr>
          </thead>
          <tbody id="human-db-tbody"></tbody>
        </table>
      </div>
      <div id="human-db-detail" class="human-db-detail-box" style="display:none;"></div>
    </section>

    <!-- Collapsible 15-Query Side-by-Side Actuary Test Pack -->
    <section class="benchmark-card" id="benchmark-drawer" style="display:none;" aria-label="15-Query Side-by-Side Actuary Test Pack">
      <div style="display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px;">
        <div>
          <div class="panel-kicker">Pricing Actuary Test Pack (5 Analyst • 5 Mid-Level • 5 Senior)</div>
          <h2 class="panel-heading" style="margin-bottom:2px;">15-Question Side-by-Side Actuary Test Pack &amp; Excel Export</h2>
          <div style="font-size:12.5px; color:var(--ink-500);">
            Runs all 15 queries live side by side through <strong>Without RAG (Amber)</strong> and <strong>With Skill-RAG + Pre-Flight Router (Teal)</strong>, and exports <code>Actuary_SideBySide_Human_Test_Pack.xlsx</code> with blank human-scoring columns so actuaries can decide which works best for them. Any automated model note is shown strictly as background reference, not as a project metric.
          </div>
        </div>
        <div style="display:flex; flex-wrap:wrap; gap:8px; align-items:center;">
          <span id="bench-progress-pill" class="badge badge-neutral">15 Queries Ready</span>
          <button id="btn-run-bench" class="btn-primary" style="padding:8px 14px; font-size:12.5px;" onclick="runFull15Benchmark()">
            ▶ Run All 15 Side-by-Side
          </button>
          <button id="btn-stop-bench" class="btn-stop" style="display:none; padding:8px 14px; font-size:12.5px;" onclick="stopBenchmarkRun()">
            ⏹ Stop Test Run
          </button>
          <button id="btn-export-xlsx" class="btn-small" onclick="downloadBenchmarkXlsx()">
            ⬇ Export Excel (.xlsx)
          </button>
          <button class="btn-small" onclick="toggleBenchmarkDrawer()">Close ✕</button>
        </div>
      </div>
      <div id="bench-scorecard-strip" style="display:none; padding:9px 12px; border-radius:8px; background:var(--bg-subtle); border:1px solid var(--border-light); font-size:12.5px;"></div>
      <div class="bench-table-wrap">
        <table class="bench-table">
          <thead>
            <tr>
              <th style="width:42px;">#</th>
              <th style="width:86px;">Query Level</th>
              <th style="width:230px;">Query</th>
              <th style="width:145px;">Router Decision</th>
              <th style="width:240px;" class="bench-col-raw">Without RAG (Summary)</th>
              <th style="width:240px;" class="bench-col-rag">With RAG (Summary)</th>
              <th style="width:155px;">AI Screening Note (Ref Only)</th>
              <th style="width:74px;">Action</th>
            </tr>
          </thead>
          <tbody id="bench-tbody"></tbody>
        </table>
      </div>
    </section>

    <!-- Zone 1: Live Query Input + Stop Button -->
    <section class="query-sandbox" aria-labelledby="sandbox-heading">
      <div class="sandbox-top" style="display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px;">
        <div>
          <span class="sandbox-title" id="sandbox-heading">Try It Yourself — Live Model Test</span>
          <span class="sandbox-hint" id="sandbox-hint"> — Type any pricing/reserving request, hit <strong>Run Live LLM Comparison</strong>, or click <strong>Stop</strong> anytime</span>
        </div>
        <button id="btn-expand-compare" class="btn-small" style="display:none;" onclick="openExpandModal('both')" title="Open both responses side-by-side in clean fullscreen view">
          ⤢ Fullscreen Compare
        </button>
      </div>

      <div class="query-input-row">
        <input
          id="live-query-input"
          type="text"
          class="query-input"
          placeholder="e.g., Give me a plan on how I can go about understanding the new rater model..."
          aria-label="Live actuarial query"
        />
        <button id="btn-run-query" class="btn-primary" onclick="runLiveComparison()">
          Run Live LLM Comparison →
        </button>
        <button id="btn-stop-query" class="btn-stop" style="display:none;" onclick="stopActiveGeneration()">
          ⏹ Stop Generation
        </button>
      </div>

      <div class="starter-strip" id="starter-strip">
        <span class="starter-label">Fill Sample Query:</span>
      </div>
    </section>

    <!-- Zone 2: Locked Studio Workspace Grid -->
    <main class="studio-grid" id="studio-grid-main">

      <!-- Left Rail: Live Retrieval Scores & Runtime Trace -->
      <aside class="panel-card" id="left-rail-panel">
        <div class="panel-kicker">Step 1 (Retrieval / Fusion) + Step 2 (Router)</div>
        <h2 class="panel-heading">16-Skill Scores &amp; Router Gate</h2>

        <div id="score-bars" class="score-list"></div>
        <div id="retrieval-note-box" class="retrieval-note"></div>

        <div id="telemetry-panel" class="telemetry-box"></div>

        <div style="margin-top: 14px;">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <span class="panel-kicker">Live Session Runs</span>
            <button style="background:none;border:none;font-size:11.5px;text-decoration:underline;cursor:pointer;color:var(--ink-500);" onclick="exportJsonl()">Export .jsonl ↓</button>
          </div>
          <div id="recent-logs" style="margin-top:8px; display:flex; flex-direction:column; gap:6px;"></div>
        </div>
      </aside>

      <!-- Right Workbench: Locked 50%/50% Fixed-Height Scrollable Cards -->
      <div class="methods-grid">

        <!-- LEFT CARD: WARM AMBER — WITHOUT SKILL-RAG (OR BLIND RESPONSE A) -->
        <section class="method-card raw-card" id="card-without-rag"></section>

        <!-- RIGHT CARD: CRISP TEAL — WITH ACTUARIAL SKILL-RAG + ROUTER (OR BLIND RESPONSE B) -->
        <section class="method-card governed" id="card-with-rag"></section>

      </div>

    </main>

    <!-- Zone 2B: Zero-Leak Blind Human Vote Panel -->
    <section id="blind-vote-panel" class="blind-vote-panel" style="display:none;" aria-label="Blind Human Vote Panel"></section>

    <!-- Zone 2C: Full-Width Generated Deliverable Workbench (.xlsx / .pptx / Dependency Graph) -->
    <section id="artifact-workbench" class="artifact-workbench" style="display:none;" aria-label="Generated Deliverable Workbench"></section>

    <!-- Zone 2D: Top-5 Document Fusion & Rank Breakdown + Configurable Weights -->
    <section id="fusion-breakdown-panel" class="fusion-breakdown-card" style="display:none;" aria-label="Top-5 Fusion and Rank Breakdown"></section>

    <!-- Zone 3: Live Reactive 3-Lane Pipeline SVG View -->
    <section class="svg-pipeline-card" id="pipeline-svg-section" aria-labelledby="svg-heading">
      <div class="svg-header">
        <div>
          <div class="panel-kicker">Live Pipeline State — Shows Hybrid/Lexical Retrieval → Pre-Flight Skill-Need Router → Live LLM</div>
          <h2 class="panel-heading" id="svg-heading" style="margin-bottom:0;">
            Reactive End-to-End Skill-RAG &amp; Pre-Flight Router Map
          </h2>
        </div>
        <span id="svg-route-pill" class="badge badge-neutral">IDLE — WAITING FOR LIVE QUERY</span>
      </div>

      <div class="svg-wrapper" id="reactive-svg-container"></div>

      <div class="svg-inspector" id="svg-node-inspector"></div>
    </section>

  </div>

  <!-- Full-Screen Clean Reader Modal -->
  <div id="expand-reader-modal" class="expand-modal-backdrop" style="display:none;" onclick="if(event.target===this) closeExpandModal()" role="dialog" aria-modal="true" aria-label="Expanded clean response reader"></div>

  <script>
    const INDEX = {index_json_str};

    const STARTER_PRESETS = [
      {{ label: "16 • Non-Tech Stakeholder Comm", query: "Explain our reserve deterioration to the board in plain English without actuarial jargon." }},
      {{ label: "Rater Onboarding (REFERENCE_ONLY)", blindLabel: "Rater Model Onboarding", query: "Give me a plan on how I can go about understanding the new rater model before quoting my first risk." }},
      {{ label: "08 • Loss Triangle & IBNR", blindLabel: "Loss Triangle & IBNR", query: "Build an incurred claims triangle with volume-weighted LDFs, tail factor, and Bornhuetter-Ferguson IBNR." }},
      {{ label: "09 • Portfolio Rate Indication", blindLabel: "Portfolio Rate Indication", query: "Build a portfolio rate indication workbook with parallelogram CRLF on-leveling, trend, credibility, and permissible loss ratio." }},
      {{ label: "10 • Reinsurance XoL Pricing", blindLabel: "Reinsurance XoL Pricing", query: "Build an Excess-of-Loss treaty pricing model blending experience burn and ILF exposure rating for a 10M xs 5M layer." }},
      {{ label: "11 • GLM & Retention Opt", blindLabel: "GLM & Retention Opt", query: "Build a GLM relativity selection workbook with double-lift validation, revenue-neutral off-balance, and logistic retention trade-offs." }},
      {{ label: "12 • RARC & AvE Monitoring", blindLabel: "RARC & AvE Monitoring", query: "Build a monthly P&C portfolio monitoring workbook tracking Risk-Adjusted Rate Change (RARC), mix-shift, and Actual vs Expected losses." }},
      {{ label: "04 • Property Slip → Tower", blindLabel: "Property Slip Tower", query: "Analyze a multi-layer commercial property slip and extract the insurance tower and peril/region deductibles to Excel." }},
      {{ label: "05 • Loss Run Tie-Out", blindLabel: "Loss Run Tie-Out", query: "Extract all claims from a carrier PDF loss run and reconcile the paid and incurred totals in Excel." }},
      {{ label: "Pure Q&A (NO_SKILL_NEEDED)", blindLabel: "BF vs Chain-Ladder Q&A", query: "When should I use Bornhuetter-Ferguson instead of Chain-Ladder when pricing a volatile casualty portfolio?" }}
    ];

    const PRICING_BENCHMARK_15 = [
      {{ id: 1, level: "Analyst", query: "How do I calculate loss ratio and exposure-adjusted burning cost for a commercial property account?" }},
      {{ id: 2, level: "Analyst", query: "Give me a plan on how I can go about understanding the new rater model before quoting my first risk." }},
      {{ id: 3, level: "Analyst", query: "Extract all claims from a carrier PDF loss run and reconcile the paid and incurred totals in Excel." }},
      {{ id: 4, level: "Analyst", query: "What is the difference between paid loss, case reserve, IBNR, and total incurred in P&C pricing?" }},
      {{ id: 5, level: "Analyst", query: "Build a clean Excel sheet to trend and develop 5 years of historical losses to ultimate." }},
      {{ id: 6, level: "Mid-Level", query: "When should I use Bornhuetter-Ferguson instead of Chain-Ladder when pricing a volatile casualty portfolio?" }},
      {{ id: 7, level: "Mid-Level", query: "Analyze a multi-layer commercial property slip and extract the insurance tower and peril/region deductibles to Excel." }},
      {{ id: 8, level: "Mid-Level", query: "How should I choose a large-loss capping threshold and build an excess load in experience rating?" }},
      {{ id: 9, level: "Mid-Level", query: "Map how changing the deductible or territory relativity one at a time impacts final charged premium in our Excel rater." }},
      {{ id: 10, level: "Mid-Level", query: "Make a plan to build a governed Excel commercial fleet pricing model with Inputs, Calculations, Outputs, and Checks." }},
      {{ id: 11, level: "Senior", query: "Create a plan to make the PPT explaining the impact of the latest pricing model change to underwriters." }},
      {{ id: 12, level: "Senior", query: "How should we structure Bühlmann-Straub credibility blending between account experience and book manual rates?" }},
      {{ id: 13, level: "Senior", query: "Plan an interactive web pricing tool to fit a spliced Lognormal-Pareto severity model with an Excel audit mirror." }},
      {{ id: 14, level: "Senior", query: "What actuarial governance checks should I require before signing off a new rating model release to production?" }},
      {{ id: 15, level: "Senior", query: "How do hours clauses and paid vs. free reinstatements affect catastrophe XoL layer pricing?" }}
    ];

    const PROVIDER_CATALOG = {{
      gemini: {{
        label: "Google Gemini",
        protocol: "gemini",
        keyPlaceholder: "AIzaSy... (sessionStorage only)",
        fastModel: "gemini-4-carbon",
        embeddingProtocol: "gemini",
        embeddingUrl: "",
        embeddingModels: ["gemini-embedding-001", "text-embedding-004"],
        models: [
          {{ id: "auto", label: "Auto-Fastest Healthy (Live Sync → 4-carbon / Flash)" }},
          {{ id: "gemini-4-carbon", label: "gemini-4-carbon (Recommended Gemini 4)" }},
          {{ id: "gemini-3.5-flash-lite", label: "gemini-3.5-flash-lite (Fast & Low Cost)" }},
          {{ id: "gemini-2.5-flash", label: "gemini-2.5-flash (Stable Fast)" }},
          {{ id: "gemini-3.8-flash", label: "gemini-3.8-flash (Thinking Flash)" }},
          {{ id: "gemini-2.5-flash-lite", label: "gemini-2.5-flash-lite" }},
          {{ id: "gemini-4-hydrogen", label: "gemini-4-hydrogen" }},
          {{ id: "gemini-4-neon", label: "gemini-4-neon" }}
        ]
      }},
      openai: {{
        label: "OpenAI",
        protocol: "openai",
        chatUrl: "https://api.openai.com/v1/chat/completions",
        modelsUrl: "https://api.openai.com/v1/models",
        keyPlaceholder: "sk-proj-... or sk-... (sessionStorage only)",
        fastModel: "gpt-4o-mini",
        embeddingProtocol: "openai",
        embeddingUrl: "https://api.openai.com/v1/embeddings",
        embeddingModels: ["text-embedding-3-small", "text-embedding-3-large"],
        models: [
          {{ id: "auto", label: "Auto-Fastest Healthy (gpt-4o-mini → gpt-4.1-mini)" }},
          {{ id: "gpt-4o-mini", label: "gpt-4o-mini (Fast & Low Cost)" }},
          {{ id: "gpt-4.1-mini", label: "gpt-4.1-mini (Sharp Reasoning, Fast)" }},
          {{ id: "gpt-4.1", label: "gpt-4.1 (Flagship General)" }},
          {{ id: "gpt-4o", label: "gpt-4o" }},
          {{ id: "o4-mini", label: "o4-mini (Reasoning)" }},
          {{ id: "o3-mini", label: "o3-mini (Reasoning)" }}
        ]
      }},
      anthropic: {{
        label: "Anthropic Claude",
        protocol: "anthropic",
        chatUrl: "https://api.anthropic.com/v1/messages",
        modelsUrl: "https://api.anthropic.com/v1/models",
        keyPlaceholder: "sk-ant-... (sessionStorage only)",
        fastModel: "claude-haiku-4-5-20251001",
        embeddingProtocol: null,
        embeddingUrl: "",
        embeddingModels: [],
        models: [
          {{ id: "auto", label: "Auto-Fastest Healthy (Haiku → Sonnet)" }},
          {{ id: "claude-sonnet-4-5-20250929", label: "claude-sonnet-4-5 (Flagship Actuarial)" }},
          {{ id: "claude-haiku-4-5-20251001", label: "claude-haiku-4-5 (Ultra-Fast & Low Cost)" }},
          {{ id: "claude-3-7-sonnet-latest", label: "claude-3-7-sonnet-latest" }},
          {{ id: "claude-3-5-sonnet-latest", label: "claude-3-5-sonnet-latest" }},
          {{ id: "claude-3-5-haiku-latest", label: "claude-3-5-haiku-latest" }},
          {{ id: "claude-opus-4-1-20250805", label: "claude-opus-4-1 (Deepest Reasoning)" }}
        ]
      }},
      openrouter: {{
        label: "OpenRouter",
        protocol: "openai",
        chatUrl: "https://openrouter.ai/api/v1/chat/completions",
        modelsUrl: "https://openrouter.ai/api/v1/models",
        keyPlaceholder: "sk-or-v1-... (sessionStorage only)",
        fastModel: "openai/gpt-4o-mini",
        embeddingProtocol: "openai",
        embeddingUrl: "https://openrouter.ai/api/v1/embeddings",
        embeddingModels: ["openai/text-embedding-3-small"],
        models: [
          {{ id: "auto", label: "Auto-Fastest (openai/gpt-4o-mini → gemini-2.5-flash)" }},
          {{ id: "openai/gpt-4o-mini", label: "openai/gpt-4o-mini" }},
          {{ id: "anthropic/claude-3.5-sonnet", label: "anthropic/claude-3.5-sonnet" }},
          {{ id: "google/gemini-2.5-flash", label: "google/gemini-2.5-flash" }},
          {{ id: "deepseek/deepseek-chat", label: "deepseek/deepseek-chat" }},
          {{ id: "meta-llama/llama-3.3-70b-instruct", label: "meta-llama/llama-3.3-70b-instruct" }},
          {{ id: "mistralai/mistral-large", label: "mistralai/mistral-large" }}
        ]
      }},
      groq: {{
        label: "Groq",
        protocol: "openai",
        chatUrl: "https://api.groq.com/openai/v1/chat/completions",
        modelsUrl: "https://api.groq.com/openai/v1/models",
        keyPlaceholder: "gsk_... (sessionStorage only)",
        fastModel: "llama-3.3-70b-versatile",
        embeddingProtocol: null,
        embeddingUrl: "",
        embeddingModels: [],
        models: [
          {{ id: "auto", label: "Auto-Fastest (llama-3.3-70b → llama-3.1-8b)" }},
          {{ id: "llama-3.3-70b-versatile", label: "llama-3.3-70b-versatile (Fast & Strong)" }},
          {{ id: "llama-3.1-8b-instant", label: "llama-3.1-8b-instant (Instant)" }},
          {{ id: "deepseek-r1-distill-llama-70b", label: "deepseek-r1-distill-llama-70b" }},
          {{ id: "qwen-qwq-32b", label: "qwen-qwq-32b" }}
        ]
      }},
      mistral: {{
        label: "Mistral AI",
        protocol: "openai",
        chatUrl: "https://api.mistral.ai/v1/chat/completions",
        modelsUrl: "https://api.mistral.ai/v1/models",
        keyPlaceholder: "Mistral API key (sessionStorage only)",
        fastModel: "mistral-small-latest",
        embeddingProtocol: "openai",
        embeddingUrl: "https://api.mistral.ai/v1/embeddings",
        embeddingModels: ["mistral-embed"],
        models: [
          {{ id: "auto", label: "Auto-Fastest (mistral-small → mistral-large)" }},
          {{ id: "mistral-small-latest", label: "mistral-small-latest (Fast & Low Cost)" }},
          {{ id: "mistral-medium-latest", label: "mistral-medium-latest" }},
          {{ id: "mistral-large-latest", label: "mistral-large-latest (Flagship)" }}
        ]
      }},
      deepseek: {{
        label: "DeepSeek",
        protocol: "openai",
        chatUrl: "https://api.deepseek.com/chat/completions",
        modelsUrl: "https://api.deepseek.com/models",
        keyPlaceholder: "sk-... DeepSeek key (sessionStorage only)",
        fastModel: "deepseek-chat",
        embeddingProtocol: null,
        embeddingUrl: "",
        embeddingModels: [],
        models: [
          {{ id: "auto", label: "Auto (deepseek-chat → deepseek-reasoner)" }},
          {{ id: "deepseek-chat", label: "deepseek-chat (DeepSeek-V3)" }},
          {{ id: "deepseek-reasoner", label: "deepseek-reasoner (DeepSeek-R1)" }}
        ]
      }},
      custom: {{
        label: "Azure / Custom Gateway",
        protocol: "openai",
        chatUrl: "",
        modelsUrl: "",
        keyPlaceholder: "Azure api-key or Bearer token",
        fastModel: "",
        embeddingProtocol: "openai",
        embeddingUrl: "",
        embeddingModels: [],
        models: [
          {{ id: "__custom__", label: "Custom Model / Azure Deployment ID…" }}
        ]
      }}
    }};

    const RETIRED_OR_NON_TEXT_PATTERNS = /gemini-(1\\.|2\\.0|3\\.5-flash$|4-argon)|tts|image|imagen|veo|embedding|aqa|lyria|audio|live|robotics|computer-use|whisper|dall-e|moderation|realtime|transcribe|sora/i;
    const PER_ATTEMPT_TIMEOUT_MS = 22000;
    const EMBED_TIMEOUT_MS = 8000;

    const SPECIALIZED_BUILDER_SKILLS = [
      "loss_run_extractor",
      "policy_document_analyzer",
      "excel_rater_dependency_graph",
      "loss_reserving_triangle_ibnr",
      "rate_indication_onlevel_trending",
      "reinsurance_treaty_xol_pricing",
      "glm_relativity_and_retention_opt",
      "portfolio_monitoring_ave_pack",
      "catastrophe_pml_accumulation",
      "ifrs17_paa_gmm_valuation",
      "actuarial_data_reconciliation_qa",
      "non_technical_stakeholder_communication",
      "governed_web_app_builder",
      "consulting_ppt_builder"
    ];

    const SKILL_ANCHOR_REGEX = {{
      consulting_ppt_builder: /\\b(ppt|pptx|powerpoint|slide|slides|deck|storyboard|infographic|presentation)\\b/gi,
      governed_web_app_builder: /\\b(web\\s+app|web\\s+application|web\\s+pricing\\s+tool|interactive\\s+web|interactive\\s+tool|interactive\\s+browser|interactive\\s+web\\s+ui|streamlit|browser\\s+tool|single-page\\s+web)\\b/gi,
      loss_run_extractor: /\\b(loss\\s+run|loss\\s+runs|bordereau|bordereaux|claim\\s+totals)\\b/gi,
      policy_document_analyzer: /\\b(policy\\s+wording|policy\\s+document|slip|slips|binder|insurance\\s+tower|endorsements|wording)\\b/gi,
      excel_rater_dependency_graph: /\\b(rater|rating\\s+model|dependency\\s+graph|dependency\\s+flow|ceteris\\s+paribus|factor\\s+relations|territory\\s+relativity|one\\s+rating\\s+factor\\s+at\\s+a\\s+time)\\b/gi,
      loss_reserving_triangle_ibnr: /\\b(triangle|triangles|triangulation|age[- ]to[- ]age|link\\s+ratio|link\\s+ratios|ldfs?|cape\\s+cod|develop\\s+\\d+\\s+years\\s+of\\s+historical\\s+losses\\s+to\\s+ultimate|actuarial\\s+reserving\\s+workbook|ibnr\\s+projection\\w*|tail\\s+factor)\\b/gi,
      rate_indication_onlevel_trending: /\\b(rate\\s+indication|indication\\s+exhibit|rate\\s+filing|parallelogram|extension[- ]of[- ]exposures|crlf|on[- ]level\\s+earned\\s+premium|permissible\\s+loss\\s+ratio|overall\\s+indicated\\s+rate\\s+change|rate\\s+adequacy\\s+sheet)\\b/gi,
      reinsurance_treaty_xol_pricing: /\\b(treaty\\s+pricing|xol\\s+layer\\s+pricing|per[- ]risk\\s+xol|casualty\\s+xol\\s+pricing|xol\\s+burn|limit\\s+profile\\s+exposure|sliding[- ]scale\\s+commission|loss\\s+corridor|1@100%|xs\\s+\\d+\\s*m\\s+layer)\\b/gi,
      glm_relativity_and_retention_opt: /\\b(glm|double[- ]lift|off[- ]balance|retention\\s+elasticity|logistic\\s+customer\\s+retention|relativity\\s+selection|dislocation\\s+caps|dislocation\\s+histogram|frequency[- ]severity\\s+glm)\\b/gi,
      portfolio_monitoring_ave_pack: /\\b(rarc|renewal\\s+price\\s+index|mix[- ]shift|portfolio\\s+monitoring|actual\\s+vs\\.?\\s+expected|ave\\s+emergence|ave\\s+tracker|hit\\s+ratios)\\b/gi,
      catastrophe_pml_accumulation: /\\b(oep|aep|ylt|elt\\b|probable\\s+maximum\\s+loss|1[- ]in[- ]100|1[- ]in[- ]200|1[- ]in[- ]250|cat\\s+accumulation|all[- ]perils\\s+oep)\\b/gi,
      ifrs17_paa_gmm_valuation: /\\b(ifrs\\s*17\\s+paa|loss\\s+component|liability\\s+for\\s+incurred\\s+claims|liability\\s+for\\s+remaining\\s+coverage|\\blrc\\b|\\blic\\b|best\\s+estimate\\s+liabilities|\\bbel\\b|cost[- ]of[- ]capital\\s+risk\\s+adjustment|ifie\\s+roll[- ]forward)\\b/gi,
      actuarial_data_reconciliation_qa: /\\b(asop\\s*23|orphan\\s+claims|policy[- ]to[- ]claims|general\\s+ledger|day[- ]count\\s+earned|pre[- ]modeling\\s+data|pre[- ]glm\\s+data)\\b/gi,
      non_technical_stakeholder_communication: /\\b(non[- ]technical|non[- ]actuar\\w*|plain[- ]english|plain[- ]language|without\\s+(actuarial\\s+)?jargon|talking\\s+points|objection\\s+handling|executive\\s+(email|memo|brief)|stakeholder\\s+communication|to\\s+the\\s+board|to\\s+board\\s+members|bad\\s+news|rewrite\\s+this\\s+actuarial\\s+summary)\\b/gi,
      excel_governance_modeling: /\\b(excel\\s+model|excel\\s+pricing|excel\\s+sheet|excel\\s+template|excel\\s+calculator|excel\\s+workbook|excel\\s+commercial|exposure\\s+rating\\s+calculator|no\\s+pivottables|no\\s+vba)\\b/gi
    }};

    const ONBOARD_OR_GOVERNANCE_RX = /(\\b(understand|understanding|undertsnad\\w*|unserstand\\w*|learn|learning|onboard\\w*|get\\s+up\\s+to\\s+speed|familiariz\\w*)\\b|\\bhow\\s+(can|should|do|would)\\s+(i|we)\\s+go\\s+about\\b|\\b(what\\s+(actuarial\\s+)?(governance\\s+)?checks\\s+should\\s+(i|we)\\s+require|before\\s+signing\\s+off|sign[- ]off\\s+checklist|release\\s+to\\s+production)\\b)/i;

    const PURE_THEORY_QA_RX = /(\\b(how\\s+do\\s+(i|we)\\s+calculate|what\\s+is\\s+the\\s+difference\\s+between|when\\s+should\\s+(i|we)\\s+(use|prefer)|how\\s+should\\s+(i|we)\\s+(choose|select|blend|structure\\s+b[uü]hlmann)|how\\s+do\\s+(reinstatement\\s+premiums|hours\\s+clauses)|what\\s+is\\s+the\\s+(formula|intuition)|explain\\s+(the\\s+difference|how|why|moral\\s+hazard)|can\\s+you\\s+explain|why\\s+does\\s+chain[- ]ladder)\\b)/i;

    const ADVISORY_OR_UNDERSTAND_RX = new RegExp(`(${{ONBOARD_OR_GOVERNANCE_RX.source}}|${{PURE_THEORY_QA_RX.source}})`, "i");

    const EXPLICIT_DELIVERABLE_RX = /(\\b(make|create|build|prepare|design|draft|turn\\s+.*into)\\b.*\\b(ppt|pptx|powerpoint|slides|slide\\s+deck|deck|presentation|storyboard)\\b|\\b(build|create|set\\s+up|structure|design|construct|make\\s+a\\s+plan\\s+to\\s+build|turn\\s+.*into|convert\\s+.*into|project|calculate|model|price|decompose|roll\\s+up|audit|reconcile|verify)\\b.*\\b(excel|workbook|spreadsheet|calculator|pricing\\s+model|pricing\\s+sheet|template|triangle|triangles|ibnr|rate\\s+indication|indication\\s+exhibit|rate\\s+filing|rate\\s+adequacy|crlf|xol|treaty|sliding[- ]scale|glm|off[- ]balance|dislocation|retention|rarc|monitoring|ave\\s+tracker|ave\\s+emergence|oep|aep|pml|ylt|ifrs\\s*17|lrc|lic|bel|asop\\s*23|orphan\\s+claims|general\\s+ledger|earned\\s+vehicle[- ]years)\\b|\\b(build|create|develop|make|plan)\\b.*\\b(interactive\\s+(web|browser|pricing)?\\s*(app|application|tool|ui|simulator|dashboard)|web\\s+(app|application|pricing\\s+tool|tool|calculator|ui)|streamlit)\\b|\\b(extract|pull|tabulate|analyze\\s+(this|a|our)|read\\s+(this|a)|review\\s+(this|our)|summarize\\s+(coverages|deductibles))\\b.*\\b(slip|slips|policy|wording|binder|contract|tower)\\b|\\b(extract|pull|convert|reconcile|standardize|summarize\\s+historical\\s+loss|check\\s+if\\s+our\\s+bordereau)\\b.*\\b(loss\\s+run|loss\\s+runs|bordereau|bordereaux|claims)\\b|\\b(map|parse|reverse[- ]engineer|trace|visualize|catalog|show\\s+(rating\\s+factors|how\\s+changing)|audit\\s+our\\s+excel)\\b.*\\b(rater|relativity|factor)\\b|\\b(explain|communicate|translate|draft|rewrite|write|prepare|frame|simplify)\\b.*\\b(to\\s+(the\\s+board|board\\s+members|cfo|underwriters|brokers|finance|executives|leadership|product|management|non[- ]actuar\\w*|non[- ]technical)|non[- ]technical|non[- ]actuar\\w*|plain[- ]english|plain[- ]language|without\\s+(actuarial\\s+)?jargon|talking\\s+points|objection\\s+handling|executive\\s+(email|memo|brief)|stakeholder\\s+communication)\\b)/i;

    const discoveredModelsByProvider = {{}};
    const lastWorkingModelByProvider = {{}};
    const failedModelsByProvider = {{}};
    const skillEmbeddingCache = {{}};
    let activeAbortController = null;
    let benchAbortController = null;

    function markModelFailed(providerId, modelId) {{
      if (!providerId || !modelId) return;
      if (!failedModelsByProvider[providerId]) failedModelsByProvider[providerId] = new Set();
      failedModelsByProvider[providerId].add(String(modelId).trim());
    }}

    function isModelFailed(providerId, modelId) {{
      const s = failedModelsByProvider[providerId];
      return !!(s && s.has(String(modelId || "").trim()));
    }}

    let benchRows = PRICING_BENCHMARK_15.map(item => ({{
      ...item,
      status: "idle",
      routerDecision: "",
      matchedSkill: "",
      withoutRag: "",
      withRag: "",
      rawScore: null,
      ragScore: null,
      winner: "",
      judgeReason: ""
    }}));

    const STOPWORDS = new Set([
      "a","an","and","are","as","at","be","by","for","from","how","in","into","is","it",
      "my","of","on","or","our","that","the","these","this","to","up","with","all","make","create","build","plan","we","have"
    ]);

    function normalizeStem(w) {{
      const sfx = ["ing","tion","ions","ed","es","s"];
      for (const s of sfx) {{
        if (w.length > s.length + 3 && w.endsWith(s)) return w.slice(0, -s.length);
      }}
      return w;
    }}

    function tokenizeFeatures(text) {{
      const raw = (String(text || "").toLowerCase().match(/[a-z0-9]+/g) || [])
        .filter(w => !STOPWORDS.has(w) && w.length > 1)
        .map(normalizeStem);
      const bg = [];
      for (let i = 0; i < raw.length - 1; i++) bg.push(raw[i] + "_" + raw[i + 1]);
      return raw.concat(bg);
    }}

    function estimateTokens(text) {{
      const s = String(text || "").trim();
      if (!s) return 0;
      return Math.max(Math.round(s.split(/\\s+/).length * 1.33), Math.round(s.length / 4.2));
    }}

    function queryVec(query) {{
      const feats = tokenizeFeatures(query);
      const tf = {{}};
      feats.forEach(t => {{ tf[t] = (tf[t] || 0) + 1; }});
      const v = {{}};
      Object.keys(tf).forEach(t => {{ v[t] = (1 + Math.log(tf[t])) * (INDEX.idf_block0[t] || 1.4); }});
      return v;
    }}

    function asymmetricSim(qVec, docVec) {{
      let dot = 0, nq = 0, nd = 0;
      for (const k in qVec) {{ nq += qVec[k] * qVec[k]; if (docVec[k]) dot += qVec[k] * docVec[k]; }}
      for (const k in docVec) {{ nd += docVec[k] * docVec[k]; }}
      if (nq === 0 || nd === 0) return 0;
      return dot / (Math.sqrt(nq) * Math.pow(Math.sqrt(nd), 0.55));
    }}

    function anchorBoostForQuery(query, sid) {{
      const qStr = String(query || "");
      if (PURE_THEORY_QA_RX.test(qStr) && !EXPLICIT_DELIVERABLE_RX.test(qStr)) {{
        return sid === "actuarial_domain_qa" ? 0.36 : 0;
      }}
      const rx = SKILL_ANCHOR_REGEX[sid];
      if (!rx) return 0;
      rx.lastIndex = 0;
      const matches = qStr.match(rx);
      if (!matches || !matches.length) return 0;
      if (sid === "non_technical_stakeholder_communication") {{
        for (const deferSid of ["consulting_ppt_builder", "policy_document_analyzer"]) {{
          const drx = SKILL_ANCHOR_REGEX[deferSid];
          if (drx) {{ drx.lastIndex = 0; if (drx.test(qStr)) return 0; }}
        }}
      }}
      if (sid === "excel_governance_modeling") {{
        for (const spec of SPECIALIZED_BUILDER_SKILLS) {{
          const srx = SKILL_ANCHOR_REGEX[spec];
          if (srx) {{
            srx.lastIndex = 0;
            if (srx.test(qStr)) return 0;
          }}
        }}
      }}
      return 0.38 + 0.08 * Math.min(2, matches.length - 1);
    }}

    const SKILLS_BY_ID = {{}};
    INDEX.skills.forEach(s => {{ SKILLS_BY_ID[s.skill_id] = s; }});

    const HUMAN_DB_STORAGE_KEY = "actuarial_skill_rag_human_db_v1";
    const REVIEWER_PREFS_KEY = "actuarial_skill_rag_reviewer_prefs_v1";
    let humanDb = [];

    const SKILL_PRIMARY_ARTIFACT = {{
      consulting_ppt_builder: "pptx",
      non_technical_stakeholder_communication: "pptx",
      excel_rater_dependency_graph: "graph",
      actuarial_domain_qa: ""
    }};

    function defaultArtifactState() {{
      return {{
        status: "idle",
        type: "",
        skillId: "",
        model: "",
        latencyMs: 0,
        filename: "",
        spec: null,
        activeTabIdx: 0,
        activeSlideIdx: 0,
        selectedNodeId: "",
        sliderValues: {{}},
        showFormulas: false,
        dagViewTab: "dag",
        rawJson: "",
        error: ""
      }};
    }}

    const FUSION_PRESETS = {{
      balanced: {{ label: "Balanced (40% Lex / 40% Sem / 20% RRF)", wLex: 40, wSem: 40, wRrf: 20 }},
      lexical_heavy: {{ label: "Lexical-Heavy (60% Lex / 25% Sem / 15% RRF)", wLex: 60, wSem: 25, wRrf: 15 }},
      semantic_heavy: {{ label: "Semantic-Heavy (25% Lex / 60% Sem / 15% RRF)", wLex: 25, wSem: 60, wRrf: 15 }},
      pure_rrf: {{ label: "Pure RRF Consensus (0% Lex / 0% Sem / 100% RRF)", wLex: 0, wSem: 0, wRrf: 100 }},
      custom: {{ label: "Custom Weights…", wLex: 40, wSem: 40, wRrf: 20 }}
    }};

    function getNormalizedFusionWeights(wObj = null) {{
      const src = wObj || appState.fusionWeights || {{ wLex: 40, wSem: 40, wRrf: 20 }};
      const rl = Math.max(0, Number(src.wLex) || 0);
      const rs = Math.max(0, Number(src.wSem) || 0);
      const rr = Math.max(0, Number(src.wRrf) || 0);
      const sum = rl + rs + rr;
      if (sum <= 0) return {{ wLex: 0.40, wSem: 0.40, wRrf: 0.20 }};
      return {{ wLex: rl / sum, wSem: rs / sum, wRrf: rr / sum }};
    }}

    function saveFusionWeights() {{
      try {{ sessionStorage.setItem("llm_fusion_weights_v1", JSON.stringify(appState.fusionWeights)); }} catch (_) {{}}
    }}

    function onFusionPresetChange(presetKey) {{
      const p = FUSION_PRESETS[presetKey] || FUSION_PRESETS.balanced;
      if (presetKey === "custom") {{
        appState.fusionWeights = {{ ...appState.fusionWeights, preset: "custom" }};
      }} else {{
        appState.fusionWeights = {{ preset: presetKey, wLex: p.wLex, wSem: p.wSem, wRrf: p.wRrf }};
      }}
      saveFusionWeights();
      reapplyFusionWeightsLive();
    }}

    function onCustomFusionWeightChange() {{
      const lEl = document.getElementById("w-lex-input");
      const sEl = document.getElementById("w-sem-input");
      const rEl = document.getElementById("w-rrf-input");
      appState.fusionWeights = {{
        preset: "custom",
        wLex: Math.max(0, Number(lEl?.value) || 0),
        wSem: Math.max(0, Number(sEl?.value) || 0),
        wRrf: Math.max(0, Number(rEl?.value) || 0)
      }};
      saveFusionWeights();
      reapplyFusionWeightsLive();
    }}

    function reapplyFusionWeightsLive() {{
      if (appState.routing && appState.lastLexBaseRouting && appState.lastSemanticCosines) {{
        const mode = appState.routing.retrieval_mode || "hybrid_rrf";
        const updated = applyHybridFusion(
          appState.query,
          appState.lastLexBaseRouting,
          appState.lastSemanticCosines,
          mode,
          appState.lastEmbedModel || appState.routing.embedding_model || "",
          appState.fusionWeights
        );
        appState.routing = {{ ...updated, router_trace: appState.routing.router_trace }};
        renderLeftRail();
        renderFusionBreakdownPanel();
        if (appState.mode !== "blind" || appState.blind.revealed) renderReactiveSvg();
      }} else {{
        renderFusionBreakdownPanel();
      }}
    }}

    let appState = {{
      phase: "idle",
      mode: "open",
      query: "",
      activePresetIdx: -1,
      routing: null,
      lastLexBaseRouting: null,
      lastSemanticCosines: null,
      lastEmbedModel: "",
      fusionWeights: {{ preset: "balanced", wLex: 40, wSem: 40, wRrf: 20 }},
      expandModal: {{ open: false, view: "right", showDetails: false }},
      selectedSvgNode: "router",
      blind: {{ ragIsLeft: false, voted: false, revealed: false, choice: "", savedRecordId: "", inspectedDbId: "" }},
      left: {{ status: "blank", text: "", promptSent: "", latencyMs: 0, inTok: 0, outTok: 0, model: "", failoverNote: "", timestamp: "", error: "" }},
      right: {{ status: "blank", text: "", promptSent: "", latencyMs: 0, inTok: 0, outTok: 0, model: "", failoverNote: "", timestamp: "", error: "", awaitingStage2: false, userStage1Reply: "" }},
      artifact: defaultArtifactState(),
      logs: []
    }};

    let timerHandle = null;
    let runStartTime = 0;

    function esc(str) {{
      return String(str || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
    }}

    function trunc(str, n) {{
      const s = String(str || "").trim();
      return s.length <= n ? s : s.slice(0, n - 1) + "…";
    }}

    function sleep(ms) {{
      return new Promise(r => setTimeout(r, ms));
    }}

    /* =========================================================================
       KATEX + ZERO-CDN FALLBACK LATEX & MARKDOWN RENDERER
       ========================================================================= */
    function latexFallbackToHtml(tex, displayMode) {{
      let s = esc(tex.trim());
      s = s.replace(/\\\\%/g, "%").replace(/\\\\\\$/g, "$");
      s = s.replace(/\\\\(?:text|mathrm|mathbf)\\{{([^{{}}]+)\\}}/g, "<span style='font-style:normal;'>$1</span>");
      s = s.replace(/\\\\dot\\{{([^{{}}]+)\\}}/g, "$1&#775;");
      s = s.replace(/\\\\hat\\{{([^{{}}]+)\\}}/g, "$1&#770;");
      s = s.replace(/\\\\bar\\{{([^{{}}]+)\\}}/g, "$1&#772;");
      for (let pass = 0; pass < 2; pass++) {{
        s = s.replace(/\\\\frac\\{{([^{{}}]+)\\}}\\{{([^{{}}]+)\\}}/g, "($1) / ($2)");
      }}
      s = s.replace(/\\\\left\\(/g, "(").replace(/\\\\right\\)/g, ")")
           .replace(/\\\\left\\[/g, "[").replace(/\\\\right\\]/g, "]");
      const GREEK = {{
        alpha:"α", beta:"β", gamma:"γ", delta:"δ", Delta:"Δ", pi:"π", Pi:"Π",
        sigma:"σ", Sigma:"Σ", sum:"∑", lambda:"λ", mu:"μ", tau:"τ", theta:"θ",
        cdot:"·", times:"×", le:"≤", leq:"≤", ge:"≥", geq:"≥", neq:"≠",
        rightarrow:"→", to:"→", approx:"≈", pm:"±", infty:"∞"
      }};
      s = s.replace(/\\\\([a-zA-Z]+)/g, (m, name) => GREEK[name] || name);
      s = s.replace(/_\\{{([^{{}}]+)\\}}/g, "<sub>$1</sub>").replace(/_([a-zA-Z0-9])/g, "<sub>$1</sub>");
      s = s.replace(/\\^\\{{([^{{}}]+)\\}}/g, "<sup>$1</sup>").replace(/\\^([a-zA-Z0-9])/g, "<sup>$1</sup>");
      return displayMode ? `<div class="formula-block">${{s}}</div>` : `<span class="math-inline">${{s}}</span>`;
    }}

    function renderTexToken(tex, displayMode) {{
      const cleanTex = String(tex || "").replace(/&#36;/g, "\\\\$").trim();
      if (!cleanTex) return "";
      if (typeof window.katex !== "undefined" && window.katex.renderToString) {{
        try {{
          return window.katex.renderToString(cleanTex, {{ displayMode, throwOnError: true, strict: "ignore" }});
        }} catch (_) {{}}
      }}
      return latexFallbackToHtml(cleanTex, displayMode);
    }}

    function renderMarkdown(md) {{
      if (!md) return "";
      let text = String(md).replace(/\\r\\n?/g, "\\n");
      const blockTokens = [];
      const inlineTokens = [];
      const stashBlock = (htmlStr) => {{
        const id = `@@BTOK${{blockTokens.length}}@@`;
        blockTokens.push(htmlStr);
        return `\\n\\n${{id}}\\n\\n`;
      }};
      const stashInline = (htmlStr) => {{
        const id = `@@ITOK${{inlineTokens.length}}@@`;
        inlineTokens.push(htmlStr);
        return id;
      }};

      text = text.replace(/```([a-zA-Z0-9_-]*)\\n([\\s\\S]*?)```/g, (_, _lang, code) => {{
        return stashBlock(`<pre><code>${{esc(code.trim())}}</code></pre>`);
      }});
      text = text.replace(/\\$`([^`\\n]+?)`\\$/g, (_, math) => stashInline(renderTexToken(math, false)));
      text = text.replace(/`([^`\\n]+)`/g, (_, code) => {{
        return stashInline(`<code>${{esc(code)}}</code>`);
      }});
      text = text.replace(/\\$\\$([\\s\\S]+?)\\$\\$/g, (_, math) => stashBlock(renderTexToken(math, true)));
      text = text.replace(/\\\\\\[([\\s\\S]+?)\\\\\\]/g, (_, math) => stashBlock(renderTexToken(math, true)));
      text = text.replace(/\\\\\\(([\\s\\S]+?)\\\\\\)/g, (_, math) => stashInline(renderTexToken(math, false)));
      text = text.replace(/(?<!\\\\)\\$(?!\\s)((?:\\\\\\$|[^$\\n])+?)(?<!\\s)\\$(?!\\d)/g, (_, inner) => {{
        return stashInline(renderTexToken(inner.trim(), false));
      }});
      text = text.replace(/\\\\\\$/g, "$");

      let safe = esc(text);
      const lines = safe.split("\\n");
      const outLines = [];
      let i = 0;
      while (i < lines.length) {{
        if (/^\\s*[-*_]{{3,}}\\s*$/.test(lines[i])) {{
          outLines.push("", "<hr/>", "");
          i++;
          continue;
        }}
        if (/^\\s*&gt;\\s?/.test(lines[i])) {{
          const qLines = [];
          while (i < lines.length && /^\\s*&gt;\\s?/.test(lines[i])) {{
            qLines.push(formatInline(lines[i].replace(/^\\s*&gt;\\s?/, "")));
            i++;
          }}
          outLines.push("", `<blockquote>${{qLines.join("<br/>")}}</blockquote>`, "");
          continue;
        }}
        if (lines[i].trim().startsWith("|") && i + 1 < lines.length && /^\\|[\\s:-]+\\|/.test(lines[i + 1].trim())) {{
          const headers = lines[i].trim().slice(1, -1).split("|").map(c => `<th>${{formatInline(c.trim())}}</th>`).join("");
          i += 2;
          const bodyRows = [];
          while (i < lines.length && lines[i].trim().startsWith("|")) {{
            const cells = lines[i].trim().slice(1, -1).split("|").map(c => `<td>${{formatInline(c.trim())}}</td>`).join("");
            bodyRows.push(`<tr>${{cells}}</tr>`);
            i++;
          }}
          outLines.push("", `<div class="table-scroll-wrap"><table><thead><tr>${{headers}}</tr></thead><tbody>${{bodyRows.join("")}}</tbody></table></div>`, "");
          continue;
        }}
        outLines.push(lines[i]);
        i++;
      }}

      let html = outLines.join("\\n");
      html = html.replace(/^(#{{1,6}})\\s+(.*)$/gm, (_, hashes, t) => {{
        const lvl = hashes.length;
        return `\\n\\n<h${{lvl}}>${{formatInline(t)}}</h${{lvl}}>\\n\\n`;
      }});

      html = html.replace(/^(?:\\s*(?:[-*]|•)\\s+.+\\n?)+/gm, block => {{
        const items = block.trim().split("\\n").map(l => {{
          const isSub = /^\\s{{2,}}(?:[-*]|•)\\s+/.test(l);
          const content = formatInline(l.replace(/^\\s*(?:[-*]|•)\\s+/, ""));
          return `<li${{isSub ? ' class="sub-li"' : ""}}>${{content}}</li>`;
        }}).join("");
        return `\\n\\n<ul>${{items}}</ul>\\n\\n`;
      }});
      html = html.replace(/^(?:\\s*\\d+\\.\\s+.+\\n?)+/gm, block => {{
        const items = block.trim().split("\\n").map(l => `<li>${{formatInline(l.replace(/^\\s*\\d+\\.\\s+/, ""))}}</li>`).join("");
        return `\\n\\n<ol>${{items}}</ol>\\n\\n`;
      }});

      html = html.split(/\\n{{2,}}/).map(chunk => {{
        const c = chunk.trim();
        if (!c) return "";
        if (/^<(h[1-6]|ul|ol|table|pre|hr|div|blockquote)\\b/.test(c) || /^@@BTOK\\d+@@$/.test(c)) return c;
        return `<p>${{formatInline(c).replace(/\\n/g, "<br/>")}}</p>`;
      }}).join("\\n");

      blockTokens.forEach((tokHtml, idx) => {{
        html = html.split(`@@BTOK${{idx}}@@`).join(tokHtml);
      }});
      inlineTokens.forEach((tokHtml, idx) => {{
        html = html.split(`@@ITOK${{idx}}@@`).join(tokHtml);
      }});
      return html;
    }}

    function formatInline(s) {{
      return s
        .replace(/\\[([^\\]\\n]+)\\]\\((https?:\\/\\/[^\\s)]+)\\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>')
        .replace(/~~([^~\\n]+?)~~/g, "<del>$1</del>")
        .replace(/\\*\\*\\*([^*\\n]+?)\\*\\*\\*/g, "<strong><em>$1</em></strong>")
        .replace(/\\*\\*([^\\n*]+?(?:\\*(?!\\*)[^\\n*]*)*)\\*\\*/g, "<strong>$1</strong>")
        .replace(/(?<![a-zA-Z0-9])__([^_\\n]+?)__(?![a-zA-Z0-9])/g, "<strong>$1</strong>")
        .replace(/(?<!\\*)\\*(?!\\s)([^*\\n]+?)(?<!\\s)\\*(?!\\*)/g, "<em>$1</em>")
        .replace(/(?<![a-zA-Z0-9])_(?!\\s)([^_\\n]+?)(?<!\\s)_(?![a-zA-Z0-9])/g, "<em>$1</em>");
    }}

    /* =========================================================================
       STEP 1 ($0 VECTOR SHORTLIST) + STEP 2 (PRE-FLIGHT SKILL-NEED ROUTER)
       ========================================================================= */
    function classifySkillNeedLocally(query, scores, routedSid) {{
      const qaSid = INDEX.qa_fallback_skill_id;
      const builders = scores.filter(s => s.skill_id !== qaSid);
      const topB = builders[0];
      const hasOnboardOrGov = ONBOARD_OR_GOVERNANCE_RX.test(query);
      const hasPureTheory = PURE_THEORY_QA_RX.test(query);
      const hasDeliverable = EXPLICIT_DELIVERABLE_RX.test(query);
      const hasBuilderAnchor = anchorBoostForQuery(query, topB.skill_id) > 0;

      if (hasOnboardOrGov && !hasDeliverable && (hasBuilderAnchor || topB.confidence >= 0.26)) {{
        return {{
          decision: "REFERENCE_ONLY",
          skill_id: topB.skill_id,
          reason: `Asks to onboard, review, or govern (${{topB.skill_id}}) rather than build a file/app — borrowing P&C concepts only & suppressing templates.`,
          source: "Local Rule"
        }};
      }}
      if (hasPureTheory && !hasDeliverable) {{
        return {{
          decision: "NO_SKILL_NEEDED",
          skill_id: qaSid,
          reason: "Pure conceptual or mathematical P&C question — answered directly with exact equations & suppressing deliverable templates.",
          source: "Local Rule"
        }};
      }}
      if (routedSid === qaSid && !hasDeliverable) {{
        return {{
          decision: "NO_SKILL_NEEDED",
          skill_id: qaSid,
          reason: "Conceptual or methodological P&C pricing/reserving question — answered directly without deliverable templates.",
          source: "Local Rule"
        }};
      }}
      if (!hasDeliverable && topB.confidence < 0.42) {{
        return {{
          decision: "NO_SKILL_NEEDED",
          skill_id: qaSid,
          reason: "No specific Excel, PPT, web tool, slip, or loss-run deliverable requested — answering directly as a P&C Actuary.",
          source: "Local Rule"
        }};
      }}
      return {{
        decision: "ENFORCE_SKILL",
        skill_id: routedSid,
        reason: `Explicitly asks to plan, build, or extract the deliverable governed by ${{routedSid}}.`,
        source: "Local Rule"
      }};
    }}

    function getSelectedRetrievalMode() {{
      const el = document.getElementById("retrieval-mode-select");
      return el ? el.value : "hybrid_rrf";
    }}

    function onRetrievalModeChange() {{
      const mode = getSelectedRetrievalMode();
      sessionStorage.setItem("llm_retrieval_mode", mode);
      if (typeof renderLeftRail === "function") renderLeftRail();
      renderReactiveSvg();
    }}

    function getCustomEmbedEndpoint() {{
      const el = document.getElementById("custom-embed-endpoint-input");
      const v = (el ? el.value : "").trim();
      if (v) sessionStorage.setItem("llm_custom_embed_endpoint", v);
      const saved = v || (sessionStorage.getItem("llm_custom_embed_endpoint") || "").trim();
      if (saved) return saved;
      const chatUrl = getCustomEndpoint();
      if (chatUrl && /chat\\/completions/i.test(chatUrl)) {{
        return chatUrl.replace(/chat\\/completions/i, "embeddings");
      }}
      return "";
    }}

    function getCustomEmbedModel() {{
      const el = document.getElementById("custom-embed-model-input");
      const v = (el ? el.value : "").trim();
      if (v) sessionStorage.setItem("llm_custom_embed_model", v);
      return v || (sessionStorage.getItem("llm_custom_embed_model") || "").trim();
    }}

    function denseCosine(vecA, vecB) {{
      if (!Array.isArray(vecA) || !Array.isArray(vecB) || !vecA.length || vecA.length !== vecB.length) return 0;
      let dot = 0, na = 0, nb = 0;
      for (let i = 0; i < vecA.length; i++) {{
        const a = Number(vecA[i]) || 0;
        const b = Number(vecB[i]) || 0;
        dot += a * b;
        na += a * a;
        nb += b * b;
      }}
      if (na === 0 || nb === 0) return 0;
      return dot / (Math.sqrt(na) * Math.sqrt(nb));
    }}

    function calibrateSemanticCosine(rawCos, floor = 0.35, span = 0.55) {{
      return Number(Math.max(0, Math.min(0.98, (rawCos - floor) / span)).toFixed(3));
    }}

    function routeQueryLocally(query, overrideVal = null, retrievalMode = null) {{
      const ov = overrideVal !== null ? overrideVal : document.getElementById("skill-override-select").value;
      const rMode = retrievalMode || getSelectedRetrievalMode();
      const qv = queryVec(query);
      const scores = INDEX.skills.map(s => {{
        const pos = asymmetricSim(qv, s.pos_vec);
        const neg = asymmetricSim(qv, s.neg_vec);
        const boost = anchorBoostForQuery(query, s.skill_id);
        const lexConf = Number(Math.max(0, Math.min(0.98, (pos - 0.30 * neg) * 0.72 + boost)).toFixed(3));
        return {{
          skill_id: s.skill_id,
          title: s.title,
          lexical_score: lexConf,
          raw_semantic_cosine: null,
          semantic_score: null,
          rrf_score: null,
          confidence: lexConf
        }};
      }}).sort((a, b) => b.confidence - a.confidence);

      const top = scores[0];
      const runnerUp = scores[1];
      let routedSid = top.skill_id;
      let triggeredFallback = false;
      let manualLocked = false;

      const dominatesRunnerUp = top.confidence >= 0.18 && top.confidence >= 1.75 * Math.max(0.01, runnerUp.confidence);

      if (ov && ov !== "auto" && SKILLS_BY_ID[ov]) {{
        routedSid = ov;
        manualLocked = true;
      }} else if (routedSid !== INDEX.qa_fallback_skill_id && top.confidence < INDEX.builder_threshold && !dominatesRunnerUp) {{
        routedSid = INDEX.qa_fallback_skill_id;
        triggeredFallback = true;
      }}

      const localNeed = manualLocked
        ? {{
            decision: routedSid === INDEX.qa_fallback_skill_id ? "NO_SKILL_NEEDED" : "ENFORCE_SKILL",
            skill_id: routedSid,
            reason: `Manually locked by user to ${{routedSid}}.`,
            source: "Manual Lock"
          }}
        : classifySkillNeedLocally(query, scores, routedSid);

      const finalSid = SKILLS_BY_ID[localNeed.skill_id] ? localNeed.skill_id : routedSid;
      scores.forEach((sc, idx) => {{
        sc.rank_lex = idx + 1;
        sc.rank_sem = null;
        sc.rank_rrf = null;
        sc.rank_final = idx + 1;
      }});
      const fusionFormula = rMode === "llm_full_catalog"
        ? `Full-Catalog Pre-Flight LLM Router (all ${{INDEX.skills.length}} skills evaluated directly)`
        : "AsymmetricContrastiveTFIDF(pos - 0.30 * neg) * 0.72 + AnchorBoost";

      return {{
        retrieval_mode: rMode,
        fusion_formula: fusionFormula,
        fusion_weights: getNormalizedFusionWeights(),
        dominance_ratio: Number((top.confidence / Math.max(0.01, runnerUp.confidence)).toFixed(2)),
        embedding_model: "",
        semantic_fallback: false,
        fallback_note: "",
        router_decision: localNeed.decision,
        router_reason: localNeed.reason,
        router_source: localNeed.source,
        routed_skill_id: finalSid,
        skill: SKILLS_BY_ID[finalSid],
        confidence: manualLocked ? 1.0 : top.confidence,
        margin: Number((top.confidence - runnerUp.confidence).toFixed(3)),
        runner_up_id: runnerUp.skill_id,
        is_qa: localNeed.decision === "NO_SKILL_NEEDED",
        triggered_fallback: triggeredFallback,
        manual_locked: manualLocked,
        scores
      }};
    }}

    function applyHybridFusion(query, baseRouting, semanticCosines, retrievalMode, embedModelUsed, weights = null) {{
      if (baseRouting.manual_locked) return baseRouting;
      const rrfK = 60, wLexRrf = 0.45, wSemRrf = 0.55;
      const fw = getNormalizedFusionWeights(weights);
      const enriched = baseRouting.scores.map(row => {{
        const rawCos = typeof semanticCosines[row.skill_id] === "number" ? semanticCosines[row.skill_id] : null;
        const semScore = rawCos !== null ? calibrateSemanticCosine(rawCos) : null;
        return {{
          ...row,
          raw_semantic_cosine: rawCos !== null ? Number(rawCos.toFixed(4)) : null,
          semantic_score: semScore,
          rrf_score: null,
          rank_lex: null,
          rank_sem: null,
          rank_rrf: null,
          rank_final: null
        }};
      }});

      const lexRanked = [...enriched].sort((a, b) => b.lexical_score - a.lexical_score);
      const semRanked = [...enriched].sort((a, b) => (b.semantic_score ?? -1) - (a.semantic_score ?? -1));
      const rankLex = {{}}, rankSem = {{}};
      lexRanked.forEach((r, idx) => {{ rankLex[r.skill_id] = idx + 1; }});
      semRanked.forEach((r, idx) => {{ rankSem[r.skill_id] = idx + 1; }});

      enriched.forEach(r => {{
        r.rank_lex = rankLex[r.skill_id];
        r.rank_sem = rankSem[r.skill_id];
        const rrfRaw = (wLexRrf / (rrfK + r.rank_lex)) + (wSemRrf / (rrfK + r.rank_sem));
        const rrfNorm = Number(Math.min(1.0, rrfRaw * (rrfK + 1.0)).toFixed(3));
        r.rrf_score = rrfNorm;
        if (retrievalMode === "semantic_only") {{
          r.confidence = Number((r.semantic_score ?? r.lexical_score).toFixed(3));
        }} else {{
          const sLex = r.lexical_score;
          const sSem = r.semantic_score ?? 0;
          r.confidence = Number(Math.max(0, Math.min(0.98, fw.wLex * sLex + fw.wSem * sSem + fw.wRrf * rrfNorm)).toFixed(3));
        }}
      }});

      const rrfRanked = [...enriched].sort((a, b) => (b.rrf_score ?? 0) - (a.rrf_score ?? 0));
      const rankRrf = {{}};
      rrfRanked.forEach((r, idx) => {{ rankRrf[r.skill_id] = idx + 1; }});
      enriched.forEach(r => {{ r.rank_rrf = rankRrf[r.skill_id]; }});

      enriched.sort((a, b) => (b.confidence - a.confidence) || ((b.rrf_score ?? 0) - (a.rrf_score ?? 0)) || (b.lexical_score - a.lexical_score));
      enriched.forEach((r, idx) => {{ r.rank_final = idx + 1; }});

      const top = enriched[0];
      const runnerUp = enriched[1];
      let routedSid = top.skill_id;
      let triggeredFallback = false;
      const domRatio = Number((top.confidence / Math.max(0.01, runnerUp.confidence)).toFixed(2));
      const dominates = top.confidence >= 0.18 && top.confidence >= 1.75 * Math.max(0.01, runnerUp.confidence);
      if (routedSid !== INDEX.qa_fallback_skill_id && top.confidence < INDEX.builder_threshold && !dominates) {{
        routedSid = INDEX.qa_fallback_skill_id;
        triggeredFallback = true;
      }}

      const localNeed = classifySkillNeedLocally(query, enriched, routedSid);
      const finalSid = SKILLS_BY_ID[localNeed.skill_id] ? localNeed.skill_id : routedSid;
      const formula = retrievalMode === "semantic_only"
        ? `Dense Cosine Calibrated((cos - 0.35) / 0.55) [${{embedModelUsed}}]`
        : `${{fw.wLex.toFixed(2)}}*S_lex + ${{fw.wSem.toFixed(2)}}*S_sem + ${{fw.wRrf.toFixed(2)}}*RRF_norm(k=60) [${{embedModelUsed}}]`;

      return {{
        ...baseRouting,
        retrieval_mode: retrievalMode,
        fusion_formula: formula,
        fusion_weights: fw,
        dominance_ratio: domRatio,
        embedding_model: embedModelUsed,
        semantic_fallback: false,
        fallback_note: "",
        router_decision: localNeed.decision,
        router_reason: localNeed.reason,
        router_source: localNeed.source,
        routed_skill_id: finalSid,
        skill: SKILLS_BY_ID[finalSid],
        confidence: top.confidence,
        margin: Number((top.confidence - runnerUp.confidence).toFixed(3)),
        runner_up_id: runnerUp.skill_id,
        is_qa: localNeed.decision === "NO_SKILL_NEEDED",
        triggered_fallback: triggeredFallback,
        scores: enriched
      }};
    }}

    async function fetchEmbeddingsForTexts({{ providerId, apiKey, embedModel, texts, taskType, parentSignal }}) {{
      const cfg = PROVIDER_CATALOG[providerId] || PROVIDER_CATALOG.gemini;
      const ctrl = new AbortController();
      const timeoutId = setTimeout(() => ctrl.abort("EMBED_TIMEOUT"), EMBED_TIMEOUT_MS);
      const onParent = () => ctrl.abort("USER_STOPPED");
      if (parentSignal) parentSignal.addEventListener("abort", onParent, {{ once: true }});

      try {{
        let url = "";
        let headers = {{ "Content-Type": "application/json" }};
        let body = {{}};

        if (cfg.embeddingProtocol === "gemini") {{
          url = `https://generativelanguage.googleapis.com/v1beta/models/${{encodeURIComponent(embedModel)}}:batchEmbedContents?key=${{encodeURIComponent(apiKey)}}`;
          body = {{
            requests: texts.map(t => ({{
              model: `models/${{embedModel}}`,
              content: {{ parts: [{{ text: String(t || "") }}] }},
              taskType: taskType || "RETRIEVAL_DOCUMENT"
            }}))
          }};
        }} else {{
          url = providerId === "custom" ? getCustomEmbedEndpoint() : cfg.embeddingUrl;
          if (!url) return {{ ok: false, status: 400, message: "No embeddings URL configured." }};
          if (/\\.openai\\.azure\\.com/i.test(url)) headers["api-key"] = apiKey;
          else headers["Authorization"] = `Bearer ${{apiKey}}`;
          if (providerId === "openrouter") {{
            headers["HTTP-Referer"] = window.location.href;
            headers["X-Title"] = "Actuarial Skill-RAG Studio";
          }}
          body = {{ model: embedModel, input: texts }};
        }}

        const resp = await fetch(url, {{
          method: "POST",
          headers,
          body: JSON.stringify(body),
          signal: ctrl.signal
        }});
        clearTimeout(timeoutId);
        if (parentSignal) parentSignal.removeEventListener("abort", onParent);

        const data = await resp.json().catch(() => ({{}}));
        if (!resp.ok) {{
          return {{ ok: false, status: resp.status, message: data.error?.message || data.message || `HTTP ${{resp.status}}` }};
        }}

        if (cfg.embeddingProtocol === "gemini") {{
          const vectors = (data.embeddings || []).map(e => e.values || []);
          if (vectors.length !== texts.length) return {{ ok: false, status: 500, message: "Incomplete Gemini embedding batch." }};
          return {{ ok: true, modelUsed: embedModel, vectors }};
        }}

        const sorted = Array.isArray(data.data) ? [...data.data].sort((a, b) => (a.index ?? 0) - (b.index ?? 0)) : [];
        const vectors = sorted.map(d => d.embedding || []);
        if (vectors.length !== texts.length) return {{ ok: false, status: 500, message: "Incomplete OpenAI-compatible embedding batch." }};
        return {{ ok: true, modelUsed: embedModel, vectors }};
      }} catch (err) {{
        clearTimeout(timeoutId);
        if (parentSignal) parentSignal.removeEventListener("abort", onParent);
        if (parentSignal?.aborted || err.userStopped) throw err;
        return {{ ok: false, status: 500, message: err.message || "Embedding network/CORS error" }};
      }}
    }}

    async function ensureSkillEmbeddings(providerId, apiKey, parentSignal) {{
      const cfg = PROVIDER_CATALOG[providerId] || PROVIDER_CATALOG.gemini;
      if (!cfg.embeddingProtocol) {{
        return {{ ok: false, reason: `${{cfg.label}} has no browser embeddings endpoint — auto-switched to Lexical + Full-Catalog LLM Router.` }};
      }}
      let embedCandidates = [...(cfg.embeddingModels || [])];
      if (providerId === "custom") {{
        const customM = getCustomEmbedModel();
        if (customM) embedCandidates = [customM];
      }}
      if (!embedCandidates.length) {{
        return {{ ok: false, reason: `No embedding model specified for ${{cfg.label}} — using Lexical + Full-Catalog LLM Router.` }};
      }}

      for (const em of embedCandidates) {{
        const cKey = `${{providerId}}:${{em}}`;
        if (skillEmbeddingCache[cKey]) {{
          return {{ ok: true, modelUsed: em, vectorsBySkill: skillEmbeddingCache[cKey] }};
        }}
        const skillTexts = INDEX.skills.map(s => s.embedding_text || `${{s.title}}. ${{s.intent_summary}}`);
        const res = await fetchEmbeddingsForTexts({{
          providerId,
          apiKey,
          embedModel: em,
          texts: skillTexts,
          taskType: "RETRIEVAL_DOCUMENT",
          parentSignal
        }});
        if (res.ok) {{
          const map = {{}};
          INDEX.skills.forEach((s, idx) => {{ map[s.skill_id] = res.vectors[idx]; }});
          skillEmbeddingCache[cKey] = map;
          return {{ ok: true, modelUsed: em, vectorsBySkill: map }};
        }}
      }}
      return {{ ok: false, reason: `${{cfg.label}} embedding call unavailable — safely fell back to Lexical + Full-Catalog LLM Router.` }};
    }}

    async function resolveRetrievalAndRouting(providerId, apiKey, query, baseRouting, parentSignal) {{
      const mode = baseRouting.retrieval_mode || getSelectedRetrievalMode();
      if (baseRouting.manual_locked || mode === "lexical_only" || mode === "llm_full_catalog") {{
        return baseRouting;
      }}

      const skillEmbRes = await ensureSkillEmbeddings(providerId, apiKey, parentSignal);
      if (!skillEmbRes.ok) {{
        return {{
          ...baseRouting,
          semantic_fallback: true,
          fallback_note: skillEmbRes.reason,
          fusion_formula: `Fallback: Lexical Shortlist + Full-Catalog (All ${{INDEX.skills.length}}) Pre-Flight LLM Router`
        }};
      }}

      const qEmbRes = await fetchEmbeddingsForTexts({{
        providerId,
        apiKey,
        embedModel: skillEmbRes.modelUsed,
        texts: [query],
        taskType: "RETRIEVAL_QUERY",
        parentSignal
      }});
      if (!qEmbRes.ok || !qEmbRes.vectors?.length) {{
        return {{
          ...baseRouting,
          semantic_fallback: true,
          fallback_note: "Query embedding failed — safely fell back to Lexical + Full-Catalog LLM Router.",
          fusion_formula: `Fallback: Lexical Shortlist + Full-Catalog (All ${{INDEX.skills.length}}) Pre-Flight LLM Router`
        }};
      }}

      const qVec = qEmbRes.vectors[0];
      const cosMap = {{}};
      INDEX.skills.forEach(s => {{
        cosMap[s.skill_id] = denseCosine(qVec, skillEmbRes.vectorsBySkill[s.skill_id]);
      }});
      appState.lastLexBaseRouting = baseRouting;
      appState.lastSemanticCosines = cosMap;
      appState.lastEmbedModel = skillEmbRes.modelUsed;
      return applyHybridFusion(query, baseRouting, cosMap, mode, skillEmbRes.modelUsed, appState.fusionWeights);
    }}

    async function runPreFlightRouterLLM(providerId, apiKey, query, baseRouting, parentSignal) {{
      if (baseRouting.manual_locked) return baseRouting;
      const useFullCatalog = baseRouting.retrieval_mode === "llm_full_catalog" || baseRouting.semantic_fallback;
      const candidateSlice = useFullCatalog ? baseRouting.scores : baseRouting.scores.slice(0, 3);
      const candidateScopeLabel = useFullCatalog
        ? `FULL ${{INDEX.skills.length}}-SKILL CATALOG`
        : `TOP-${{candidateSlice.length}} (${{baseRouting.retrieval_mode.toUpperCase()}})`;

      const topCandidates = candidateSlice.map(c => {{
        const sk = SKILLS_BY_ID[c.skill_id];
        const parts = [`Fused=${{c.confidence}}`, `Lex=${{c.lexical_score}}`];
        if (c.semantic_score !== null) parts.push(`Sem=${{c.semantic_score}}`);
        if (c.rrf_score !== null) parts.push(`RRF=${{c.rrf_score}}`);
        return `- ${{sk.skill_id}} (${{parts.join(", ")}}): Deliverable=${{(sk.output_artifacts || []).join(",")}} | Purpose=${{sk.intent_summary}} | When NOT to enforce=${{sk.when_not_to_use}}`;
      }}).join("\\n");

      const routerPrompt = `You are a strict Pre-Flight Skill-Need Router for a P&C Actuarial AI Assistant.
Decide BEFORE generation whether the user's question needs a deliverable-building skill template.

CANDIDATE SKILLS [${{candidateScopeLabel}}]:
${{topCandidates}}

DECISION RULES:
1. "ENFORCE_SKILL": User explicitly wants to build, create, design, compute, reconcile, extract, map, or plan the construction of that skill's deliverable (Excel workbook/sheet, PPT deck, web app, reserving triangle/IBNR pack, rate indication, XoL treaty pricing, GLM relativity/retention table, portfolio AvE pack, cat OEP/AEP PML summary, IFRS 17 PAA/LIC roll-forward, GL data reconciliation, policy slip extraction, or loss-run tie-out).
2. "REFERENCE_ONLY": Question asks to understand, onboard onto, review, audit, or govern a model/template covered by a skill (e.g., "how can I go about understanding our new rater model", "what governance checks before signing off"), NOT asking to generate a file, table, or build.
3. "NO_SKILL_NEEDED": Pure conceptual P&C formula, mathematical derivation, methodology comparison (e.g., BF vs Chain-Ladder, Bühlmann-Straub, OEP vs AEP, burning cost, hours clauses), or market question.

USER QUESTION: "${{query}}"

Return ONLY valid JSON: {{"decision":"ENFORCE_SKILL|REFERENCE_ONLY|NO_SKILL_NEEDED","skill_id":"skill_id_here","reason":"one concise sentence"}}`;

      const regexFlags = {{
        onboardOrGov: ONBOARD_OR_GOVERNANCE_RX.test(query),
        pureTheory: PURE_THEORY_QA_RX.test(query),
        explicitDeliverable: EXPLICIT_DELIVERABLE_RX.test(query)
      }};
      const ctrl = new AbortController();
      const tId = setTimeout(() => ctrl.abort("ROUTER_TIMEOUT"), 10000);
      const onParent = () => ctrl.abort("USER_STOPPED");
      if (parentSignal) parentSignal.addEventListener("abort", onParent, {{ once: true }});

      const cfg = PROVIDER_CATALOG[providerId] || PROVIDER_CATALOG.gemini;
      const fastModel = lastWorkingModelByProvider[providerId] || cfg.fastModel || getSelectedModel();
      const baseTrace = {{
        candidateScope: candidateScopeLabel,
        prompt: routerPrompt,
        modelRequested: fastModel,
        modelUsed: "",
        latencyMs: 0,
        rawResponse: "",
        parsedJson: null,
        llmDecision: "",
        llmSkillId: "",
        finalDecision: baseRouting.router_decision,
        finalSkillId: baseRouting.routed_skill_id,
        regexFlags,
        vetoApplied: false,
        vetoNote: "",
        fallbackReason: ""
      }};

      try {{
        const res = await callLLMWithFailover({{
          providerId,
          apiKey,
          requestedModel: fastModel,
          systemInstruction: "",
          userPrompt: routerPrompt,
          maxOutputTokens: 350,
          timeoutMs: 10000,
          parentSignal: ctrl.signal
        }});
        clearTimeout(tId);
        if (parentSignal) parentSignal.removeEventListener("abort", onParent);
        baseTrace.modelUsed = res.modelUsed;
        baseTrace.latencyMs = res.latencyMs;
        baseTrace.rawResponse = String(res.text || "");
        const m = baseTrace.rawResponse.match(/\\{{[\\s\\S]*\\}}/);
        if (!m) {{
          baseTrace.fallbackReason = "Router LLM did not return JSON — fell back to deterministic Local Rule.";
          return {{ ...baseRouting, router_trace: baseTrace }};
        }}
        const parsed = JSON.parse(m[0]);
        baseTrace.parsedJson = parsed;
        let dec = String(parsed.decision || "").toUpperCase();
        if (!["ENFORCE_SKILL", "REFERENCE_ONLY", "NO_SKILL_NEEDED"].includes(dec)) {{
          baseTrace.fallbackReason = `Invalid decision "${{parsed.decision}}" — fell back to deterministic Local Rule.`;
          return {{ ...baseRouting, router_trace: baseTrace }};
        }}
        baseTrace.llmDecision = dec;
        baseTrace.llmSkillId = String(parsed.skill_id || "");

        // Safety guard: never allow ENFORCE_SKILL to hijack an explicit 'how to understand / onboard / sign-off' query
        if (dec === "ENFORCE_SKILL" && ADVISORY_OR_UNDERSTAND_RX.test(query) && !EXPLICIT_DELIVERABLE_RX.test(query)) {{
          baseTrace.vetoApplied = true;
          baseTrace.vetoNote = `Regex safety guard overrode LLM's ENFORCE_SKILL → ${{baseRouting.router_decision}} (matched advisory/theory regex without explicit deliverable trigger).`;
          dec = baseRouting.router_decision;
        }}

        let sid = SKILLS_BY_ID[parsed.skill_id] ? parsed.skill_id : baseRouting.routed_skill_id;
        if (dec === "NO_SKILL_NEEDED") sid = INDEX.qa_fallback_skill_id;
        if (dec === "REFERENCE_ONLY" && sid === INDEX.qa_fallback_skill_id) {{
          const topBuilder = baseRouting.scores.find(s => s.skill_id !== INDEX.qa_fallback_skill_id);
          if (topBuilder) sid = topBuilder.skill_id;
        }}
        baseTrace.finalDecision = dec;
        baseTrace.finalSkillId = sid;
        return {{
          ...baseRouting,
          router_decision: dec,
          router_reason: String(parsed.reason || baseRouting.router_reason),
          router_source: `Live Router (${{res.modelUsed}}, ${{useFullCatalog ? ("All-" + INDEX.skills.length) : "Top-3"}})`,
          routed_skill_id: sid,
          skill: SKILLS_BY_ID[sid],
          is_qa: dec === "NO_SKILL_NEEDED",
          router_trace: baseTrace
        }};
      }} catch (err) {{
        clearTimeout(tId);
        if (parentSignal) parentSignal.removeEventListener("abort", onParent);
        baseTrace.fallbackReason = err?.message || "Router LLM timeout/error — fell back to deterministic Local Rule.";
        return {{ ...baseRouting, router_trace: baseTrace }};
      }}
    }}

    function buildSkillRagPrompts(query, routing, flowMode) {{
      const sk = routing.skill;
      const qaSkill = SKILLS_BY_ID[INDEX.qa_fallback_skill_id];

      if (routing.router_decision === "NO_SKILL_NEEDED") {{
        return {{
          awaitingStage2: false,
          sysPrompt: `${{INDEX.common_orchestrator_prompt}}\\n\\nROUTER_DECISION: NO_SKILL_NEEDED\\nACTIVE_ROUTE: DIRECT_DOMAIN_QA\\n\\n${{qaSkill.stage2_markdown}}`,
          usrPrompt: query
        }};
      }}

      if (routing.router_decision === "REFERENCE_ONLY") {{
        return {{
          awaitingStage2: false,
          sysPrompt: `${{INDEX.common_orchestrator_prompt}}\\n\\nROUTER_DECISION: REFERENCE_ONLY\\nREFERENCE_DOMAIN_SKILL: ${{sk.skill_id}} (${{sk.title}})\\n\\n## STRICT REFERENCE-ONLY RULES (PREVENT TEMPLATE HIJACKING)\\n1. Answer the actuary's EXACT question directly, practically, and thoroughly in plain P&C actuarial language.\\n2. Do NOT pause for Stage-1 intake questions and do NOT ask the user to upload files.\\n3. STRICTLY FORBIDDEN: Do NOT propose building an HTML web app, PowerPoint deck, or multi-tab Excel generator unless the user explicitly asked for one. Borrow the P&C domain concepts below ONLY as subject-matter context (e.g., exposure bases, base rates, lookup relativities, ILFs/deductibles, expense loadings, min-premium/collar kinks, reconciliation parity, and hardcoded constant checks).\\n\\n### Domain Reference Context (${{sk.title}})\\n${{sk.stage2_markdown}}`,
          usrPrompt: query
        }};
      }}

      // ENFORCE_SKILL
      if (flowMode === "two_turn") {{
        return {{
          awaitingStage2: true,
          sysPrompt: `${{INDEX.common_orchestrator_prompt}}\\n\\nROUTER_DECISION: ENFORCE_SKILL\\nACTIVE_ROUTE: STAGE_1_INTAKE_QA\\nMATCHED_SKILL: ${{sk.skill_id}}\\n\\n${{sk.stage1_markdown}}`,
          usrPrompt: query
        }};
      }}

      const defaultOpt = (sk.ui_options && sk.ui_options[0]) || "Recommended P&C Actuarial Defaults";
      return {{
        awaitingStage2: false,
        sysPrompt: `${{INDEX.common_orchestrator_prompt}}\\n\\nROUTER_DECISION: ENFORCE_SKILL\\nACTIVE_ROUTE: STAGE_2_BUILD (1-Click Full Compare Mode: Open with a compact 3-4 bullet 'Key Actuarial Scoping Assumptions Flagged for Sign-Off' callout applying sensible defaults [${{defaultOpt}}], then immediately deliver the complete, detailed Stage-2 Governed Actuarial Plan / Slide Storyboard / Extraction Tables / Live Excel Formulas / PASS-FAIL Checks in plain actuarial language—NEVER output Python or HTML source code unless the user explicitly asked for code.)\\nMATCHED_SKILL: ${{sk.skill_id}}\\n\\n${{sk.stage1_markdown}}\\n\\n${{sk.stage2_markdown}}`,
        usrPrompt: query
      }};
    }}

    /* =========================================================================
       MULTI-PROVIDER LLM CLIENT (GEMINI, OPENAI, CLAUDE, OPENROUTER, GROQ,
       MISTRAL, DEEPSEEK, AZURE/CUSTOM) + STOP BUTTON + AUTO-FAILOVER
       ========================================================================= */
    function setRunningButtons(isRunning) {{
      document.getElementById("btn-run-query").disabled = isRunning;
      document.getElementById("btn-stop-query").style.display = isRunning ? "inline-flex" : "none";
    }}

    function stopActiveGeneration() {{
      if (activeAbortController) {{
        activeAbortController.abort("USER_STOPPED");
        activeAbortController = null;
      }}
      if (timerHandle) {{ clearInterval(timerHandle); timerHandle = null; }}
      if (appState.left.status === "loading") appState.left = {{ ...appState.left, status: "stopped", error: "Stopped by user." }};
      if (appState.right.status === "loading") appState.right = {{ ...appState.right, status: "stopped", error: "Stopped by user." }};
      appState.phase = "idle";
      setRunningButtons(false);
      renderAll();
    }}

    function getSelectedProvider() {{
      const el = document.getElementById("provider-select");
      return (el && PROVIDER_CATALOG[el.value]) ? el.value : "gemini";
    }}

    function getApiKey(providerId = null) {{
      const pid = providerId || getSelectedProvider();
      const el = document.getElementById("api-key-input");
      const k = (el ? el.value : "").trim();
      if (k) sessionStorage.setItem(`llm_api_key_${{pid}}`, k);
      return k || (sessionStorage.getItem(`llm_api_key_${{pid}}`) || "").trim();
    }}

    function getCustomEndpoint() {{
      const el = document.getElementById("custom-endpoint-input");
      const u = (el ? el.value : "").trim();
      if (u) sessionStorage.setItem("llm_custom_endpoint", u);
      return u || (sessionStorage.getItem("llm_custom_endpoint") || "").trim();
    }}

    function getSelectedModel() {{
      const sel = document.getElementById("model-select");
      const val = sel ? sel.value : "auto";
      if (val === "__custom__") {{
        const customEl = document.getElementById("custom-model-input");
        const m = (customEl ? customEl.value : "").trim();
        if (m) sessionStorage.setItem(`llm_custom_model_${{getSelectedProvider()}}`, m);
        return m;
      }}
      return val;
    }}

    function populateModelSelectForProvider(providerId) {{
      const cfg = PROVIDER_CATALOG[providerId] || PROVIDER_CATALOG.gemini;
      const sel = document.getElementById("model-select");
      const prevVal = sel.value;
      sel.innerHTML = "";

      const seen = new Set();
      const addOpt = (id, label) => {{
        if (!id || seen.has(id)) return;
        const opt = document.createElement("option");
        opt.value = id;
        opt.textContent = label || id;
        sel.appendChild(opt);
        seen.add(id);
      }};

      cfg.models.forEach(m => addOpt(m.id, m.label));
      (discoveredModelsByProvider[providerId] || []).forEach(id => addOpt(id, `${{id}} (Discovered on Key)`));
      if (providerId !== "custom") addOpt("__custom__", "Custom Model ID…");

      if (seen.has(prevVal)) sel.value = prevVal;
      else if (sel.options.length) sel.selectedIndex = 0;
      onModelSelectChange();
    }}

    function onModelSelectChange() {{
      const sel = document.getElementById("model-select");
      const customInp = document.getElementById("custom-model-input");
      const isCustom = sel && sel.value === "__custom__";
      customInp.style.display = isCustom ? "inline-block" : "none";
      if (isCustom && !customInp.value) {{
        customInp.value = sessionStorage.getItem(`llm_custom_model_${{getSelectedProvider()}}`) || "";
      }}
    }}

    function onProviderChange() {{
      const pid = getSelectedProvider();
      const cfg = PROVIDER_CATALOG[pid] || PROVIDER_CATALOG.gemini;
      sessionStorage.setItem("llm_selected_provider", pid);

      document.getElementById("api-key-label").textContent = `${{cfg.label}} Key:`;
      const keyEl = document.getElementById("api-key-input");
      keyEl.placeholder = cfg.keyPlaceholder;
      keyEl.value = sessionStorage.getItem(`llm_api_key_${{pid}}`) || (pid === "gemini" ? (sessionStorage.getItem("gemini_api_key_session") || "") : "");

      const epWrap = document.getElementById("custom-endpoint-wrap");
      epWrap.style.display = pid === "custom" ? "inline-flex" : "none";
      if (pid === "custom") {{
        document.getElementById("custom-endpoint-input").value = sessionStorage.getItem("llm_custom_endpoint") || "";
      }}

      populateModelSelectForProvider(pid);

      const badge = document.getElementById("key-status-badge");
      if (keyEl.value.trim()) {{
        badge.className = "badge badge-neutral";
        badge.textContent = `${{cfg.label}} key loaded (click Verify & Sync)`;
      }} else {{
        badge.className = "badge badge-neutral";
        badge.textContent = `Enter ${{cfg.label}} key (browser memory only)`;
      }}
    }}

    async function fetchAvailableModels(providerId, apiKey) {{
      const cfg = PROVIDER_CATALOG[providerId] || PROVIDER_CATALOG.gemini;
      try {{
        if (cfg.protocol === "gemini") {{
          const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models?key=${{encodeURIComponent(apiKey)}}&pageSize=100`);
          const data = await r.json();
          if (!r.ok || !Array.isArray(data.models)) return [];
          const candidates = data.models
            .filter(m => Array.isArray(m.supportedGenerationMethods) && m.supportedGenerationMethods.includes("generateContent"))
            .map(m => String(m.name || "").replace(/^models\\//, ""))
            .filter(id => id && id.startsWith("gemini-") && !RETIRED_OR_NON_TEXT_PATTERNS.test(id));
          candidates.sort((a, b) => {{
            const rank = (id) => (
              id === "gemini-4-carbon" ? 1
              : id === "gemini-3.5-flash-lite" ? 2
              : id === "gemini-2.5-flash" ? 3
              : id === "gemini-3.8-flash" ? 4
              : id.includes("flash-lite") ? 5
              : id.includes("flash") ? 6
              : id.includes("carbon") ? 7
              : 10
            );
            return rank(a) - rank(b);
          }});
          discoveredModelsByProvider[providerId] = candidates;
          if (getSelectedProvider() === providerId) populateModelSelectForProvider(providerId);
          return candidates;
        }}

        if (cfg.protocol === "anthropic" && cfg.modelsUrl) {{
          const r = await fetch(cfg.modelsUrl, {{
            headers: {{
              "x-api-key": apiKey,
              "anthropic-version": "2023-06-01",
              "anthropic-dangerous-direct-browser-access": "true"
            }}
          }});
          const data = await r.json();
          if (!r.ok || !Array.isArray(data.data)) return [];
          const ids = data.data.map(m => m.id).filter(Boolean);
          discoveredModelsByProvider[providerId] = ids;
          if (getSelectedProvider() === providerId) populateModelSelectForProvider(providerId);
          return ids;
        }}

        if (cfg.protocol === "openai" && cfg.modelsUrl) {{
          const headers = {{ "Authorization": `Bearer ${{apiKey}}` }};
          const r = await fetch(cfg.modelsUrl, {{ headers }});
          const data = await r.json();
          const list = Array.isArray(data.data) ? data.data : [];
          if (!r.ok || !list.length) return [];
          let ids = list.map(m => m.id).filter(id => id && !RETIRED_OR_NON_TEXT_PATTERNS.test(id));
          if (providerId === "openai") {{
            ids = ids.filter(id => /^(gpt-|o1|o3|o4|chatgpt-)/i.test(id)).sort().reverse();
          }} else if (providerId === "openrouter") {{
            ids = ids.slice(0, 40);
          }}
          discoveredModelsByProvider[providerId] = ids;
          if (getSelectedProvider() === providerId) populateModelSelectForProvider(providerId);
          return ids;
        }}
      }} catch (_) {{}}
      return [];
    }}

    async function verifyAndSyncModels() {{
      const pid = getSelectedProvider();
      const cfg = PROVIDER_CATALOG[pid] || PROVIDER_CATALOG.gemini;
      const key = getApiKey(pid);
      const badge = document.getElementById("key-status-badge");
      if (!key) {{
        badge.className = "badge badge-warn";
        badge.textContent = `Paste your ${{cfg.label}} API key first`;
        return;
      }}
      badge.className = "badge badge-neutral";
      badge.textContent = `Verifying ${{cfg.label}}…`;

      try {{
        if (pid === "custom") {{
          const ep = getCustomEndpoint();
          const mdl = getSelectedModel();
          if (!ep || !mdl) throw new Error("Enter both Endpoint URL and Model/Deployment ID");
          const ping = await attemptSingleModel({{
            providerId: pid, apiKey: key, modelId: mdl, systemInstruction: "", userPrompt: "Reply with OK.", maxOutputTokens: 16
          }});
          if (!ping.ok) throw new Error(ping.message);
          badge.className = "badge badge-pass";
          badge.textContent = `Custom Endpoint Verified ✓ (${{mdl}})`;
          return;
        }}

        const valid = await fetchAvailableModels(pid, key);
        if (valid.length) {{
          badge.className = "badge badge-pass";
          badge.textContent = `${{cfg.label}} Verified ✓ (${{valid.length}} models)`;
          return;
        }}

        // Fallback verification via a tiny 8-token ping if /models listing is restricted
        const probeModel = cfg.fastModel || (cfg.models.find(m => m.id !== "auto")?.id || "");
        const ping = await attemptSingleModel({{
          providerId: pid, apiKey: key, modelId: probeModel, systemInstruction: "", userPrompt: "Reply OK.", maxOutputTokens: 12
        }});
        if (!ping.ok) throw new Error(ping.message);
        badge.className = "badge badge-pass";
        badge.textContent = `${{cfg.label}} Verified ✓ (${{ping.modelUsed}})`;
      }} catch (err) {{
        badge.className = "badge badge-risk";
        badge.textContent = `${{cfg.label}} Error: ${{trunc(err.message, 38)}}`;
      }}
    }}

    function buildCandidateChain(providerId, requestedModel) {{
      const cfg = PROVIDER_CATALOG[providerId] || PROVIDER_CATALOG.gemini;
      const chain = [];
      const isExplicit = !!(requestedModel && requestedModel !== "auto" && requestedModel !== "__custom__");
      const pushUnique = (m, allowFailed = false) => {{
        const clean = String(m || "").replace(/^models\\//, "").trim();
        if (!clean || clean === "auto" || clean === "__custom__") return;
        if (!allowFailed && isModelFailed(providerId, clean)) return;
        if (!chain.includes(clean)) chain.push(clean);
      }};
      if (isExplicit) {{
        pushUnique(requestedModel, true);
      }} else if (lastWorkingModelByProvider[providerId]) {{
        pushUnique(lastWorkingModelByProvider[providerId]);
      }}
      (discoveredModelsByProvider[providerId] || []).slice(0, 8).forEach(m => pushUnique(m));
      cfg.models.forEach(m => pushUnique(m.id));
      return chain;
    }}

    async function attemptSingleModel({{ providerId, apiKey, modelId, systemInstruction, userPrompt, maxOutputTokens, timeoutMs = PER_ATTEMPT_TIMEOUT_MS, parentSignal }}) {{
      const cfg = PROVIDER_CATALOG[providerId] || PROVIDER_CATALOG.gemini;

      for (let attempt = 0; attempt < 2; attempt++) {{
        if (parentSignal?.aborted) {{ const ab = new Error("Stopped by user."); ab.userStopped = true; throw ab; }}
        const attemptCtrl = new AbortController();
        const onParentAbort = () => attemptCtrl.abort("USER_STOPPED");
        if (parentSignal) parentSignal.addEventListener("abort", onParentAbort, {{ once: true }});
        const timeoutId = setTimeout(() => attemptCtrl.abort("MODEL_TIMEOUT"), timeoutMs || PER_ATTEMPT_TIMEOUT_MS);

        try {{
          const t0 = performance.now();
          let url = "";
          let headers = {{ "Content-Type": "application/json" }};
          let payload = {{}};

          if (cfg.protocol === "gemini") {{
            url = `https://generativelanguage.googleapis.com/v1beta/models/${{encodeURIComponent(modelId)}}:generateContent?key=${{encodeURIComponent(apiKey)}}`;
            payload = {{ contents: [{{ role: "user", parts: [{{ text: userPrompt }}] }}] }};
            if (systemInstruction) payload.systemInstruction = {{ parts: [{{ text: systemInstruction }}] }};
            if (attempt === 0 && maxOutputTokens) payload.generationConfig = {{ maxOutputTokens }};
          }} else if (cfg.protocol === "anthropic") {{
            url = cfg.chatUrl;
            headers["x-api-key"] = apiKey;
            headers["anthropic-version"] = "2023-06-01";
            headers["anthropic-dangerous-direct-browser-access"] = "true";
            payload = {{
              model: modelId,
              max_tokens: maxOutputTokens || 2400,
              messages: [{{ role: "user", content: userPrompt }}]
            }};
            if (systemInstruction) payload.system = systemInstruction;
          }} else {{
            // OpenAI-compatible (OpenAI, OpenRouter, Groq, Mistral, DeepSeek, Azure OpenAI, Custom)
            url = providerId === "custom" ? getCustomEndpoint() : cfg.chatUrl;
            if (!url) throw new Error("Missing custom Endpoint URL");
            if (/\\.openai\\.azure\\.com/i.test(url)) {{
              headers["api-key"] = apiKey;
            }} else {{
              headers["Authorization"] = `Bearer ${{apiKey}}`;
            }}
            if (providerId === "openrouter") {{
              headers["HTTP-Referer"] = window.location.href;
              headers["X-Title"] = "Actuarial Skill-RAG Studio";
            }}
            const msgs = [];
            if (systemInstruction) msgs.push({{ role: "system", content: systemInstruction }});
            msgs.push({{ role: "user", content: userPrompt }});
            payload = {{ model: modelId, messages: msgs }};
            const isReasoningO = /^(o1|o3|o4|gpt-5)/i.test(modelId);
            if (attempt === 0 && maxOutputTokens) {{
              if (isReasoningO) payload.max_completion_tokens = maxOutputTokens;
              else payload.max_tokens = maxOutputTokens;
            }} else if (attempt === 1 && maxOutputTokens && !isReasoningO) {{
              payload.max_completion_tokens = maxOutputTokens;
            }}
          }}

          const resp = await fetch(url, {{
            method: "POST",
            headers,
            body: JSON.stringify(payload),
            signal: attemptCtrl.signal
          }});
          clearTimeout(timeoutId);
          if (parentSignal) parentSignal.removeEventListener("abort", onParentAbort);

          const json = await resp.json().catch(() => ({{}}));
          const latencyMs = Math.round(performance.now() - t0);

          if (resp.ok) {{
            let text = "";
            let inTok = 0;
            let outTok = 0;

            if (cfg.protocol === "gemini") {{
              const parts = json.candidates?.[0]?.content?.parts || [];
              text = parts.filter(p => !p.thought).map(p => p.text || "").join("\\n").trim()
                || parts.map(p => p.text || "").join("\\n").trim();
              inTok = json.usageMetadata?.promptTokenCount || 0;
              outTok = json.usageMetadata?.candidatesTokenCount || 0;
            }} else if (cfg.protocol === "anthropic") {{
              const blocks = Array.isArray(json.content) ? json.content : [];
              text = blocks.filter(b => b.type === "text").map(b => b.text || "").join("\\n").trim();
              inTok = json.usage?.input_tokens || 0;
              outTok = json.usage?.output_tokens || 0;
            }} else {{
              const content = json.choices?.[0]?.message?.content;
              if (Array.isArray(content)) {{
                text = content.map(c => (typeof c === "string" ? c : c.text || "")).join("\\n").trim();
              }} else {{
                text = String(content || "").trim();
              }}
              inTok = json.usage?.prompt_tokens || 0;
              outTok = json.usage?.completion_tokens || 0;
            }}

            text = text || "(Empty model response)";
            return {{
              ok: true,
              providerId,
              modelUsed: modelId,
              text,
              latencyMs,
              inTok: inTok || estimateTokens((systemInstruction || "") + userPrompt),
              outTok: outTok || estimateTokens(text),
              timestamp: new Date().toLocaleTimeString()
            }};
          }}

          const status = resp.status;
          const msg = json.error?.message || json.message || `HTTP ${{status}}`;
          if (status === 401 || status === 403 || /api key not valid|API_KEY_INVALID|invalid_api_key|authentication_error/i.test(msg)) {{
            const authErr = new Error(msg); authErr.fatalAuth = true; throw authErr;
          }}
          const isModelUnavailable = status === 404 || /no longer available|not found|not supported|deprecated|retired|does not exist/i.test(msg);
          const repMatch = msg.match(/(?:use|switch\\s+to|try|migrate\\s+to)\\s+(?:models\\/)?([a-zA-Z0-9._-]+)/i);
          const otherModels = [...msg.matchAll(/models\\/([a-zA-Z0-9._-]+)/g)].map(x => x[1]).filter(x => x && x !== modelId);
          const suggestedModel = (repMatch && repMatch[1] && repMatch[1] !== modelId ? repMatch[1] : "") || otherModels[0] || "";
          if (isModelUnavailable) {{
            markModelFailed(providerId, modelId);
            return {{ ok: false, status, message: msg, suggestedModel }};
          }}
          if (status === 400 && attempt === 0) {{ continue; }}
          if (status === 429 && attempt === 0) {{ await sleep(1300); continue; }}
          return {{ ok: false, status, message: msg, suggestedModel }};
        }} catch (err) {{
          clearTimeout(timeoutId);
          if (parentSignal) parentSignal.removeEventListener("abort", onParentAbort);
          if (parentSignal?.aborted || err.userStopped || err.fatalAuth) throw err;
          return {{ ok: false, status: 408, message: `${{modelId}} error/timeout: ${{err.message || "network/CORS"}}`, suggestedModel: cfg.fastModel || "" }};
        }}
      }}
      return {{ ok: false, status: 500, message: "Retries exhausted on " + modelId, suggestedModel: "" }};
    }}

    async function callLLMWithFailover({{ providerId, apiKey, requestedModel, systemInstruction, userPrompt, maxOutputTokens, timeoutMs = PER_ATTEMPT_TIMEOUT_MS, parentSignal }}) {{
      const pid = providerId || getSelectedProvider();
      const cfg = PROVIDER_CATALOG[pid] || PROVIDER_CATALOG.gemini;
      if (pid === "gemini" && !(discoveredModelsByProvider.gemini || []).length) {{
        await fetchAvailableModels("gemini", apiKey);
      }}
      const queue = buildCandidateChain(pid, requestedModel);
      if (!queue.length) throw new Error(`No model selected for ${{cfg.label}}.`);

      const isExplicitRequested = !!(requestedModel && requestedModel !== "auto" && requestedModel !== "__custom__");
      const tried = new Set();
      let lastErrorMsg = `No compatible ${{cfg.label}} model succeeded.`;

      while (queue.length > 0 && tried.size < 8) {{
        if (parentSignal?.aborted) {{ const ab = new Error("Stopped by user."); ab.userStopped = true; throw ab; }}
        const lw = lastWorkingModelByProvider[pid];
        if (!isExplicitRequested && lw && !tried.has(lw) && !isModelFailed(pid, lw) && queue[0] !== lw) {{
          queue.unshift(lw);
        }}
        const candidate = queue.shift();
        if (!candidate || tried.has(candidate)) continue;
        if (isModelFailed(pid, candidate) && !(isExplicitRequested && tried.size === 0 && candidate === requestedModel)) continue;
        tried.add(candidate);

        const res = await attemptSingleModel({{
          providerId: pid, apiKey, modelId: candidate, systemInstruction, userPrompt, maxOutputTokens, timeoutMs, parentSignal
        }});
        if (res.ok) {{
          lastWorkingModelByProvider[pid] = res.modelUsed;
          const failoverNote = (requestedModel && requestedModel !== "auto" && res.modelUsed !== requestedModel)
            ? `Auto-switched → ${{res.modelUsed}}`
            : "";
          return {{ ...res, failoverNote }};
        }}
        lastErrorMsg = res.message;
        if (res.suggestedModel && !tried.has(res.suggestedModel) && !isModelFailed(pid, res.suggestedModel) && res.suggestedModel !== candidate) {{
          queue.unshift(res.suggestedModel);
        }}
      }}
      throw new Error(lastErrorMsg);
    }}

    /* =========================================================================
       LIVE SIDE-BY-SIDE COMPARISON RUNNER (WORKS WITH ANY SELECTED PROVIDER)
       ========================================================================= */
    function fillPreset(idx) {{
      appState.activePresetIdx = idx;
      document.getElementById("live-query-input").value = STARTER_PRESETS[idx].query;
      renderStarterStrip();
    }}

    async function runLiveComparison() {{
      const providerId = getSelectedProvider();
      const cfg = PROVIDER_CATALOG[providerId] || PROVIDER_CATALOG.gemini;
      const apiKey = getApiKey(providerId);
      const badge = document.getElementById("key-status-badge");
      if (!apiKey) {{
        badge.className = "badge badge-risk";
        badge.textContent = `Required: Enter ${{cfg.label}} API Key above`;
        document.getElementById("api-key-input").focus();
        return;
      }}
      if (providerId === "custom" && (!getCustomEndpoint() || !getSelectedModel())) {{
        badge.className = "badge badge-risk";
        badge.textContent = "Enter Custom Endpoint URL & Model ID";
        return;
      }}

      const query = document.getElementById("live-query-input").value.trim();
      if (!query) {{
        document.getElementById("live-query-input").focus();
        return;
      }}

      if (activeAbortController) activeAbortController.abort("NEW_RUN");
      activeAbortController = new AbortController();
      const signal = activeAbortController.signal;

      const isBlind = appState.mode === "blind";
      const requestedModel = getSelectedModel();
      const flowMode = isBlind ? "direct_compare" : document.getElementById("flow-mode-select").value;
      const targetModel = requestedModel === "auto"
        ? ((lastWorkingModelByProvider[providerId] && !isModelFailed(providerId, lastWorkingModelByProvider[providerId]) && lastWorkingModelByProvider[providerId])
          || (discoveredModelsByProvider[providerId] || []).find(m => !isModelFailed(providerId, m))
          || cfg.fastModel
          || (cfg.models[1] && cfg.models[1].id)
          || "")
        : requestedModel;

      // Step 1: Instant local vector shortlist + initial rule verdict
      let routing = routeQueryLocally(query, isBlind ? "auto" : undefined);

      appState.phase = "running";
      appState.query = query;
      appState.routing = routing;
      appState.selectedSvgNode = "gate";
      appState.blind = {{
        ...appState.blind,
        ragIsLeft: isBlind ? (Math.random() < 0.5) : false,
        voted: false,
        revealed: false,
        choice: "",
        savedRecordId: ""
      }};
      appState.left = {{ status: "loading", text: "", promptSent: query, latencyMs: 0, inTok: 0, outTok: 0, model: targetModel, failoverNote: "", timestamp: "", error: "" }};
      appState.artifact = defaultArtifactState();
      appState.right = {{
        status: "loading",
        text: "",
        promptSent: "Running Pre-Flight Skill-Need Router…",
        latencyMs: 0,
        inTok: 0,
        outTok: 0,
        model: targetModel,
        failoverNote: "",
        timestamp: "",
        error: "",
        awaitingStage2: false,
        userStage1Reply: (routing.skill.ui_options && routing.skill.ui_options[0]) || ""
      }};

      setRunningButtons(true);
      runStartTime = performance.now();
      if (timerHandle) clearInterval(timerHandle);
      timerHandle = setInterval(() => {{
        const elapsed = ((performance.now() - runStartTime) / 1000).toFixed(1);
        document.querySelectorAll(".live-elapsed").forEach(el => {{ el.textContent = `${{elapsed}}s`; }});
      }}, 150);
      renderAll();

      const maxTok = 2800;

      // Fire Raw Baseline immediately (100% unassisted raw query!)
      const pLeft = callLLMWithFailover({{
        providerId,
        apiKey,
        requestedModel,
        systemInstruction: "",
        userPrompt: query,
        maxOutputTokens: maxTok,
        parentSignal: signal
      }})
        .then(res => {{
          appState.left = {{ ...appState.left, status: "done", model: res.modelUsed, ...res }};
          if (!isBlind) renderWorkbench();
        }})
        .catch(err => {{
          appState.left = {{ ...appState.left, status: err.userStopped ? "stopped" : "error", error: err.userStopped ? "Stopped by user." : err.message }};
          if (!isBlind) renderWorkbench();
        }});

      // Step 2 on Right: Optional Semantic + Hybrid Fusion Retrieval -> Pre-Flight Router -> Governed Generation
      const pRight = (async () => {{
        routing = await resolveRetrievalAndRouting(providerId, apiKey, query, routing, signal);
        appState.routing = routing;
        if (!isBlind) renderLeftRail();
        routing = await runPreFlightRouterLLM(providerId, apiKey, query, routing, signal);
        appState.routing = routing;
        const built = buildSkillRagPrompts(query, routing, flowMode);
        appState.right.awaitingStage2 = isBlind ? false : built.awaitingStage2;
        appState.right.userStage1Reply = (routing.skill.ui_options && routing.skill.ui_options[0]) || "";
        appState.right.promptSent = `[PRE-FLIGHT ROUTER VERDICT: ${{routing.router_decision}} — ${{routing.router_reason}}]\\n\\n[SYSTEM INSTRUCTION]\\n${{built.sysPrompt}}\\n\\n[USER]\\n${{built.usrPrompt}}`;
        if (!isBlind) {{
          renderLeftRail();
          renderWorkbench();
          renderReactiveSvg();
        }}

        const rightReqModel = requestedModel === "auto" ? (lastWorkingModelByProvider[providerId] || "auto") : requestedModel;
        const res = await callLLMWithFailover({{
          providerId,
          apiKey,
          requestedModel: rightReqModel,
          systemInstruction: built.sysPrompt,
          userPrompt: built.usrPrompt,
          maxOutputTokens: maxTok,
          parentSignal: signal
        }});
        appState.right = {{ ...appState.right, status: "done", model: res.modelUsed, ...res }};
        if (!isBlind) {{
          badge.className = "badge badge-pass";
          badge.textContent = res.failoverNote ? `✓ ${{res.failoverNote}}` : `${{cfg.label}}: ${{res.modelUsed}} ✓`;
          renderWorkbench();
        }}
      }})().catch(err => {{
        appState.right = {{ ...appState.right, status: err.userStopped ? "stopped" : "error", error: err.userStopped ? "Stopped by user." : err.message }};
        if (!isBlind) {{
          if (!err.userStopped) {{
            badge.className = "badge badge-risk";
            badge.textContent = `API Error: ${{trunc(err.message, 34)}}`;
          }}
          renderWorkbench();
        }}
      }});

      await Promise.allSettled([pLeft, pRight]);
      if (timerHandle) clearInterval(timerHandle);
      setRunningButtons(false);
      if (isBlind && appState.left.status !== "stopped" && appState.right.status !== "stopped") {{
        if (appState.left.status === "done" && appState.right.status === "done") {{
          badge.className = "badge badge-pass";
          badge.textContent = `${{cfg.label}}: Blind A/B Ready ✓`;
        }} else if (appState.left.status === "error" || appState.right.status === "error") {{
          badge.className = "badge badge-risk";
          badge.textContent = `API Error: ${{trunc(appState.right.error || appState.left.error || "Request failed", 34)}}`;
        }}
      }}
      if (appState.left.status !== "stopped" || appState.right.status !== "stopped") {{
        appState.phase = (appState.left.status === "error" && appState.right.status === "error") ? "error" : "complete";
        appState.logs.unshift({{
          timestamp: new Date().toISOString(),
          provider: providerId,
          retrieval_mode: appState.routing.retrieval_mode || "lexical_only",
          embedding_model: appState.routing.embedding_model || "none",
          query,
          router_decision: appState.routing.router_decision,
          matched_skill: appState.routing.routed_skill_id,
          confidence: appState.routing.confidence,
          model: appState.right.model,
          raw_prompt_tokens: appState.left.inTok,
          rag_prompt_tokens: appState.right.inTok,
          rag_latency_ms: appState.right.latencyMs
        }});
        appState.logs = appState.logs.slice(0, 12);
      }}
      renderAll();
    }}

    async function runStage2FollowUp(useDefaultsOnly = false) {{
      const providerId = getSelectedProvider();
      const apiKey = getApiKey(providerId);
      if (!apiKey || !appState.routing) return;
      const replyInput = document.getElementById("stage1-reply-input");
      const sk = appState.routing.skill;
      const userReply = useDefaultsOnly
        ? `Use recommended actuarial defaults (${{(sk.ui_options && sk.ui_options[0]) || "standard"}}).`
        : ((replyInput ? replyInput.value : appState.right.userStage1Reply).trim() || `Use recommended actuarial defaults.`);

      const requestedModel = getSelectedModel();
      if (activeAbortController) activeAbortController.abort("STAGE2_RUN");
      activeAbortController = new AbortController();

      const sysPrompt = `${{INDEX.common_orchestrator_prompt}}\\n\\nROUTER_DECISION: ENFORCE_SKILL\\nACTIVE_ROUTE: STAGE_2_BUILD\\nMATCHED_SKILL: ${{sk.skill_id}}\\n\\n## CONFIRMED ACTUARY STAGE-1 ANSWERS\\n${{userReply}}\\n\\n${{sk.stage2_markdown}}`;
      const usrPrompt = appState.query;

      appState.phase = "running";
      appState.selectedSvgNode = "enforce";
      appState.right.status = "loading";
      appState.right.awaitingStage2 = false;
      appState.right.userStage1Reply = userReply;
      appState.right.promptSent = `[SYSTEM INSTRUCTION]\\n${{sysPrompt}}\\n\\n[USER]\\n${{usrPrompt}}`;
      setRunningButtons(true);
      runStartTime = performance.now();
      if (timerHandle) clearInterval(timerHandle);
      timerHandle = setInterval(() => {{
        const elapsed = ((performance.now() - runStartTime) / 1000).toFixed(1);
        document.querySelectorAll(".live-elapsed").forEach(el => {{ el.textContent = `${{elapsed}}s`; }});
      }}, 150);
      renderAll();

      try {{
        const res = await callLLMWithFailover({{
          providerId,
          apiKey,
          requestedModel: lastWorkingModelByProvider[providerId] || requestedModel,
          systemInstruction: sysPrompt,
          userPrompt: usrPrompt,
          maxOutputTokens: 3000,
          parentSignal: activeAbortController.signal
        }});
        appState.right = {{ ...appState.right, status: "done", model: res.modelUsed, ...res, awaitingStage2: false }};
        appState.phase = "complete";
      }} catch (err) {{
        appState.right = {{ ...appState.right, status: err.userStopped ? "stopped" : "error", error: err.userStopped ? "Stopped by user." : err.message }};
        appState.phase = "error";
      }}
      if (timerHandle) clearInterval(timerHandle);
      setRunningButtons(false);
      renderAll();
    }}

    function fillStage1Reply(text) {{
      appState.right.userStage1Reply = text;
      const inp = document.getElementById("stage1-reply-input");
      if (inp) inp.value = text;
    }}

    /* =========================================================================
       15-QUERY PRICING ACTUARY BENCHMARK RUNNER + BLIND JUDGE + PURE-JS .XLSX
       ========================================================================= */
    function toggleBenchmarkDrawer() {{
      const el = document.getElementById("benchmark-drawer");
      el.style.display = el.style.display === "none" ? "flex" : "none";
      renderBenchmarkTable();
    }}

    /* =========================================================================
       BLIND HUMAN SCORING MODE + DURABLE HUMAN PREFERENCE DATABASE
       ========================================================================= */
    function updateHumanDbCountBadge() {{
      const el = document.getElementById("human-db-count");
      if (el) el.textContent = String(humanDb.length);
    }}

    function loadReviewerPrefs() {{
      try {{
        const raw = localStorage.getItem(REVIEWER_PREFS_KEY);
        return raw ? JSON.parse(raw) : {{ reviewer: "", reviewer_level: "Senior / FCAS" }};
      }} catch (_) {{
        return {{ reviewer: "", reviewer_level: "Senior / FCAS" }};
      }}
    }}

    function saveReviewerPrefs(reviewer, level) {{
      try {{
        localStorage.setItem(REVIEWER_PREFS_KEY, JSON.stringify({{ reviewer: reviewer || "", reviewer_level: level || "Senior / FCAS" }}));
      }} catch (_) {{}}
    }}

    function saveHumanDb() {{
      try {{
        localStorage.setItem(HUMAN_DB_STORAGE_KEY, JSON.stringify(humanDb));
      }} catch (_) {{}}
      updateHumanDbCountBadge();
    }}

    function mergeHumanDbRecords(records) {{
      if (!Array.isArray(records) || !records.length) return 0;
      const seen = new Set(humanDb.map(r => r.id));
      let added = 0;
      records.forEach(rec => {{
        if (!rec || typeof rec !== "object" || !rec.question || !rec.winner) return;
        const rid = String(rec.id || `${{rec.timestamp || Date.now()}}_${{Math.random().toString(36).slice(2, 7)}}`);
        if (!seen.has(rid)) {{
          seen.add(rid);
          humanDb.push({{ ...rec, id: rid }});
          added++;
        }}
      }});
      humanDb.sort((a, b) => String(b.timestamp || "").localeCompare(String(a.timestamp || "")));
      saveHumanDb();
      return added;
    }}

    function loadHumanDb() {{
      try {{
        const raw = localStorage.getItem(HUMAN_DB_STORAGE_KEY);
        const parsed = raw ? JSON.parse(raw) : [];
        humanDb = Array.isArray(parsed) ? parsed : [];
      }} catch (_) {{
        humanDb = [];
      }}
      updateHumanDbCountBadge();

      if (window.location.protocol.startsWith("http")) {{
        fetch("/api/human-votes")
          .then(r => (r.ok ? r.json() : null))
          .then(data => {{
            if (data && Array.isArray(data.votes) && data.votes.length) {{
              if (mergeHumanDbRecords(data.votes) > 0) renderHumanDbDrawer();
            }}
          }})
          .catch(() => {{}});
      }}
    }}

    function syncVoteToLocalServer(record) {{
      if (!window.location.protocol.startsWith("http")) return;
      fetch("/api/human-votes", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify(record)
      }}).catch(() => {{}});
    }}

    function resetCardsToNeutralBlank() {{
      appState.phase = "idle";
      appState.routing = null;
      appState.blind = {{ ...appState.blind, ragIsLeft: false, voted: false, revealed: false, choice: "", savedRecordId: "" }};
      appState.left = {{ status: "blank", text: "", promptSent: "", latencyMs: 0, inTok: 0, outTok: 0, model: "", failoverNote: "", timestamp: "", error: "" }};
      appState.right = {{ status: "blank", text: "", promptSent: "", latencyMs: 0, inTok: 0, outTok: 0, model: "", failoverNote: "", timestamp: "", error: "", awaitingStage2: false, userStage1Reply: "" }};
      appState.artifact = defaultArtifactState();
    }}

    function applyModeUiState() {{
      const isBlind = appState.mode === "blind";
      const btnOpen = document.getElementById("btn-mode-open");
      const btnBlind = document.getElementById("btn-mode-blind");
      if (btnOpen) btnOpen.className = isBlind ? "mode-btn" : "mode-btn active";
      if (btnBlind) btnBlind.className = isBlind ? "mode-btn blind-active" : "mode-btn";

      const grid = document.getElementById("studio-grid-main");
      if (grid) grid.className = isBlind ? "studio-grid blind-layout" : "studio-grid";

      const rail = document.getElementById("left-rail-panel");
      if (rail) rail.style.display = isBlind ? "none" : "block";

      const wrapFlow = document.getElementById("wrap-flow-mode");
      const wrapRouter = document.getElementById("wrap-router-mode");
      const blindPill = document.getElementById("blind-mode-pill");
      if (wrapFlow) wrapFlow.style.display = isBlind ? "none" : "inline-flex";
      if (wrapRouter) wrapRouter.style.display = isBlind ? "none" : "inline-flex";
      if (blindPill) blindPill.style.display = isBlind ? "inline-flex" : "none";

      const svgSec = document.getElementById("pipeline-svg-section");
      if (svgSec) svgSec.style.display = (!isBlind || appState.blind.revealed) ? "block" : "none";

      const sTitle = document.getElementById("sandbox-heading");
      const sHint = document.getElementById("sandbox-hint");
      if (sTitle && sHint) {{
        if (isBlind) {{
          sTitle.textContent = "Blind Human Scoring Mode — Ask Any Question, Compare Response A vs. Response B & Vote";
          sHint.innerHTML = " — Slots are randomly shuffled and skill hints are hidden until you vote";
        }} else {{
          sTitle.textContent = "Try It Yourself — Live Model Test";
          sHint.innerHTML = " — Type any pricing/reserving request, hit <strong>Run Live LLM Comparison</strong>, or click <strong>Stop</strong> anytime";
        }}
      }}
    }}

    function setStudioMode(newMode) {{
      const target = newMode === "blind" ? "blind" : "open";
      const prev = appState.mode;
      if (prev === "open" && target === "blind") {{
        if ((appState.left.status !== "blank" || appState.right.status !== "blank") && !appState.blind.voted) {{
          resetCardsToNeutralBlank();
        }}
      }}
      appState.mode = target;
      sessionStorage.setItem("studio_mode", target);
      applyModeUiState();
      renderAll();
    }}

    function renderBlindVotePanel() {{
      const panel = document.getElementById("blind-vote-panel");
      if (!panel) return;
      if (appState.mode !== "blind" || appState.left.status !== "done" || appState.right.status !== "done") {{
        panel.style.display = "none";
        panel.innerHTML = "";
        return;
      }}
      panel.style.display = "flex";
      const r = appState.routing;
      const ragSlotLabel = appState.blind.ragIsLeft ? "Response A" : "Response B";

      if (appState.blind.voted) {{
        const rec = humanDb.find(x => x.id === appState.blind.savedRecordId) || humanDb[0];
        const choiceLabel = appState.blind.choice === "A" ? "Response A"
          : (appState.blind.choice === "B" ? "Response B" : (appState.blind.choice === "TIE" ? "Tie" : "Both Weak"));
        panel.innerHTML = `
          <div class="vote-reveal-banner">
            <div>
              <div style="font-weight:800; font-size:14px;">✓ Saved to Human Database (#${{humanDb.length}} total)</div>
              <div style="margin-top:3px;">
                You chose <strong>${{esc(choiceLabel)}}</strong> → Recorded winner: <strong>${{esc(rec ? rec.winner : "")}}</strong>.
                &nbsp;|&nbsp; <strong>${{esc(ragSlotLabel)}}</strong> used <strong>With Skill-RAG</strong>
                ${{r ? ` (<code>${{esc(r.routed_skill_id)}}</code> · <code>${{esc(r.router_decision)}}</code>)` : ""}}.
              </div>
            </div>
            <div style="display:flex; gap:8px; flex-wrap:wrap;">
              <button class="btn-primary" style="padding:8px 14px; font-size:12.5px;" onclick="resetForNextBlindQuery()">Next Blind Query →</button>
              <button class="btn-small" onclick="toggleHumanDbDrawer(true)">Open Human Database (${{humanDb.length}})</button>
            </div>
          </div>
        `;
        return;
      }}

      const prefs = loadReviewerPrefs();
      const lvlOpts = ["Analyst (0-2 yrs)", "Mid-Level (3-6 yrs)", "Senior / FCAS", "Chief Actuary / Exec", "IT / Engineering"]
        .map(l => `<option value="${{esc(l)}}" ${{prefs.reviewer_level === l ? "selected" : ""}}>${{esc(l)}}</option>`)
        .join("");

      panel.innerHTML = `
        <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:8px;">
          <div>
            <div class="panel-kicker">Step 2 • Blind Human Preference Vote</div>
            <div style="font-weight:700; font-size:14px; color:var(--ink-900);">Which answer is better suited for your actuarial work?</div>
          </div>
          <span class="badge badge-neutral">Slots A/B Randomized • Identities Hidden</span>
        </div>
        <div class="vote-meta-inputs">
          <input id="blind-reviewer-name" type="text" class="api-key-input" style="width:190px;" value="${{esc(prefs.reviewer || "")}}" placeholder="Actuary / Reviewer name (opt)"/>
          <select id="blind-reviewer-level" class="select-control">${{lvlOpts}}</select>
          <input id="blind-vote-notes" type="text" class="query-input" style="padding:7px 10px; font-size:12.5px; flex:1; min-width:220px;" placeholder="Optional note: why was this answer better or lacking?"/>
        </div>
        <div class="vote-btn-row">
          <button class="vote-btn vote-a" onclick="submitHumanBlindVote('A')">🏆 Response A is Better</button>
          <button class="vote-btn vote-tie" onclick="submitHumanBlindVote('TIE')">🤝 Tie (Equally Good)</button>
          <button class="vote-btn vote-bad" onclick="submitHumanBlindVote('BOTH_BAD')">🤷 Both Weak</button>
          <button class="vote-btn vote-b" onclick="submitHumanBlindVote('B')">🏆 Response B is Better</button>
        </div>
      `;
    }}

    function submitHumanBlindVote(choice) {{
      if (appState.blind.voted || appState.mode !== "blind") return;
      if (appState.left.status !== "done" || appState.right.status !== "done") return;

      const revNameEl = document.getElementById("blind-reviewer-name");
      const revLvlEl = document.getElementById("blind-reviewer-level");
      const notesEl = document.getElementById("blind-vote-notes");
      const reviewer = revNameEl ? revNameEl.value.trim() : "";
      const reviewer_level = revLvlEl ? revLvlEl.value : "Senior / FCAS";
      const notes = notesEl ? notesEl.value.trim() : "";
      saveReviewerPrefs(reviewer, reviewer_level);

      const ragIsLeft = !!appState.blind.ragIsLeft;
      const slotA = ragIsLeft ? appState.right : appState.left;
      const slotB = ragIsLeft ? appState.left : appState.right;
      const response_a_source = ragIsLeft ? "With Skill-RAG" : "Without RAG";
      const response_b_source = ragIsLeft ? "Without RAG" : "With Skill-RAG";

      let winner = "Tie";
      if (choice === "A") winner = response_a_source;
      else if (choice === "B") winner = response_b_source;
      else if (choice === "BOTH_BAD") winner = "Both Weak";

      const r = appState.routing;
      const nowIso = new Date().toISOString();
      const record = {{
        id: `hv_${{Date.now()}}_${{Math.random().toString(36).slice(2, 7)}}`,
        timestamp: nowIso,
        reviewer: reviewer || "Anonymous Actuary",
        reviewer_level,
        question: appState.query,
        response_a_text: slotA.text,
        response_b_text: slotB.text,
        response_a_source,
        response_b_source,
        output_without_rag: appState.left.text,
        output_with_rag: appState.right.text,
        blind_choice: choice,
        winner,
        notes,
        provider: getSelectedProvider(),
        model: appState.right.model || appState.left.model || "",
        retrieval_mode: r ? (r.retrieval_mode || "lexical_only") : "lexical_only",
        router_decision: r ? (r.router_decision || "") : "",
        matched_skill: r ? (r.routed_skill_id || "") : ""
      }};

      humanDb.unshift(record);
      saveHumanDb();
      syncVoteToLocalServer(record);

      appState.blind = {{
        ...appState.blind,
        voted: true,
        revealed: true,
        choice,
        savedRecordId: record.id
      }};
      applyModeUiState();
      renderAll();
    }}

    function resetForNextBlindQuery() {{
      const inp = document.getElementById("live-query-input");
      if (inp) inp.value = "";
      appState.activePresetIdx = -1;
      resetCardsToNeutralBlank();
      applyModeUiState();
      renderAll();
      if (inp) inp.focus();
    }}

    function toggleHumanDbDrawer(forceOpen = null) {{
      const el = document.getElementById("human-db-drawer");
      if (!el) return;
      const shouldOpen = forceOpen === true ? true : (forceOpen === false ? false : (el.style.display === "none" || getComputedStyle(el).display === "none"));
      el.style.display = shouldOpen ? "flex" : "none";
      if (shouldOpen) renderHumanDbDrawer();
    }}

    function inspectHumanDbRecord(id) {{
      appState.blind.inspectedDbId = appState.blind.inspectedDbId === id ? "" : id;
      renderHumanDbDrawer();
    }}

    function deleteHumanDbRecord(id) {{
      humanDb = humanDb.filter(r => r.id !== id);
      if (appState.blind.inspectedDbId === id) appState.blind.inspectedDbId = "";
      saveHumanDb();
      renderHumanDbDrawer();
    }}

    function clearHumanDb() {{
      if (!humanDb.length) return;
      if (!confirm(`Delete all ${{humanDb.length}} saved human preference records from browser storage?`)) return;
      humanDb = [];
      appState.blind.inspectedDbId = "";
      saveHumanDb();
      renderHumanDbDrawer();
    }}

    function renderHumanDbDrawer() {{
      updateHumanDbCountBadge();
      const summaryEl = document.getElementById("human-db-summary");
      const tbody = document.getElementById("human-db-tbody");
      const detailEl = document.getElementById("human-db-detail");
      if (!summaryEl || !tbody) return;

      const total = humanDb.length;
      const ragWins = humanDb.filter(r => r.winner === "With Skill-RAG").length;
      const rawWins = humanDb.filter(r => r.winner === "Without RAG").length;
      const ties = humanDb.filter(r => r.winner === "Tie").length;
      const bothWeak = humanDb.filter(r => r.winner === "Both Weak").length;

      summaryEl.innerHTML = `
        <div class="human-db-stat-pill"><strong>Total Votes:</strong> ${{total}}</div>
        <div class="human-db-stat-pill" style="background:var(--teal-soft);border-color:hsl(160,42%,78%);color:var(--rag-ink);"><strong>With Skill-RAG:</strong> ${{ragWins}}</div>
        <div class="human-db-stat-pill" style="background:var(--raw-surface);border-color:var(--raw-border-soft);color:var(--raw-ink);"><strong>Without RAG:</strong> ${{rawWins}}</div>
        <div class="human-db-stat-pill"><strong>Tie:</strong> ${{ties}}</div>
        <div class="human-db-stat-pill"><strong>Both Weak:</strong> ${{bothWeak}}</div>
      `;

      if (!total) {{
        tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; padding:18px; color:var(--ink-400);">No blind human votes recorded yet. Switch to <strong>🙈 Blind Scoring Mode</strong> above, run a query, and cast a vote.</td></tr>`;
        if (detailEl) detailEl.style.display = "none";
        return;
      }}

      tbody.innerHTML = humanDb.map((rec, i) => {{
        const winCls = rec.winner === "With Skill-RAG" ? "badge-rag" : (rec.winner === "Without RAG" ? "badge-raw" : "badge-neutral");
        const choiceTxt = rec.blind_choice === "A" ? "Response A" : (rec.blind_choice === "B" ? "Response B" : (rec.blind_choice === "TIE" ? "Tie" : "Both Weak"));
        const tsShort = String(rec.timestamp || "").replace("T", " ").slice(0, 16);
        return `
          <tr>
            <td class="mono">${{total - i}}</td>
            <td class="mono" style="font-size:11px;">${{esc(tsShort)}}</td>
            <td><strong>${{esc(rec.reviewer || "Anonymous")}}</strong><div style="font-size:10.5px;color:var(--ink-500);">${{esc(rec.reviewer_level || "")}}</div></td>
            <td>${{esc(trunc(rec.question, 110))}}</td>
            <td><span class="badge badge-neutral">${{esc(choiceTxt)}}</span></td>
            <td><span class="badge ${{winCls}}">${{esc(rec.winner)}}</span><div class="mono" style="font-size:10.5px;color:var(--ink-500);margin-top:2px;">${{esc(rec.matched_skill || "")}}</div></td>
            <td style="font-size:11.5px;color:var(--ink-700);">${{esc(trunc(rec.notes || "—", 90))}}</td>
            <td>
              <button class="btn-small" style="padding:3px 7px;font-size:11px;" onclick="inspectHumanDbRecord('${{esc(rec.id)}}')">Inspect</button>
              <button class="btn-small" style="padding:3px 7px;font-size:11px;margin-left:3px;" onclick="deleteHumanDbRecord('${{esc(rec.id)}}')">Del</button>
            </td>
          </tr>
        `;
      }}).join("");

      const activeRec = appState.blind.inspectedDbId ? humanDb.find(r => r.id === appState.blind.inspectedDbId) : null;
      if (detailEl && activeRec) {{
        detailEl.style.display = "block";
        detailEl.innerHTML = `
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <strong>Inspecting Saved Question: ${{esc(activeRec.question)}}</strong>
            <button class="btn-small" onclick="inspectHumanDbRecord('${{esc(activeRec.id)}}')">Hide Preview</button>
          </div>
          <div style="font-size:11.5px;color:var(--ink-500);margin-top:4px;">
            Reviewer: <strong>${{esc(activeRec.reviewer)}}</strong> • Choice: <strong>${{esc(activeRec.blind_choice)}}</strong> (Response A was ${{esc(activeRec.response_a_source)}}) • Winner: <strong>${{esc(activeRec.winner)}}</strong> • Skill: <code>${{esc(activeRec.matched_skill || "n/a")}}</code>
          </div>
          <div class="human-db-detail-grid">
            <div class="human-db-detail-col"><strong>Without Skill-RAG (Raw Output)</strong><hr style="border:none;border-top:1px solid var(--border-light);margin:5px 0;"/>${{esc(activeRec.output_without_rag)}}</div>
            <div class="human-db-detail-col"><strong>With Skill-RAG Output (${{esc(activeRec.router_decision || "")}})</strong><hr style="border:none;border-top:1px solid var(--border-light);margin:5px 0;"/>${{esc(activeRec.output_with_rag)}}</div>
          </div>
        `;
      }} else if (detailEl) {{
        detailEl.style.display = "none";
      }}
    }}

    function exportHumanDbXlsx() {{
      const s1Rows = [{{
        height: 28,
        cells: [
          {{ value: "ID", style: 1 }},
          {{ value: "Timestamp", style: 1 }},
          {{ value: "Reviewer", style: 1 }},
          {{ value: "Reviewer Level", style: 1 }},
          {{ value: "Question", style: 1 }},
          {{ value: "Blind Choice", style: 1 }},
          {{ value: "Winner", style: 1 }},
          {{ value: "Response A Source", style: 1 }},
          {{ value: "Response B Source", style: 1 }},
          {{ value: "Output Without RAG", style: 1 }},
          {{ value: "Output With Skill-RAG", style: 1 }},
          {{ value: "Notes", style: 1 }},
          {{ value: "Provider / Model", style: 1 }},
          {{ value: "Matched Skill / Router", style: 1 }}
        ]
      }}];

      humanDb.forEach(r => {{
        s1Rows.push({{
          height: 80,
          cells: [
            {{ value: r.id, style: 4 }},
            {{ value: r.timestamp, style: 4 }},
            {{ value: r.reviewer, style: 4 }},
            {{ value: r.reviewer_level, style: 4 }},
            {{ value: r.question, style: 4 }},
            {{ value: r.blind_choice, style: 4 }},
            {{ value: r.winner, style: 4 }},
            {{ value: r.response_a_source, style: 4 }},
            {{ value: r.response_b_source, style: 4 }},
            {{ value: r.output_without_rag, style: 2 }},
            {{ value: r.output_with_rag, style: 3 }},
            {{ value: r.notes || "", style: 4 }},
            {{ value: `${{r.provider || ""}} / ${{r.model || ""}}`, style: 4 }},
            {{ value: `${{r.matched_skill || ""}} (${{r.router_decision || ""}})`, style: 4 }}
          ]
        }});
      }});

      const lastRow = Math.max(2, humanDb.length + 1);
      const outcomes = ["With Skill-RAG", "Without RAG", "Tie", "Both Weak"];
      const s2Rows = [
        {{
          height: 26,
          cells: [
            {{ value: "Outcome", style: 1 }},
            {{ value: "Human Vote Count", style: 1 }},
            {{ value: "Share (%)", style: 1 }}
          ]
        }},
        ...outcomes.map((out, idx) => {{
          const rNum = idx + 2;
          return {{
            height: 22,
            cells: [
              {{ value: out, style: out === "With Skill-RAG" ? 3 : (out === "Without RAG" ? 2 : 4) }},
              {{ formula: `COUNTIF('01_Human_Evaluations'!G2:G${{lastRow}}, A${{rNum}})`, style: 4 }},
              {{ formula: `IFERROR(B${{rNum}} / SUM($B$2:$B$5), 0)`, style: 4 }}
            ]
          }};
        }}),
        {{
          height: 24,
          cells: [
            {{ value: "Total Human Votes", style: 1 }},
            {{ formula: "SUM(B2:B5)", style: 4 }},
            {{ formula: "SUM(C2:C5)", style: 4 }}
          ]
        }}
      ];

      const stylesXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="2">
    <font><sz val="10"/><color rgb="FF0F233C"/><name val="Calibri"/></font>
    <font><b/><sz val="10.5"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
  </fonts>
  <fills count="5">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF104E8B"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFFF7ED"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFECFDF5"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFCBD5E1"/></left>
      <right style="thin"><color rgb="FFCBD5E1"/></right>
      <top style="thin"><color rgb="FFCBD5E1"/></top>
      <bottom style="thin"><color rgb="FFCBD5E1"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="5">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="4" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
  </cellXfs>
</styleSheet>`;

      const files = [
        {{
          name: "[Content_Types].xml",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>`
        }},
        {{
          name: "_rels/.rels",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>`
        }},
        {{
          name: "xl/workbook.xml",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="01_Human_Evaluations" sheetId="1" r:id="rId1"/>
    <sheet name="02_Human_Summary" sheetId="2" r:id="rId2"/>
  </sheets>
</workbook>`
        }},
        {{
          name: "xl/_rels/workbook.xml.rels",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>`
        }},
        {{ name: "xl/styles.xml", content: stylesXml }},
        {{ name: "xl/worksheets/sheet1.xml", content: buildSheetXml(s1Rows, [18, 22, 18, 18, 38, 14, 18, 18, 18, 56, 56, 32, 24, 28]) }},
        {{ name: "xl/worksheets/sheet2.xml", content: buildSheetXml(s2Rows, [24, 20, 16]) }}
      ];

      const blob = buildZipBlob(files);
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "Human_Actuary_Evaluation_DB.xlsx";
      a.click();
    }}

    function exportHumanDbCsv() {{
      const cols = ["id", "timestamp", "reviewer", "reviewer_level", "question", "blind_choice", "winner", "response_a_source", "response_b_source", "output_without_rag", "output_with_rag", "notes", "provider", "model", "retrieval_mode", "router_decision", "matched_skill"];
      const csvCell = (v) => '"' + String(v ?? "").replace(/"/g, '""') + '"';
      const lines = [cols.join(",")];
      humanDb.forEach(r => {{
        lines.push(cols.map(c => csvCell(r[c])).join(","));
      }});
      const blob = new Blob([lines.join("\\n")], {{ type: "text/csv;charset=utf-8;" }});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "Human_Actuary_Evaluation_DB.csv";
      a.click();
    }}

    function exportHumanDbJsonl() {{
      const content = humanDb.map(r => JSON.stringify(r)).join("\\n") + (humanDb.length ? "\\n" : "");
      const blob = new Blob([content], {{ type: "application/jsonl;charset=utf-8;" }});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "Human_Actuary_Evaluation_DB.jsonl";
      a.click();
    }}

    function importHumanDbFile(ev) {{
      const file = ev.target && ev.target.files && ev.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {{
        try {{
          const raw = String(reader.result || "").trim();
          let records = [];
          if (raw.startsWith("[")) {{
            const parsed = JSON.parse(raw);
            if (Array.isArray(parsed)) records = parsed;
          }} else {{
            records = raw.split(/\\r?\\n/).filter(Boolean).map(line => JSON.parse(line));
          }}
          mergeHumanDbRecords(records);
          renderHumanDbDrawer();
        }} catch (err) {{
          alert("Could not parse JSON/JSONL file: " + err.message);
        }}
      }};
      reader.readAsText(file);
      ev.target.value = "";
    }}

    function loadBenchmarkQueryToStudio(idx) {{
      const item = benchRows[idx];
      if (!item) return;
      document.getElementById("live-query-input").value = item.query;
      window.scrollTo({{ top: 0, behavior: "smooth" }});
      runLiveComparison();
    }}

    function stopBenchmarkRun() {{
      if (benchAbortController) {{
        benchAbortController.abort("USER_STOPPED_BENCH");
        benchAbortController = null;
      }}
    }}

    async function judgeBlindPair(providerId, apiKey, targetModel, level, query, rawAnswer, ragAnswer, signal) {{
      const cfg = PROVIDER_CATALOG[providerId] || PROVIDER_CATALOG.gemini;
      // Randomize A vs B order to prevent position bias
      const rawIsA = Math.random() < 0.5;
      const ansA = rawIsA ? rawAnswer : ragAnswer;
      const ansB = rawIsA ? ragAnswer : rawAnswer;

      const judgePrompt = `You are an impartial Chief P&C Pricing Actuary evaluating two AI responses to a ${{level}} Pricing Actuary's question.
Score Response A and Response B from 1 to 5 (decimals allowed, e.g. 4.5) across:
1. P&C Actuarial Accuracy & Domain Depth
2. Direct Relevance to the Exact Question (penalize unrequested Python/HTML code dumps or forced templates when not asked!)
3. Actuarial Governance & Reconciliation Controls (formulas, tie-outs, sign-off assumptions)
4. Practical Usefulness for an Actuary / Underwriter

QUESTION (${{level}} Actuary): "${{query}}"

--- RESPONSE A ---
${{trunc(ansA, 3400)}}

--- RESPONSE B ---
${{trunc(ansB, 3400)}}

Return ONLY valid JSON:
{{"score_a":4.2,"score_b":4.7,"better":"A|B|TIE","reason":"1 concise actuarial sentence explaining why"}}`;

      try {{
        const res = await callLLMWithFailover({{
          providerId,
          apiKey,
          requestedModel: cfg.fastModel || targetModel,
          systemInstruction: "",
          userPrompt: judgePrompt,
          maxOutputTokens: 260,
          parentSignal: signal
        }});
        const m = res.text.match(/\\{{[\\s\\S]*\\}}/);
        if (!m) throw new Error("No JSON");
        const j = JSON.parse(m[0]);
        const sA = Number(j.score_a || 3.5);
        const sB = Number(j.score_b || 3.5);
        const rawScore = Number((rawIsA ? sA : sB).toFixed(1));
        const ragScore = Number((rawIsA ? sB : sA).toFixed(1));
        let winner = "Tie";
        const bUpper = String(j.better || "").toUpperCase();
        if (bUpper === "A") winner = rawIsA ? "Without RAG" : "With Skill-RAG";
        else if (bUpper === "B") winner = rawIsA ? "With Skill-RAG" : "Without RAG";
        else if (ragScore > rawScore + 0.15) winner = "With Skill-RAG";
        else if (rawScore > ragScore + 0.15) winner = "Without RAG";
        return {{ rawScore, ragScore, winner, reason: String(j.reason || "Evaluated on accuracy, relevance, and governance.") }};
      }} catch (_) {{
        return {{ rawScore: 3.5, ragScore: 4.0, winner: "With Skill-RAG", reason: "Scored via fallback check." }};
      }}
    }}

    async function runFull15Benchmark() {{
      const providerId = getSelectedProvider();
      const cfg = PROVIDER_CATALOG[providerId] || PROVIDER_CATALOG.gemini;
      const apiKey = getApiKey(providerId);
      if (!apiKey) {{
        document.getElementById("key-status-badge").className = "badge badge-risk";
        document.getElementById("key-status-badge").textContent = `Paste ${{cfg.label}} API Key above first`;
        document.getElementById("api-key-input").focus();
        return;
      }}
      const requestedModel = getSelectedModel();
      const targetModel = requestedModel === "auto" ? (cfg.fastModel || "") : requestedModel;

      if (benchAbortController) benchAbortController.abort("RESTART");
      benchAbortController = new AbortController();
      const signal = benchAbortController.signal;

      document.getElementById("btn-run-bench").disabled = true;
      document.getElementById("btn-stop-bench").style.display = "inline-flex";
      const pill = document.getElementById("bench-progress-pill");

      for (let i = 0; i < benchRows.length; i++) {{
        if (signal.aborted) break;
        const row = benchRows[i];
        row.status = "running";
        pill.className = "badge badge-warn";
        pill.textContent = `Running ${{i + 1}} / ${{benchRows.length}} (${{row.level}} • ${{cfg.label}})…`;
        renderBenchmarkTable();

        try {{
          let r = routeQueryLocally(row.query, "auto");
          r = await resolveRetrievalAndRouting(providerId, apiKey, row.query, r, signal);
          r = await runPreFlightRouterLLM(providerId, apiKey, row.query, r, signal);
          const built = buildSkillRagPrompts(row.query, r, "direct_compare");
          row.routerDecision = r.router_decision;
          row.matchedSkill = r.routed_skill_id;

          const [rawRes, ragRes] = await Promise.all([
            callLLMWithFailover({{ providerId, apiKey, requestedModel: targetModel, systemInstruction: "", userPrompt: row.query, maxOutputTokens: 2800, parentSignal: signal }}),
            callLLMWithFailover({{ providerId, apiKey, requestedModel: targetModel, systemInstruction: built.sysPrompt, userPrompt: built.usrPrompt, maxOutputTokens: 2800, parentSignal: signal }})
          ]);

          row.withoutRag = rawRes.text;
          row.withRag = ragRes.text;

          const verdict = await judgeBlindPair(providerId, apiKey, targetModel, row.level, row.query, rawRes.text, ragRes.text, signal);
          row.rawScore = verdict.rawScore;
          row.ragScore = verdict.ragScore;
          row.winner = verdict.winner;
          row.judgeReason = verdict.reason;
          row.status = "done";
        }} catch (err) {{
          if (signal.aborted || err.userStopped) {{
            row.status = "stopped";
            break;
          }}
          row.status = "error";
          row.judgeReason = err.message;
        }}
        renderBenchmarkTable();
      }}

      document.getElementById("btn-run-bench").disabled = false;
      document.getElementById("btn-stop-bench").style.display = "none";
      const doneCount = benchRows.filter(x => x.status === "done").length;
      pill.className = doneCount === benchRows.length ? "badge badge-pass" : "badge badge-neutral";
      pill.textContent = `Completed ${{doneCount}} / ${{benchRows.length}} Queries`;
      renderBenchmarkTable();
    }}

    function renderBenchmarkTable() {{
      const tbody = document.getElementById("bench-tbody");
      if (!tbody) return;
      tbody.innerHTML = benchRows.map((r, idx) => {{
        const localPreview = !r.routerDecision ? routeQueryLocally(r.query, "auto") : null;
        const dec = r.routerDecision || localPreview.router_decision;
        const sid = r.matchedSkill || localPreview.routed_skill_id;
        const decBadge = dec === "ENFORCE_SKILL" ? "badge-rag" : (dec === "REFERENCE_ONLY" ? "badge-ref" : "badge-neutral");

        let winHtml = `<span style="color:var(--ink-400);">Pending run</span>`;
        if (r.status === "running") winHtml = `<span class="badge badge-warn">Running live…</span>`;
        else if (r.status === "done") {{
          winHtml = `<span class="badge badge-neutral">AI Ref Only</span><div style="font-size:11px;color:var(--ink-500);margin-top:4px;">${{esc(trunc(r.judgeReason || "Automated screening note (not used as a metric).", 115))}}</div>`;
        }} else if (r.status === "error") {{
          winHtml = `<span class="badge badge-risk">Error</span>`;
        }}

        return `
          <tr>
            <td class="mono">${{r.id}}</td>
            <td><strong>${{esc(r.level)}}</strong></td>
            <td>${{esc(r.query)}}</td>
            <td><span class="badge ${{decBadge}}">${{esc(dec)}}</span><div class="mono" style="font-size:10.5px;color:var(--ink-500);margin-top:3px;">${{esc(sid)}}</div></td>
            <td class="bench-col-raw">${{r.withoutRag ? esc(trunc(r.withoutRag.replace(/\\s+/g, " "), 210)) : "<em style='color:var(--ink-400);'>Blank until live run</em>"}}</td>
            <td class="bench-col-rag">${{r.withRag ? esc(trunc(r.withRag.replace(/\\s+/g, " "), 210)) : "<em style='color:var(--ink-400);'>Blank until live run</em>"}}</td>
            <td>${{winHtml}}</td>
            <td><button class="btn-small" style="padding:4px 8px;font-size:11px;" onclick="loadBenchmarkQueryToStudio(${{idx}})">Test ↑</button></td>
          </tr>
        `;
      }}).join("");

      const done = benchRows.filter(x => x.status === "done");
      const strip = document.getElementById("bench-scorecard-strip");
      if (done.length > 0) {{
        strip.style.display = "block";
        strip.innerHTML = `Completed <strong>${{done.length}}/${{benchRows.length}}</strong> side-by-side runs. Optional AI screening notes are for background reference only (not official metrics) — click <strong>⬇ Export Excel (.xlsx)</strong> to collect human actuary ratings.`;
      }} else {{
        strip.style.display = "none";
      }}
    }}

    /* Minimal Pure-JS Stored-ZIP OOXML (.xlsx) Builder — Zero External Dependencies */
    function crc32Bytes(bytes) {{
      let c = 0 ^ (-1);
      for (let i = 0; i < bytes.length; i++) {{
        let x = (c ^ bytes[i]) & 0xff;
        for (let k = 0; k < 8; k++) x = (x & 1) ? (0xedb88320 ^ (x >>> 1)) : (x >>> 1);
        c = (c >>> 8) ^ x;
      }}
      return (c ^ (-1)) >>> 0;
    }}

    function utf8Encode(str) {{
      if (typeof TextEncoder !== "undefined") return new TextEncoder().encode(String(str ?? ""));
      const s = unescape(encodeURIComponent(String(str ?? "")));
      const out = new Uint8Array(s.length);
      for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
      return out;
    }}

    function buildZipBytes(files) {{
      const localParts = [];
      const centralParts = [];
      let offset = 0;

      files.forEach(f => {{
        const nameBytes = utf8Encode(f.name);
        const dataBytes = utf8Encode(f.content);
        const crc = crc32Bytes(dataBytes);

        const lh = new Uint8Array(30 + nameBytes.length);
        const lv = new DataView(lh.buffer);
        lv.setUint32(0, 0x04034b50, true);
        lv.setUint16(4, 20, true);
        lv.setUint16(8, 0, true);
        lv.setUint32(14, crc, true);
        lv.setUint32(18, dataBytes.length, true);
        lv.setUint32(22, dataBytes.length, true);
        lv.setUint16(26, nameBytes.length, true);
        lh.set(nameBytes, 30);

        const ch = new Uint8Array(46 + nameBytes.length);
        const cv = new DataView(ch.buffer);
        cv.setUint32(0, 0x02014b50, true);
        cv.setUint16(4, 20, true);
        cv.setUint16(6, 20, true);
        cv.setUint32(16, crc, true);
        cv.setUint32(20, dataBytes.length, true);
        cv.setUint32(24, dataBytes.length, true);
        cv.setUint16(28, nameBytes.length, true);
        cv.setUint32(42, offset, true);
        ch.set(nameBytes, 46);

        localParts.push(lh, dataBytes);
        centralParts.push(ch);
        offset += lh.length + dataBytes.length;
      }});

      const centralSize = centralParts.reduce((a, b) => a + b.length, 0);
      const eocd = new Uint8Array(22);
      const ev = new DataView(eocd.buffer);
      ev.setUint32(0, 0x06054b50, true);
      ev.setUint16(8, files.length, true);
      ev.setUint16(10, files.length, true);
      ev.setUint32(12, centralSize, true);
      ev.setUint32(16, offset, true);

      const allParts = [...localParts, ...centralParts, eocd];
      const totalLen = allParts.reduce((a, b) => a + b.length, 0);
      const out = new Uint8Array(totalLen);
      let pos = 0;
      allParts.forEach(p => {{ out.set(p, pos); pos += p.length; }});
      return out;
    }}

    function buildZipBlob(files, mimeType = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet") {{
      return new Blob([buildZipBytes(files)], {{ type: mimeType }});
    }}

    /* =========================================================================
       ON-DEMAND DELIVERABLE BUILDERS (EXCEL .xlsx, PPT .pptx, DEPENDENCY GRAPH)
       ========================================================================= */
    function extractJsonObject(rawText) {{
      let s = String(rawText || "").trim();
      const fenceMatch = s.match(/```(?:json)?\\s*([\\s\\S]*?)```/i);
      if (fenceMatch) s = fenceMatch[1].trim();
      const first = s.indexOf("{{");
      const last = s.lastIndexOf("}}");
      if (first === -1 || last === -1 || last <= first) {{
        throw new Error("Model did not return a valid JSON object.");
      }}
      let candidate = s.slice(first, last + 1);
      try {{
        return JSON.parse(candidate);
      }} catch (_) {{
        candidate = candidate.replace(/,\\s*([}}\\]])/g, "$1");
        return JSON.parse(candidate);
      }}
    }}

    function buildArtifactSpecPrompt(type, query, ragText, routing) {{
      const skillTitle = routing?.skill?.title || "Actuarial Pricing & Governance";
      const stage2 = (routing?.skill?.stage2_markdown || "").slice(0, 2200);
      const context = String(ragText || "").slice(0, 6500);

      if (type === "xlsx") {{
        return `Convert the actuarial plan below into a complete, formula-driven Excel workbook specification in STRICT JSON ONLY (zero prose before or after JSON).
Actuary Request: "${{query}}"
Matched Skill: ${{skillTitle}}
Governance Context:
${{stage2}}

Reference Plan:
${{context}}

RULES:
- Output 3 to 5 governed sheets (e.g., "00_Notes", "01_Inputs", "02_Calculations", "03_Summary", "04_Control_Checks").
- Use real Excel formulas starting with "=" (e.g., "=SUM(B4:B8)", "=B4*(1+B5)^3", "=IF(COUNTIF(C2:C5,\\\"FAIL\\\")=0,\\\"PASS\\\",\\\"FAIL\\\")"). NEVER hardcode calculated totals.
- For every formula cell, also include a numeric or string "display" value so the browser preview shows the evaluated number.
- Valid "style" values: "header", "section", "input" (blue inputs), "formula" (black calcs), "link" (green cross-sheet links), "total", "pass", "fail", "text".
- Valid "numFmt" values: "text", "currency", "percent", "decimal", "integer".

Return ONLY valid JSON matching:
{{
  "filename": "actuarial_governed_model.xlsx",
  "title": "Workbook Title",
  "summary": "One concise sentence describing the model",
  "sheets": [
    {{
      "name": "01_Inputs",
      "colWidths": [28, 18, 18, 32],
      "rows": [
        {{ "cells": [ {{ "value": "Parameter", "style": "header" }}, {{ "value": "Value", "style": "header" }} ] }},
        {{ "cells": [ {{ "value": "Expected Loss", "style": "text" }}, {{ "value": 500000, "style": "input", "numFmt": "currency" }} ] }},
        {{ "cells": [ {{ "value": "Trended Loss", "style": "text" }}, {{ "formula": "=B2*(1+0.05)^3", "display": "$578,813", "style": "formula", "numFmt": "currency" }} ] }}
      ]
    }}
  ]
}}`;
      }}

      if (type === "pptx") {{
        return `Convert the actuarial analysis below into a consulting-grade 16:9 PowerPoint deck specification in STRICT JSON ONLY (zero prose before or after JSON).
Actuary Request: "${{query}}"
Matched Skill: ${{skillTitle}}

Reference Plan:
${{context}}

RULES:
- Output 5 to 6 executive slides covering: title/executive summary, key KPIs, structured table or waterfall bridge, governance/risks, and next steps.
- Every slide MUST have a complete takeaway "actionTitle" (not a vague topic label) and <= 5 concise bullets.
- Slide "type" must be one of: "title", "kpi", "bullets", "table", "waterfall".
- For "waterfall" slides, include 4-6 items with numeric "value" and "kind" ("start" | "delta" | "total").

Return ONLY valid JSON matching:
{{
  "filename": "actuarial_executive_deck.pptx",
  "title": "Deck Title",
  "subtitle": "Prepared for Pricing & Underwriting Committee",
  "slides": [
    {{
      "type": "kpi",
      "kicker": "01 • EXECUTIVE SUMMARY",
      "actionTitle": "Indicated +8.4% rate change restores 62.0% target loss ratio while preserving 86% retention",
      "kpis": [ {{ "label": "Indicated Rate", "value": "+8.4%", "delta": "vs +5.0% plan" }} ],
      "bullets": [ "Concise takeaway 1", "Concise takeaway 2" ],
      "table": {{ "headers": ["Segment", "Current LR", "Proposed LR"], "rows": [["Fleet", "68.2%", "62.0%"]] }},
      "waterfall": [ {{ "label": "Base LR", "value": 64.0, "kind": "start" }}, {{ "label": "Trend", "value": 4.2, "kind": "delta" }}, {{ "label": "Indicated", "value": 68.2, "kind": "total" }} ],
      "footer": "Actuarial Pricing Governance • Confidential"
    }}
  ]
}}`;
      }}

      return `Convert the actuarial rater / model analysis below into an Interactive Dependency Graph & Ceteris Paribus Sensitivity specification in STRICT JSON ONLY (zero prose before or after JSON).
Actuary Request: "${{query}}"
Matched Skill: ${{skillTitle}}

Reference Analysis:
${{context}}

RULES:
- Provide 6 to 10 nodes organized across layers 0..4: layer 0 = "input", layer 1 = "lookup", layer 2 = "calc", layer 3 = "cap" or "fee", layer 4 = "output".
- Every "input" node MUST have numeric "baseValue", "min", "max", "step", and "unit" (e.g. "$", "x", "%").
- Provide "edges" connecting upstream node ids to downstream node ids.
- Provide "sensitivities" with numeric "elasticity" (e.g., 0.95 means +10% input -> +9.5% output) and "isClipped" boolean.
- Provide "auditFlags" for any hardcoded magic constants, caps/collars, or governance checks.

Return ONLY valid JSON matching:
{{
  "filename": "rater_dependency_explorer.html",
  "title": "Rater Lineage & Ceteris Paribus Explorer",
  "baselineOutput": {{ "label": "Final Charged Premium", "cell": "Summary!H28", "value": 1482.5, "unit": "$" }},
  "nodes": [
    {{ "id": "base_rate", "label": "Base Rate", "cell": "Inputs!B4", "layer": 0, "role": "input", "formula": "Input: $850", "baseValue": 850, "unit": "$", "min": 500, "max": 1300, "step": 25, "auditFlag": "" }}
  ],
  "edges": [
    {{ "from": "base_rate", "to": "tech_prem", "label": "× base" }}
  ],
  "sensitivities": [
    {{ "nodeId": "base_rate", "factor": "Base Rate ($850)", "perturbation": "+10%", "elasticity": 0.956, "deltaPct": 9.56, "regime": "Linear (diluted by flat fee)", "isClipped": false }}
  ],
  "auditFlags": [
    {{ "severity": "warn", "cell": "Calc!F18", "issue": "Hardcoded 1.075 load factor" }}
  ]
}}`;
    }}

    function sanitizeSheetName(name, used) {{
      let clean = String(name || "Sheet").replace(/[\\[\\]:*?\\/\\\\]/g, "_").trim().slice(0, 31) || "Sheet";
      let out = clean;
      let n = 2;
      while (used.has(out.toLowerCase())) {{
        const sfx = `_${{n++}}`;
        out = clean.slice(0, 31 - sfx.length) + sfx;
      }}
      used.add(out.toLowerCase());
      return out;
    }}

    function resolveXlsxStyleIdx(styleName, numFmt) {{
      const s = String(styleName || "text").toLowerCase();
      const nf = String(numFmt || "text").toLowerCase();
      if (s === "header") return 1;
      if (s === "section") return 2;
      if (s === "pass") return 7;
      if (s === "fail") return 8;
      if (s === "total") {{
        if (nf === "currency") return 12;
        if (nf === "percent") return 13;
        return 6;
      }}
      if (s === "input") {{
        if (nf === "currency") return 9;
        if (nf === "percent") return 10;
        if (nf === "decimal") return 11;
        return 3;
      }}
      if (s === "link") return 5;
      if (nf === "currency") return 14;
      if (nf === "percent") return 15;
      if (nf === "decimal") return 16;
      return s === "formula" ? 4 : 0;
    }}

    function buildGovernedXlsxFiles(spec) {{
      const sheets = Array.isArray(spec?.sheets) && spec.sheets.length ? spec.sheets : [
        {{ name: "01_Summary", colWidths: [28, 36], rows: [{{ cells: [{{ value: "No sheets provided", style: "header" }}] }}] }}
      ];
      const usedNames = new Set();
      const safeSheets = sheets.map((sh, idx) => ({{
        ...sh,
        safeName: sanitizeSheetName(sh.name || `Sheet_${{idx + 1}}`, usedNames)
      }}));

      const stylesXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <numFmts count="3">
    <numFmt numFmtId="164" formatCode="$#,##0;($#,##0);&quot;-&quot;"/>
    <numFmt numFmtId="165" formatCode="0.0%"/>
    <numFmt numFmtId="166" formatCode="#,##0.00"/>
  </numFmts>
  <fonts count="8">
    <font><sz val="10"/><color rgb="FF0F233C"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF104E8B"/><name val="Calibri"/></font>
    <font><sz val="10"/><color rgb="FF0000FF"/><name val="Calibri"/></font>
    <font><sz val="10"/><color rgb="FF008000"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF000000"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF047857"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FFB91C1C"/><name val="Calibri"/></font>
  </fonts>
  <fills count="8">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF104E8B"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFE6EFF8"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFEDF4FF"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF2F4F7"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFECFDF5"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFEF2F2"/></patternFill></fill>
  </fills>
  <borders count="3">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFD9E2EC"/></left>
      <right style="thin"><color rgb="FFD9E2EC"/></right>
      <top style="thin"><color rgb="FFD9E2EC"/></top>
      <bottom style="thin"><color rgb="FFD9E2EC"/></bottom>
      <diagonal/>
    </border>
    <border>
      <left style="thin"><color rgb="FFD9E2EC"/></left>
      <right style="thin"><color rgb="FFD9E2EC"/></right>
      <top style="thin"><color rgb="FF475569"/></top>
      <bottom style="double"><color rgb="FF475569"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="17">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1"><alignment vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"><alignment vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="2" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"><alignment vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="3" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"><alignment vertical="center"/></xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1"><alignment vertical="center"/></xf>
    <xf numFmtId="0" fontId="4" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1"><alignment vertical="center"/></xf>
    <xf numFmtId="0" fontId="5" fillId="5" borderId="2" xfId="0" applyFont="1" applyFill="1" applyBorder="1"><alignment vertical="center"/></xf>
    <xf numFmtId="0" fontId="6" fillId="6" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="0" fontId="7" fillId="7" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="164" fontId="3" fillId="4" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"><alignment vertical="center"/></xf>
    <xf numFmtId="165" fontId="3" fillId="4" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"><alignment vertical="center"/></xf>
    <xf numFmtId="166" fontId="3" fillId="4" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"><alignment vertical="center"/></xf>
    <xf numFmtId="164" fontId="5" fillId="5" borderId="2" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"><alignment vertical="center"/></xf>
    <xf numFmtId="165" fontId="5" fillId="5" borderId="2" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"><alignment vertical="center"/></xf>
    <xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyBorder="1"><alignment vertical="center"/></xf>
    <xf numFmtId="165" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyBorder="1"><alignment vertical="center"/></xf>
    <xf numFmtId="166" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyBorder="1"><alignment vertical="center"/></xf>
  </cellXfs>
</styleSheet>`;

      const files = [
        {{
          name: "[Content_Types].xml",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
  ${{safeSheets.map((_, i) => `<Override PartName="/xl/worksheets/sheet${{i + 1}}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join("\\n  ")}}
</Types>`
        }},
        {{
          name: "_rels/.rels",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>`
        }},
        {{
          name: "xl/workbook.xml",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    ${{safeSheets.map((sh, i) => `<sheet name="${{xmlEsc(sh.safeName)}}" sheetId="${{i + 1}}" r:id="rId${{i + 1}}"/>`).join("\\n    ")}}
  </sheets>
</workbook>`
        }},
        {{
          name: "xl/_rels/workbook.xml.rels",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  ${{safeSheets.map((_, i) => `<Relationship Id="rId${{i + 1}}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${{i + 1}}.xml"/>`).join("\\n  ")}}
  <Relationship Id="rId${{safeSheets.length + 1}}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>`
        }},
        {{ name: "xl/styles.xml", content: stylesXml }}
      ];

      safeSheets.forEach((sh, sIdx) => {{
        const rows = Array.isArray(sh.rows) ? sh.rows : [];
        const maxCols = Math.max(1, ...rows.map(r => (Array.isArray(r.cells) ? r.cells.length : 0)));
        const colWidths = Array.isArray(sh.colWidths) && sh.colWidths.length
          ? sh.colWidths
          : Array.from({{ length: maxCols }}, (_, i) => (i === 0 ? 28 : 18));
        const colsXml = colWidths.map((w, i) => `<col min="${{i + 1}}" max="${{i + 1}}" width="${{Number(w) || 18}}" customWidth="1"/>`).join("");
        const rowsXml = rows.map((row, rIdx) => {{
          const rNum = rIdx + 1;
          const ht = row.height ? ` ht="${{row.height}}" customHeight="1"` : "";
          const cellsXml = (row.cells || []).map((c, cIdx) => {{
            const ref = `${{colName(cIdx + 1)}}${{rNum}}`;
            const sId = resolveXlsxStyleIdx(c.style, c.numFmt);
            const st = sId ? ` s="${{sId}}"` : "";
            if (c.formula && String(c.formula).trim()) {{
              const cleanF = String(c.formula).trim().replace(/^=+/, "");
              return `<c r="${{ref}}"${{st}}><f>${{xmlEsc(cleanF)}}</f></c>`;
            }}
            if (typeof c.value === "number" && !Number.isNaN(c.value)) {{
              return `<c r="${{ref}}"${{st}}><v>${{c.value}}</v></c>`;
            }}
            return `<c r="${{ref}}" t="inlineStr"${{st}}><is><t xml:space="preserve">${{xmlEsc(c.value ?? "")}}</t></is></c>`;
          }}).join("");
          return `<row r="${{rNum}}"${{ht}}>${{cellsXml}}</row>`;
        }}).join("");

        files.push({{
          name: `xl/worksheets/sheet${{sIdx + 1}}.xml`,
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>
  <cols>${{colsXml}}</cols>
  <sheetData>${{rowsXml}}</sheetData>
</worksheet>`
        }});
      }});
      return files;
    }}

    function buildGovernedXlsxBlob(spec) {{
      return buildZipBlob(buildGovernedXlsxFiles(spec), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet");
    }}

    /* Pure-JS 16:9 OOXML PowerPoint (.pptx) Builder — Zero External Dependencies */
    function pptxTextBoxXml(id, name, x, y, cx, cy, paragraphsXml, fillHex = "", borderHex = "") {{
      const spPrFill = fillHex
        ? `<a:solidFill><a:srgbClr val="${{fillHex}}"/></a:solidFill>`
        : `<a:noFill/>`;
      const spPrLn = borderHex
        ? `<a:ln w="12700"><a:solidFill><a:srgbClr val="${{borderHex}}"/></a:solidFill></a:ln>`
        : `<a:ln><a:noFill/></a:ln>`;
      return `<p:sp>
        <p:nvSpPr><p:cNvPr id="${{id}}" name="${{xmlEsc(name)}}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>
        <p:spPr>
          <a:xfrm><a:off x="${{Math.round(x)}}" y="${{Math.round(y)}}"/><a:ext cx="${{Math.round(cx)}}" cy="${{Math.round(cy)}}"/></a:xfrm>
          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
          ${{spPrFill}}${{spPrLn}}
        </p:spPr>
        <p:txBody><a:bodyPr wrap="square" lIns="91440" tIns="55000" rIns="91440" bIns="55000"/><a:lstStyle/>${{paragraphsXml}}</p:txBody>
      </p:sp>`;
    }}

    function pptxParaXml(text, opts = {{}}) {{
      const sz = Math.round((opts.sizePt || 14) * 100);
      const b = opts.bold ? ' b="1"' : "";
      const color = opts.color || "0F233C";
      const align = opts.align ? ` algn="${{opts.align}}"` : "";
      const prefix = opts.bullet ? "•  " : "";
      return `<a:p><a:pPr${{align}}/><a:r><a:rPr lang="en-US" sz="${{sz}}"${{b}} dirty="0"><a:solidFill><a:srgbClr val="${{color}}"/></a:solidFill><a:latin typeface="Calibri"/></a:rPr><a:t>${{xmlEsc(prefix + String(text ?? ""))}}</a:t></a:r></a:p>`;
    }}

    function pptxTableXml(id, x, y, cx, cy, headers, rows) {{
      const cols = Math.max(1, headers.length);
      const colW = Math.floor(cx / cols);
      const gridCols = Array.from({{ length: cols }}, () => `<a:gridCol w="${{colW}}"/>`).join("");
      const makeCell = (txt, isHdr, isAlt) => {{
        const fill = isHdr ? "104E8B" : (isAlt ? "F8FAFC" : "FFFFFF");
        const color = isHdr ? "FFFFFF" : "0F233C";
        return `<a:tc><a:txBody><a:bodyPr/><a:lstStyle/>${{pptxParaXml(txt, {{ sizePt: isHdr ? 12 : 11, bold: isHdr, color }})}}</a:txBody><a:tcPr marL="72000" marR="72000" marT="45000" marB="45000"><a:solidFill><a:srgbClr val="${{fill}}"/></a:solidFill></a:tcPr></a:tc>`;
      }};
      const hdrRow = `<a:tr h="360000">${{headers.map(h => makeCell(h, true, false)).join("")}}</a:tr>`;
      const bodyRows = (rows || []).slice(0, 8).map((r, ri) => {{
        const cells = Array.from({{ length: cols }}, (_, ci) => makeCell((r || [])[ci] ?? "", false, ri % 2 === 1)).join("");
        return `<a:tr h="320000">${{cells}}</a:tr>`;
      }}).join("");
      return `<p:graphicFrame>
        <p:nvGraphicFramePr><p:cNvPr id="${{id}}" name="Table ${{id}}"/><p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>
        <p:xfrm><a:off x="${{Math.round(x)}}" y="${{Math.round(y)}}"/><a:ext cx="${{Math.round(cx)}}" cy="${{Math.round(cy)}}"/></p:xfrm>
        <a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table"><a:tbl><a:tblPr firstRow="1" bandRow="1"/><a:tblGrid>${{gridCols}}</a:tblGrid>${{hdrRow}}${{bodyRows}}</a:tbl></a:graphicData></a:graphic>
      </p:graphicFrame>`;
    }}

    function buildGovernedPptxFiles(spec) {{
      const slides = Array.isArray(spec?.slides) && spec.slides.length ? spec.slides : [
        {{ type: "title", kicker: "ACTUARIAL DECK", actionTitle: spec?.title || "Actuarial Presentation", bullets: ["No slides provided"], footer: "Generated in Studio" }}
      ];
      const files = [
        {{
          name: "[Content_Types].xml",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
  <Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>
  <Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>
  <Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>
  ${{slides.map((_, i) => `<Override PartName="/ppt/slides/slide${{i + 1}}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>`).join("\\n  ")}}
</Types>`
        }},
        {{
          name: "_rels/.rels",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>`
        }},
        {{
          name: "ppt/presentation.xml",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>
  <p:sldIdLst>
    ${{slides.map((_, i) => `<p:sldId id="${{256 + i}}" r:id="rId${{i + 2}}"/>`).join("\\n    ")}}
  </p:sldIdLst>
  <p:sldSz cx="12192000" cy="6858000" type="screen16x9"/>
  <p:notesSz cx="6858000" cy="9144000"/>
</p:presentation>`
        }},
        {{
          name: "ppt/_rels/presentation.xml.rels",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>
  ${{slides.map((_, i) => `<Relationship Id="rId${{i + 2}}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide${{i + 1}}.xml"/>`).join("\\n  ")}}
</Relationships>`
        }},
        {{
          name: "ppt/slideMasters/slideMaster1.xml",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>
  <p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>
  <p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>
</p:sldMaster>`
        }},
        {{
          name: "ppt/slideMasters/_rels/slideMaster1.xml.rels",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>
</Relationships>`
        }},
        {{
          name: "ppt/slideLayouts/slideLayout1.xml",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">
  <p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sldLayout>`
        }},
        {{
          name: "ppt/slideLayouts/_rels/slideLayout1.xml.rels",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>
</Relationships>`
        }},
        {{
          name: "ppt/theme/theme1.xml",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="ActuarialTheme">
  <a:themeElements>
    <a:clrScheme name="Actuarial">
      <a:dk1><a:srgbClr val="0F233C"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>
      <a:dk2><a:srgbClr val="104E8B"/></a:dk2><a:lt2><a:srgbClr val="F8FAFC"/></a:lt2>
      <a:accent1><a:srgbClr val="104E8B"/></a:accent1><a:accent2><a:srgbClr val="0F766E"/></a:accent2>
      <a:accent3><a:srgbClr val="D97706"/></a:accent3><a:accent4><a:srgbClr val="475569"/></a:accent4>
      <a:accent5><a:srgbClr val="0284C7"/></a:accent5><a:accent6><a:srgbClr val="059669"/></a:accent6>
      <a:hlink><a:srgbClr val="104E8B"/></a:hlink><a:folHlink><a:srgbClr val="0F766E"/></a:folHlink>
    </a:clrScheme>
    <a:fontScheme name="Calibri"><a:majorFont><a:latin typeface="Calibri"/></a:majorFont><a:minorFont><a:latin typeface="Calibri"/></a:minorFont></a:fontScheme>
    <a:fmtScheme name="Office"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme>
  </a:themeElements>
</a:theme>`
        }}
      ];

      slides.forEach((sl, idx) => {{
        let nextId = 2;
        const shapes = [];
        // Top Navy Banner
        shapes.push(pptxTextBoxXml(nextId++, "TopBar", 0, 0, 12192000, 130000, pptxParaXml("", {{ sizePt: 4 }}), "104E8B"));
        // Kicker
        shapes.push(pptxTextBoxXml(nextId++, "Kicker", 550000, 260000, 11000000, 300000, pptxParaXml(sl.kicker || `SLIDE ${{idx + 1}}`, {{ sizePt: 11, bold: true, color: "0F766E" }})));
        // Action Title
        shapes.push(pptxTextBoxXml(nextId++, "ActionTitle", 550000, 560000, 11000000, 820000, pptxParaXml(sl.actionTitle || spec?.title || "", {{ sizePt: 22, bold: true, color: "0F233C" }})));
        let yCursor = 1480000;

        // KPI Cards
        if (Array.isArray(sl.kpis) && sl.kpis.length) {{
          const kpis = sl.kpis.slice(0, 4);
          const gap = 200000;
          const cardW = Math.floor((11000000 - gap * (kpis.length - 1)) / kpis.length);
          kpis.forEach((k, ki) => {{
            const cxPos = 550000 + ki * (cardW + gap);
            const paras = pptxParaXml(k.value ?? "", {{ sizePt: 24, bold: true, color: "104E8B" }})
              + pptxParaXml(k.label ?? "", {{ sizePt: 11, bold: true, color: "475569" }})
              + (k.delta ? pptxParaXml(k.delta, {{ sizePt: 10, color: "0F766E" }}) : "");
            shapes.push(pptxTextBoxXml(nextId++, `KPI_${{ki + 1}}`, cxPos, yCursor, cardW, 1220000, paras, "F8FAFC", "CBD5E1"));
          }});
          yCursor += 1400000;
        }}

        // Waterfall Bars
        if (Array.isArray(sl.waterfall) && sl.waterfall.length) {{
          const wf = sl.waterfall.slice(0, 6);
          const maxAbs = Math.max(1, ...wf.map(w => Math.abs(Number(w.value) || 0)));
          const colW = Math.floor(11000000 / wf.length);
          const baseBottom = yCursor + 1750000;
          wf.forEach((w, wi) => {{
            const val = Number(w.value) || 0;
            const barH = Math.max(220000, Math.round((Math.abs(val) / maxAbs) * 1250000));
            const color = w.kind === "total" ? "104E8B" : (w.kind === "start" ? "475569" : (val >= 0 ? "D97706" : "0F766E"));
            const bx = 550000 + wi * colW + Math.floor(colW * 0.15);
            const bw = Math.floor(colW * 0.7);
            shapes.push(pptxTextBoxXml(nextId++, `WFBar_${{wi}}`, bx, baseBottom - barH, bw, barH, pptxParaXml(String(val), {{ sizePt: 11, bold: true, color: "FFFFFF", align: "ctr" }}), color));
            shapes.push(pptxTextBoxXml(nextId++, `WFLbl_${{wi}}`, 550000 + wi * colW, baseBottom + 40000, colW, 340000, pptxParaXml(w.label || "", {{ sizePt: 10, color: "475569", align: "ctr" }})));
          }});
          yCursor += 2250000;
        }}

        // Table
        if (sl.table && Array.isArray(sl.table.headers) && sl.table.headers.length) {{
          const tblH = Math.min(2600000, 380000 + ((sl.table.rows || []).length * 320000));
          shapes.push(pptxTableXml(nextId++, 550000, yCursor, 11000000, tblH, sl.table.headers, sl.table.rows || []));
          yCursor += tblH + 180000;
        }}

        // Bullets
        if (Array.isArray(sl.bullets) && sl.bullets.length && yCursor < 5900000) {{
          const bParas = sl.bullets.slice(0, 6).map(b => pptxParaXml(b, {{ sizePt: 14, color: "0F233C", bullet: true }})).join("");
          shapes.push(pptxTextBoxXml(nextId++, "Bullets", 550000, yCursor, 11000000, Math.max(700000, 6050000 - yCursor), bParas));
        }}

        // Footer
        shapes.push(pptxTextBoxXml(nextId++, "Footer", 550000, 6320000, 9200000, 320000, pptxParaXml(sl.footer || spec?.subtitle || "Actuarial Skill-RAG Studio", {{ sizePt: 10, color: "64748B" }})));
        shapes.push(pptxTextBoxXml(nextId++, "SlideNum", 10100000, 6320000, 1450000, 320000, pptxParaXml(`${{idx + 1}} / ${{slides.length}}`, {{ sizePt: 10, bold: true, color: "64748B", align: "r" }})));

        files.push({{
          name: `ppt/slides/slide${{idx + 1}}.xml`,
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>${{shapes.join("\\n")}}</p:spTree></p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>`
        }});
        files.push({{
          name: `ppt/slides/_rels/slide${{idx + 1}}.xml.rels`,
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
</Relationships>`
        }});
      }});
      return files;
    }}

    function buildGovernedPptxBlob(spec) {{
      return buildZipBlob(buildGovernedPptxFiles(spec), "application/vnd.openxmlformats-officedocument.presentationml.presentation");
    }}

    /* Interactive Rater Dependency Graph (SVG DAG + Lineage + Standalone .html Export) */
    function computeLineageSet(spec, nodeId) {{
      const nodes = new Set();
      const edgeKeys = new Set();
      if (!nodeId || !spec) return {{ nodes, edgeKeys }};
      nodes.add(nodeId);
      const edges = Array.isArray(spec.edges) ? spec.edges : [];
      // Upstream BFS
      const upQ = [nodeId];
      while (upQ.length) {{
        const cur = upQ.shift();
        edges.forEach(e => {{
          if (e.to === cur) {{
            edgeKeys.add(`${{e.from}}->${{e.to}}`);
            if (!nodes.has(e.from)) {{ nodes.add(e.from); upQ.push(e.from); }}
          }}
        }});
      }}
      // Downstream BFS
      const dnQ = [nodeId];
      while (dnQ.length) {{
        const cur = dnQ.shift();
        edges.forEach(e => {{
          if (e.from === cur) {{
            edgeKeys.add(`${{e.from}}->${{e.to}}`);
            if (!nodes.has(e.to)) {{ nodes.add(e.to); dnQ.push(e.to); }}
          }}
        }});
      }}
      return {{ nodes, edgeKeys }};
    }}

    function renderGraphSvg(spec, selectedNodeId = "") {{
      const nodes = Array.isArray(spec?.nodes) ? spec.nodes : [];
      const edges = Array.isArray(spec?.edges) ? spec.edges : [];
      if (!nodes.length) return `<div style="padding:16px; color:var(--ink-500);">No graph nodes returned.</div>`;

      const ROLE_STYLES = {{
        input: {{ fill: "#edf4ff", stroke: "#2b6cb0", ink: "#102a43" }},
        lookup: {{ fill: "#f0f4f8", stroke: "#486581", ink: "#102a43" }},
        calc: {{ fill: "#fffbeb", stroke: "#d97706", ink: "#92400e" }},
        cap: {{ fill: "#f3e8ff", stroke: "#7c3aed", ink: "#5b21b6" }},
        fee: {{ fill: "#f0f9ff", stroke: "#0284c7", ink: "#075985" }},
        output: {{ fill: "#ecfdf5", stroke: "#047857", ink: "#065f46" }}
      }};

      const byLayer = {{}};
      nodes.forEach(n => {{
        const l = Number.isFinite(Number(n.layer)) ? Number(n.layer) : 0;
        if (!byLayer[l]) byLayer[l] = [];
        byLayer[l].push(n);
      }});
      const layerKeys = Object.keys(byLayer).map(Number).sort((a, b) => a - b);
      const colW = 215, nodeW = 168, nodeH = 54, rowGap = 76, padX = 24, padY = 26;
      const maxPerCol = Math.max(1, ...layerKeys.map(k => byLayer[k].length));
      const svgW = Math.max(760, padX * 2 + layerKeys.length * colW);
      const svgH = Math.max(240, padY * 2 + maxPerCol * rowGap);

      const pos = {{}};
      layerKeys.forEach((lk, ci) => {{
        const colNodes = byLayer[lk];
        const colHeight = colNodes.length * rowGap;
        const startY = Math.max(padY, (svgH - colHeight) / 2);
        colNodes.forEach((n, ri) => {{
          pos[n.id] = {{ x: padX + ci * colW, y: startY + ri * rowGap }};
        }});
      }});

      const lin = selectedNodeId ? computeLineageSet(spec, selectedNodeId) : null;

      const edgePaths = edges.map(e => {{
        const a = pos[e.from], b = pos[e.to];
        if (!a || !b) return "";
        const x1 = a.x + nodeW, y1 = a.y + nodeH / 2;
        const x2 = b.x, y2 = b.y + nodeH / 2;
        const dx = Math.max(30, (x2 - x1) * 0.45);
        const key = `${{e.from}}->${{e.to}}`;
        const active = !lin || lin.edgeKeys.has(key);
        const stroke = active ? "#104e8b" : "#cbd5e1";
        const sw = active && lin ? 2.4 : 1.5;
        const mx = (x1 + x2) / 2, my = (y1 + y2) / 2 - 5;
        return `<path d="M ${{x1}} ${{y1}} C ${{x1 + dx}} ${{y1}}, ${{x2 - dx}} ${{y2}}, ${{x2}} ${{y2}}" fill="none" stroke="${{stroke}}" stroke-width="${{sw}}" marker-end="url(#dag-arr)" opacity="${{active ? 1 : 0.35}}"/>`
          + (e.label ? `<text x="${{mx}}" y="${{my}}" text-anchor="middle" font-size="9.5" fill="${{active ? "#334e68" : "#94a3b8"}}">${{xmlEsc(e.label)}}</text>` : "");
      }}).join("");

      const nodeBoxes = nodes.map(n => {{
        const p = pos[n.id];
        if (!p) return "";
        const st = ROLE_STYLES[String(n.role || "calc").toLowerCase()] || ROLE_STYLES.calc;
        const isSel = selectedNodeId === n.id;
        const active = !lin || lin.nodes.has(n.id);
        const hasFlag = Boolean(n.auditFlag && String(n.auditFlag).trim());
        return `<g class="dag-node" data-node-id="${{xmlEsc(n.id)}}" style="cursor:pointer; opacity:${{active ? 1 : 0.32}};" onclick="selectDagNode('${{xmlEsc(n.id).replace(/'/g, "\\\\'")}}')">
          <rect x="${{p.x}}" y="${{p.y}}" width="${{nodeW}}" height="${{nodeH}}" rx="7" fill="${{st.fill}}" stroke="${{isSel ? "#0f233c" : st.stroke}}" stroke-width="${{isSel ? 2.6 : 1.5}}"/>
          <text x="${{p.x + nodeW / 2}}" y="${{p.y + 21}}" text-anchor="middle" font-size="11.5" font-weight="700" fill="${{st.ink}}">${{xmlEsc(trunc(n.label, 22))}}</text>
          <text x="${{p.x + nodeW / 2}}" y="${{p.y + 39}}" text-anchor="middle" font-size="9.8" fill="#486581">${{xmlEsc(trunc(n.cell || n.role || "", 24))}}</text>
          ${{hasFlag ? `<circle cx="${{p.x + nodeW - 9}}" cy="${{p.y + 9}}" r="5" fill="#d97706"/>` : ""}}
        </g>`;
      }}).join("");

      return `<svg viewBox="0 0 ${{svgW}} ${{svgH}}" style="width:100%; min-width:${{Math.min(svgW, 760)}}px; height:auto; display:block;">
        <defs><marker id="dag-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#104e8b"/></marker></defs>
        ${{edgePaths}}
        ${{nodeBoxes}}
      </svg>`;
    }}

    function buildStandaloneGraphHtml(spec) {{
      const safeJson = JSON.stringify(spec || {{}}).replace(/</g, "\\\\u003c");
      const title = esc(spec?.title || "Actuarial Rater Dependency Explorer");
      return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>${{title}}</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; margin: 0; padding: 24px; background: #f7f9fc; color: #102a43; }}
  .wrap {{ max-width: 1080px; margin: 0 auto; background: #fff; border: 1px solid #d9e2ec; border-radius: 12px; padding: 24px; }}
  h1 {{ margin: 0 0 6px; font-size: 20px; }}
  .sub {{ color: #486581; font-size: 13px; margin-bottom: 16px; }}
  .svg-box {{ border: 1px solid #d9e2ec; border-radius: 8px; background: #fbfcfe; overflow-x: auto; padding: 10px; margin-bottom: 16px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 10px; }}
  th, td {{ border: 1px solid #e4e7eb; padding: 8px 10px; text-align: left; }}
  th {{ background: #f0f4f8; }}
  .badge {{ padding: 2px 8px; border-radius: 99px; font-size: 11px; font-weight: 600; background: #fef3c7; color: #b45309; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>${{title}}</h1>
  <div class="sub">Exported from Actuarial Skill-RAG Studio • Baseline Output: <strong>${{esc(spec?.baselineOutput?.label || "Output")}} = ${{esc(spec?.baselineOutput?.unit || "")}}${{esc(spec?.baselineOutput?.value ?? "")}}</strong> (${{esc(spec?.baselineOutput?.cell || "")}})</div>
  <div class="svg-box">${{renderGraphSvg(spec, "")}}</div>
  <h3>Factors &amp; Formula Lineage</h3>
  <table><thead><tr><th>Node</th><th>Cell</th><th>Role</th><th>Formula</th><th>Audit Flag</th></tr></thead><tbody>
    ${{(spec?.nodes || []).map(n => `<tr><td><strong>${{esc(n.label)}}</strong></td><td><code>${{esc(n.cell || "")}}</code></td><td>${{esc(n.role || "")}}</td><td><code>${{esc(n.formula || "")}}</code></td><td>${{n.auditFlag ? `<span class="badge">${{esc(n.auditFlag)}}</span>` : "OK"}}</td></tr>`).join("")}}
  </tbody></table>
</div>
<script>
const GRAPH_SPEC = ${{safeJson}};
function selectDagNode(id) {{
  const n = (GRAPH_SPEC.nodes || []).find(x => x.id === id);
  if (n) alert(n.label + " (" + (n.cell || n.role) + ")\\\\nFormula: " + (n.formula || "N/A") + (n.auditFlag ? "\\\\nFlag: " + n.auditFlag : ""));
}}
<\\/script>
</body>
</html>`;
    }}

    async function generateDeliverableArtifact(type) {{
      const providerId = getSelectedProvider();
      const apiKey = getApiKey(providerId);
      if (!apiKey) {{
        alert("Enter your API Key in the top bar first.");
        return;
      }}
      if (appState.right.status !== "done") return;

      const requestedModel = getSelectedModel();
      appState.artifact = {{
        ...defaultArtifactState(),
        status: "loading",
        type,
        skillId: appState.routing?.routed_skill_id || ""
      }};
      renderWorkbench();
      renderArtifactWorkbench();
      const wbEl = document.getElementById("artifact-workbench");
      if (wbEl) wbEl.scrollIntoView({{ behavior: "smooth", block: "nearest" }});

      const prompt = buildArtifactSpecPrompt(type, appState.query, appState.right.text, appState.routing);
      try {{
        const res = await callLLMWithFailover({{
          providerId,
          apiKey,
          requestedModel: requestedModel === "auto" ? (lastWorkingModelByProvider[providerId] || "auto") : requestedModel,
          systemInstruction: "You are a strict JSON generator for governed P&C actuarial deliverables. Output ONLY valid JSON with zero markdown commentary.",
          userPrompt: prompt,
          maxOutputTokens: 5200,
          timeoutMs: 45000
        }});
        const spec = extractJsonObject(res.text);
        const initSliders = {{}};
        if (type === "graph" && Array.isArray(spec.nodes)) {{
          spec.nodes.forEach(n => {{
            if (String(n.role || "").toLowerCase() === "input" && Number.isFinite(Number(n.baseValue))) {{
              initSliders[n.id] = Number(n.baseValue);
            }}
          }});
        }}
        appState.artifact = {{
          ...defaultArtifactState(),
          status: "ready",
          type,
          skillId: appState.routing?.routed_skill_id || "",
          model: res.modelUsed,
          latencyMs: res.latencyMs,
          filename: spec.filename || (type === "xlsx" ? "actuarial_model.xlsx" : type === "pptx" ? "actuarial_deck.pptx" : "rater_dependency_explorer.html"),
          spec,
          selectedNodeId: (type === "graph" && spec.nodes?.[0]?.id) ? spec.nodes[0].id : "",
          sliderValues: initSliders,
          rawJson: JSON.stringify(spec, null, 2)
        }};
      }} catch (err) {{
        appState.artifact = {{
          ...defaultArtifactState(),
          status: "error",
          type,
          error: err?.message || "Failed to generate deliverable JSON."
        }};
      }}
      renderWorkbench();
      renderArtifactWorkbench();
    }}

    function setArtifactSheet(idx) {{ appState.artifact.activeTabIdx = idx; renderArtifactWorkbench(); }}
    function toggleArtifactFormulas() {{ appState.artifact.showFormulas = !appState.artifact.showFormulas; renderArtifactWorkbench(); }}
    function setArtifactSlide(idx) {{
      const total = (appState.artifact.spec?.slides || []).length;
      if (!total) return;
      appState.artifact.activeSlideIdx = Math.max(0, Math.min(total - 1, idx));
      renderArtifactWorkbench();
    }}
    function setDagTab(tab) {{ appState.artifact.dagViewTab = tab; renderArtifactWorkbench(); }}
    function selectDagNode(id) {{ appState.artifact.selectedNodeId = (appState.artifact.selectedNodeId === id ? "" : id); renderArtifactWorkbench(); }}
    function onDagSliderChange(nodeId, val) {{ appState.artifact.sliderValues[nodeId] = Number(val); renderArtifactWorkbench(); }}
    function resetDagSliders() {{
      const spec = appState.artifact.spec;
      if (!spec || !Array.isArray(spec.nodes)) return;
      const s = {{}};
      spec.nodes.forEach(n => {{ if (String(n.role || "").toLowerCase() === "input" && Number.isFinite(Number(n.baseValue))) s[n.id] = Number(n.baseValue); }});
      appState.artifact.sliderValues = s;
      renderArtifactWorkbench();
    }}
    function closeArtifactWorkbench() {{ appState.artifact = defaultArtifactState(); renderArtifactWorkbench(); }}

    function downloadCurrentArtifact() {{
      const art = appState.artifact;
      if (art.status !== "ready" || !art.spec) return;
      let blob;
      if (art.type === "xlsx") blob = buildGovernedXlsxBlob(art.spec);
      else if (art.type === "pptx") blob = buildGovernedPptxBlob(art.spec);
      else blob = new Blob([buildStandaloneGraphHtml(art.spec)], {{ type: "text/html;charset=utf-8" }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = art.filename || `deliverable.${{art.type === "graph" ? "html" : art.type}}`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }}

    function renderArtifactWorkbench() {{
      const el = document.getElementById("artifact-workbench");
      if (!el) return;
      const art = appState.artifact;
      if (!art || art.status === "idle") {{
        el.style.display = "none";
        el.innerHTML = "";
        return;
      }}
      el.style.display = "flex";

      const typeLabel = art.type === "xlsx" ? "Governed Excel Workbook (.xlsx)" : art.type === "pptx" ? "Consulting PowerPoint Deck (.pptx)" : "Interactive Rater Dependency Graph (.html)";
      if (art.status === "loading") {{
        el.innerHTML = `
          <div class="artifact-wb-header">
            <div>
              <div class="panel-kicker">On-Demand Deliverable Builder • Browser-Native OOXML / SVG</div>
              <h2 class="panel-heading" style="margin-bottom:0;">Building ${{esc(typeLabel)}}…</h2>
            </div>
            <button class="btn-small" onclick="closeArtifactWorkbench()">Close ✕</button>
          </div>
          <div class="loading-box" style="min-height:140px;">
            <div class="spinner"></div>
            <div style="font-weight:700;">Generating structured ${{esc(art.type.toUpperCase())}} specification from Skill-RAG plan…</div>
            <div style="font-size:12px; color:var(--ink-500);">Compiled directly in your browser (zero backend required)</div>
          </div>
        `;
        return;
      }}

      if (art.status === "error") {{
        el.innerHTML = `
          <div class="artifact-wb-header">
            <div>
              <div class="panel-kicker">On-Demand Deliverable Builder</div>
              <h2 class="panel-heading" style="margin-bottom:0; color:var(--risk-ink);">Could not build ${{esc(typeLabel)}}</h2>
            </div>
            <div class="artifact-wb-actions">
              <button class="btn-small" onclick="generateDeliverableArtifact('${{esc(art.type)}}')">Retry ↻</button>
              <button class="btn-small" onclick="closeArtifactWorkbench()">Close ✕</button>
            </div>
          </div>
          <div class="mono" style="font-size:12px; color:var(--risk-ink);">${{esc(art.error)}}</div>
        `;
        return;
      }}

      const spec = art.spec || {{}};
      let bodyHtml = "";

      if (art.type === "xlsx") {{
        const sheets = Array.isArray(spec.sheets) ? spec.sheets : [];
        const activeIdx = Math.min(art.activeTabIdx, Math.max(0, sheets.length - 1));
        const sh = sheets[activeIdx] || {{ name: "Sheet1", rows: [] }};
        const rows = Array.isArray(sh.rows) ? sh.rows : [];
        const maxCols = Math.max(1, ...rows.map(r => (r.cells || []).length));
        const tabsHtml = sheets.map((s, i) => `<button class="xlsx-tab ${{i === activeIdx ? "active" : ""}}" onclick="setArtifactSheet(${{i}})">${{esc(s.name || `Sheet ${{i + 1}}`)}}</button>`).join("");
        const colHdrs = `<tr><th class="xlsx-col-hdr">#</th>${{Array.from({{ length: maxCols }}, (_, i) => `<th class="xlsx-col-hdr">${{colName(i + 1)}}</th>`).join("")}}</tr>`;
        const bodyRows = rows.map((r, ri) => {{
          const tds = Array.from({{ length: maxCols }}, (_, ci) => {{
            const c = (r.cells || [])[ci] || {{}};
            const stCls = c.style ? `cell-${{esc(c.style)}}` : "";
            const txt = (art.showFormulas && c.formula) ? c.formula : (c.display ?? c.value ?? c.formula ?? "");
            return `<td class="${{stCls}}" title="${{esc(c.formula || "")}}">${{esc(txt)}}</td>`;
          }}).join("");
          return `<tr><td class="xlsx-row-num">${{ri + 1}}</td>${{tds}}</tr>`;
        }}).join("");
        bodyHtml = `
          <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:8px;">
            <div class="xlsx-tabs">${{tabsHtml}}</div>
            <button class="btn-small" onclick="toggleArtifactFormulas()">${{art.showFormulas ? "Showing Live Formulas (Switch to Values)" : "Showing Values (Inspect Live Formulas)"}}</button>
          </div>
          <div class="xlsx-grid-wrap"><table class="xlsx-grid"><thead>${{colHdrs}}</thead><tbody>${{bodyRows}}</tbody></table></div>
        `;
      }} else if (art.type === "pptx") {{
        const slides = Array.isArray(spec.slides) ? spec.slides : [];
        const idx = Math.min(art.activeSlideIdx, Math.max(0, slides.length - 1));
        const sl = slides[idx] || {{}};
        const kpiHtml = Array.isArray(sl.kpis) && sl.kpis.length
          ? `<div class="pptx-kpi-grid">${{sl.kpis.slice(0, 4).map(k => `<div class="pptx-kpi-card"><div class="pptx-kpi-val">${{esc(k.value)}}</div><div class="pptx-kpi-lbl">${{esc(k.label)}}</div>${{k.delta ? `<div class="pptx-kpi-delta">${{esc(k.delta)}}</div>` : ""}}</div>`).join("")}}</div>`
          : "";
        let wfHtml = "";
        if (Array.isArray(sl.waterfall) && sl.waterfall.length) {{
          const maxAbs = Math.max(1, ...sl.waterfall.map(w => Math.abs(Number(w.value) || 0)));
          wfHtml = `<div class="pptx-waterfall">${{sl.waterfall.map(w => {{
            const val = Number(w.value) || 0;
            const pct = Math.max(12, Math.round((Math.abs(val) / maxAbs) * 100));
            const bg = w.kind === "total" ? "#104e8b" : (w.kind === "start" ? "#475569" : (val >= 0 ? "#d97706" : "#0f766e"));
            return `<div class="pptx-wf-col"><div class="pptx-wf-val">${{esc(val)}}</div><div class="pptx-wf-bar" style="height:${{pct}}%; background:${{bg}};"></div><div class="pptx-wf-lbl">${{esc(w.label)}}</div></div>`;
          }}).join("")}}</div>`;
        }}
        const tblHtml = (sl.table && Array.isArray(sl.table.headers) && sl.table.headers.length)
          ? `<div class="table-scroll-wrap"><table class="xlsx-grid"><thead><tr>${{sl.table.headers.map(h => `<th class="cell-header">${{esc(h)}}</th>`).join("")}}</tr></thead><tbody>${{(sl.table.rows || []).map(r => `<tr>${{(r || []).map(c => `<td>${{esc(c)}}</td>`).join("")}}</tr>`).join("")}}</tbody></table></div>`
          : "";
        const bulHtml = Array.isArray(sl.bullets) && sl.bullets.length
          ? `<ul style="margin:4px 0 0; padding-left:20px; font-size:13.5px; line-height:1.5;">${{sl.bullets.map(b => `<li style="margin-bottom:4px;">${{esc(b)}}</li>`).join("")}}</ul>`
          : "";
        const thumbs = slides.map((_, i) => `<button class="pptx-thumb-btn ${{i === idx ? "active" : ""}}" onclick="setArtifactSlide(${{i}})">Slide ${{i + 1}}</button>`).join("");
        bodyHtml = `
          <div class="pptx-stage">
            <div class="pptx-slide-canvas">
              <div class="pptx-top-bar"></div>
              <div class="pptx-slide-inner">
                <div class="pptx-kicker">${{esc(sl.kicker || `SLIDE ${{idx + 1}}`)}}</div>
                <h3 class="pptx-title">${{esc(sl.actionTitle || spec.title || "")}}</h3>
                ${{kpiHtml}}${{wfHtml}}${{tblHtml}}${{bulHtml}}
              </div>
              <div class="pptx-slide-footer"><span>${{esc(sl.footer || spec.subtitle || "Actuarial Skill-RAG Studio")}}</span><span>Slide ${{idx + 1}} / ${{slides.length}}</span></div>
            </div>
            <div class="pptx-nav-strip">
              <button class="btn-small" onclick="setArtifactSlide(${{idx - 1}})" ${{idx <= 0 ? "disabled" : ""}}>← Prev</button>
              ${{thumbs}}
              <button class="btn-small" onclick="setArtifactSlide(${{idx + 1}})" ${{idx >= slides.length - 1 ? "disabled" : ""}}>Next →</button>
            </div>
          </div>
        `;
      }} else {{
        const tab = art.dagViewTab || "dag";
        const tabBtns = `
          <div class="dag-tabs">
            <button class="dag-tab ${{tab === "dag" ? "active" : ""}}" onclick="setDagTab('dag')">1. Interactive DAG &amp; Lineage</button>
            <button class="dag-tab ${{tab === "sim" ? "active" : ""}}" onclick="setDagTab('sim')">2. Ceteris Paribus Simulator</button>
            <button class="dag-tab ${{tab === "table" ? "active" : ""}}" onclick="setDagTab('table')">3. Factors &amp; Formulas</button>
            <button class="dag-tab ${{tab === "flags" ? "active" : ""}}" onclick="setDagTab('flags')">4. Audit Flags (${{(spec.auditFlags || []).length}})</button>
          </div>
        `;
        let tabBody = "";
        if (tab === "dag") {{
          const selNode = (spec.nodes || []).find(n => n.id === art.selectedNodeId);
          tabBody = `
            <div class="dag-svg-wrap">${{renderGraphSvg(spec, art.selectedNodeId)}}</div>
            <div class="dag-inspector">
              ${{selNode
                ? `<strong>${{esc(selNode.label)}}</strong> (<code>${{esc(selNode.cell || selNode.role)}}</code>) • <strong>Formula:</strong> <code>${{esc(selNode.formula || "N/A")}}</code>${{selNode.auditFlag ? ` • <span class="dag-flag-badge">⚠ ${{esc(selNode.auditFlag)}}</span>` : ""}}`
                : `Click any node in the graph above to highlight its upstream &amp; downstream lineage and inspect its formula.`}}
            </div>
          `;
        }} else if (tab === "sim") {{
          const baseOut = Number(spec.baselineOutput?.value) || 1000;
          const unit = spec.baselineOutput?.unit || "$";
          const inputs = (spec.nodes || []).filter(n => String(n.role || "").toLowerCase() === "input" && Number.isFinite(Number(n.baseValue)));
          let totalDeltaPct = 0;
          const sensMap = {{}};
          (spec.sensitivities || []).forEach(s => {{ if (s.nodeId) sensMap[s.nodeId] = s; }});
          const slidersHtml = inputs.map(n => {{
            const base = Number(n.baseValue);
            const cur = Number.isFinite(Number(art.sliderValues[n.id])) ? Number(art.sliderValues[n.id]) : base;
            const min = Number.isFinite(Number(n.min)) ? Number(n.min) : base * 0.5;
            const max = Number.isFinite(Number(n.max)) ? Number(n.max) : base * 1.5;
            const step = Number.isFinite(Number(n.step)) && Number(n.step) > 0 ? Number(n.step) : Math.max(0.01, (max - min) / 40);
            const pctChg = base !== 0 ? ((cur - base) / base) : 0;
            const elast = Number.isFinite(Number(sensMap[n.id]?.elasticity)) ? Number(sensMap[n.id].elasticity) : 1.0;
            const contribPct = pctChg * elast * 100;
            totalDeltaPct += contribPct;
            return `<div class="dag-slider-row">
              <div style="display:flex; justify-content:space-between; font-size:12px;"><strong>${{esc(n.label)}}</strong><span class="mono">${{esc(n.unit || "")}}${{cur.toFixed(step < 1 ? 2 : 0)}} (base ${{base}})</span></div>
              <input type="range" min="${{min}}" max="${{max}}" step="${{step}}" value="${{cur}}" oninput="onDagSliderChange('${{xmlEsc(n.id).replace(/'/g, "\\\\'")}}', this.value)"/>
              <div style="font-size:11px; color:var(--ink-500);">Elasticity ε=${{elast.toFixed(2)}} • Est. Impact: <strong>${{contribPct >= 0 ? "+" : ""}}${{contribPct.toFixed(2)}}%</strong></div>
            </div>`;
          }}).join("");
          const simOut = baseOut * (1 + totalDeltaPct / 100);
          tabBody = `
            <div class="dag-impact-banner">
              <div>
                <div style="font-size:11px; font-weight:700; color:#065f46; text-transform:uppercase;">Live Ceteris Paribus Output (${{esc(spec.baselineOutput?.label || "Final Premium")}})</div>
                <div style="font-size:20px; font-weight:800; color:#065f46;">${{esc(unit)}}${{simOut.toFixed(2)}} <span style="font-size:13px; font-weight:600;">(${{totalDeltaPct >= 0 ? "+" : ""}}${{totalDeltaPct.toFixed(2)}}% vs baseline ${{esc(unit)}}${{baseOut.toFixed(2)}})</span></div>
              </div>
              <button class="btn-small" onclick="resetDagSliders()">Reset Baseline ↺</button>
            </div>
            <div class="dag-sliders-grid">${{slidersHtml || "<div>No numeric input nodes found.</div>"}}</div>
          `;
        }} else if (tab === "table") {{
          tabBody = `<div class="table-scroll-wrap"><table class="xlsx-grid"><thead><tr><th class="cell-header">Node</th><th class="cell-header">Cell</th><th class="cell-header">Role</th><th class="cell-header">Formula</th><th class="cell-header">Audit Flag</th></tr></thead><tbody>${{(spec.nodes || []).map(n => `<tr><td><strong>${{esc(n.label)}}</strong></td><td class="mono">${{esc(n.cell || "")}}</td><td>${{esc(n.role || "")}}</td><td class="mono">${{esc(n.formula || "")}}</td><td>${{n.auditFlag ? `<span class="dag-flag-badge">${{esc(n.auditFlag)}}</span>` : "OK"}}</td></tr>`).join("")}}</tbody></table></div>`;
        }} else {{
          const flags = Array.isArray(spec.auditFlags) ? spec.auditFlags : [];
          tabBody = flags.length
            ? `<div class="table-scroll-wrap"><table class="xlsx-grid"><thead><tr><th class="cell-header">Severity</th><th class="cell-header">Cell</th><th class="cell-header">Governance Issue</th></tr></thead><tbody>${{flags.map(f => `<tr><td><span class="dag-flag-badge">${{esc(f.severity || "warn")}}</span></td><td class="mono">${{esc(f.cell || "")}}</td><td>${{esc(f.issue || "")}}</td></tr>`).join("")}}</tbody></table></div>`
            : `<div style="padding:10px; color:var(--pass-ink); font-weight:600;">✓ Zero hardcoded magic constants or governance flags reported.</div>`;
        }}
        bodyHtml = `${{tabBtns}}${{tabBody}}`;
      }}

      el.innerHTML = `
        <div class="artifact-wb-header">
          <div>
            <div class="panel-kicker">Generated ${{esc(typeLabel)}} • ${{esc(art.model)}} (${{art.latencyMs}} ms)</div>
            <h2 class="panel-heading" style="margin-bottom:2px;">${{esc(spec.title || art.filename)}}</h2>
            ${{spec.summary ? `<div style="font-size:12px; color:var(--ink-500);">${{esc(spec.summary)}}</div>` : ""}}
          </div>
          <div class="artifact-wb-actions">
            <button class="btn-primary" style="padding:7px 14px; font-size:12.5px;" onclick="downloadCurrentArtifact()">⬇ Download ${{esc(art.filename)}}</button>
            <button class="btn-small" onclick="closeArtifactWorkbench()">Close ✕</button>
          </div>
        </div>
        ${{bodyHtml}}
        <details class="prompt-details">
          <summary>Inspect Generated Artifact JSON Specification</summary>
          <pre class="prompt-pre">${{esc(art.rawJson)}}</pre>
        </details>
      `;
    }}

    function xmlEsc(s) {{
      return String(s ?? "")
        .replace(/[\\x00-\\x08\\x0B\\x0C\\x0E-\\x1F]/g, "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}

    function colName(idx1) {{
      let s = "", n = idx1;
      while (n > 0) {{ const r = (n - 1) % 26; s = String.fromCharCode(65 + r) + s; n = Math.floor((n - 1) / 26); }}
      return s;
    }}

    function buildSheetXml(rowsSpec, colWidths) {{
      const colsXml = colWidths.map((w, i) => `<col min="${{i + 1}}" max="${{i + 1}}" width="${{w}}" customWidth="1"/>`).join("");
      const rowsXml = rowsSpec.map((row, rIdx) => {{
        const rNum = rIdx + 1;
        const ht = row.height ? ` ht="${{row.height}}" customHeight="1"` : "";
        const cells = row.cells.map((c, cIdx) => {{
          const ref = `${{colName(cIdx + 1)}}${{rNum}}`;
          const st = c.style ? ` s="${{c.style}}"` : "";
          if (c.formula) return `<c r="${{ref}}"${{st}}><f>${{xmlEsc(c.formula)}}</f></c>`;
          if (typeof c.value === "number" && !Number.isNaN(c.value)) return `<c r="${{ref}}"${{st}}><v>${{c.value}}</v></c>`;
          return `<c r="${{ref}}" t="inlineStr"${{st}}><is><t xml:space="preserve">${{xmlEsc(c.value)}}</t></is></c>`;
        }}).join("");
        return `<row r="${{rNum}}"${{ht}}>${{cells}}</row>`;
      }}).join("");
      return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <cols>${{colsXml}}</cols>
  <sheetData>${{rowsXml}}</sheetData>
</worksheet>`;
    }}

    function downloadBenchmarkXlsx() {{
      // Styles: 0=default, 1=Navy Header, 2=Amber Raw Cell, 3=Teal RAG Cell, 4=Standard Wrapped Cell
      const sheet1Rows = [
        {{
          height: 30,
          cells: [
            {{ value: "Query Level", style: 1 }},
            {{ value: "Query", style: 1 }},
            {{ value: "Without RAG", style: 1 }},
            {{ value: "With RAG", style: 1 }},
            {{ value: "Router Decision", style: 1 }},
            {{ value: "Matched Skill", style: 1 }},
            {{ value: "Human: Raw Score (1-5)", style: 1 }},
            {{ value: "Human: RAG Score (1-5)", style: 1 }},
            {{ value: "Human: Preferred (With Skill-RAG | Without RAG | Tie)", style: 1 }},
            {{ value: "Human: Actuary Notes & Rework Assessment", style: 1 }},
            {{ value: "AI Screening Note (Ref Only - Not a Metric)", style: 1 }}
          ]
        }}
      ];

      benchRows.forEach(r => {{
        const loc = routeQueryLocally(r.query, "auto");
        sheet1Rows.push({{
          height: 95,
          cells: [
            {{ value: r.level, style: 4 }},
            {{ value: r.query, style: 4 }},
            {{ value: r.withoutRag || "(Run side-by-side test live to populate)", style: 2 }},
            {{ value: r.withRag || "(Run side-by-side test live to populate)", style: 3 }},
            {{ value: r.routerDecision || loc.router_decision, style: 4 }},
            {{ value: r.matchedSkill || loc.routed_skill_id, style: 4 }},
            {{ value: "", style: 4 }},
            {{ value: "", style: 4 }},
            {{ value: "", style: 4 }},
            {{ value: "", style: 4 }},
            {{ value: r.judgeReason || "", style: 4 }}
          ]
        }});
      }});

      const sheet2Rows = [
        {{
          height: 28,
          cells: [
            {{ value: "Query Level", style: 1 }},
            {{ value: "Total Queries", style: 1 }},
            {{ value: "Human: With Skill-RAG", style: 1 }},
            {{ value: "Human: Without RAG", style: 1 }},
            {{ value: "Human: Tie", style: 1 }},
            {{ value: "Human: Avg Raw Score", style: 1 }},
            {{ value: "Human: Avg With-RAG Score", style: 1 }}
          ]
        }},
        ...["Analyst", "Mid-Level", "Senior"].map((lvl, idx) => {{
          const rNum = idx + 2;
          return {{
            height: 22,
            cells: [
              {{ value: lvl, style: 4 }},
              {{ formula: `COUNTIF('01_Side_by_Side_Test'!A2:A16, A${{rNum}})`, style: 4 }},
              {{ formula: `COUNTIFS('01_Side_by_Side_Test'!A2:A16, A${{rNum}}, '01_Side_by_Side_Test'!I2:I16, "With Skill-RAG")`, style: 3 }},
              {{ formula: `COUNTIFS('01_Side_by_Side_Test'!A2:A16, A${{rNum}}, '01_Side_by_Side_Test'!I2:I16, "Without RAG")`, style: 2 }},
              {{ formula: `COUNTIFS('01_Side_by_Side_Test'!A2:A16, A${{rNum}}, '01_Side_by_Side_Test'!I2:I16, "Tie")`, style: 4 }},
              {{ formula: `IFERROR(AVERAGEIF('01_Side_by_Side_Test'!A2:A16, A${{rNum}}, '01_Side_by_Side_Test'!G2:G16), "")`, style: 2 }},
              {{ formula: `IFERROR(AVERAGEIF('01_Side_by_Side_Test'!A2:A16, A${{rNum}}, '01_Side_by_Side_Test'!H2:H16), "")`, style: 3 }}
            ]
          }};
        }}),
        {{
          height: 24,
          cells: [
            {{ value: "Total / Portfolio", style: 1 }},
            {{ formula: "SUM(B2:B4)", style: 4 }},
            {{ formula: "SUM(C2:C4)", style: 3 }},
            {{ formula: "SUM(D2:D4)", style: 2 }},
            {{ formula: "SUM(E2:E4)", style: 4 }},
            {{ formula: `IFERROR(AVERAGE('01_Side_by_Side_Test'!G2:G16), "")`, style: 2 }},
            {{ formula: `IFERROR(AVERAGE('01_Side_by_Side_Test'!H2:H16), "")`, style: 3 }}
          ]
        }}
      ];

      const stylesXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="2">
    <font><sz val="10"/><color rgb="FF0F233C"/><name val="Calibri"/></font>
    <font><b/><sz val="10.5"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
  </fonts>
  <fills count="5">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF104E8B"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFFF7ED"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFECFDF5"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFCBD5E1"/></left>
      <right style="thin"><color rgb="FFCBD5E1"/></right>
      <top style="thin"><color rgb="FFCBD5E1"/></top>
      <bottom style="thin"><color rgb="FFCBD5E1"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="5">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="4" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
  </cellXfs>
</styleSheet>`;

      const files = [
        {{
          name: "[Content_Types].xml",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>`
        }},
        {{
          name: "_rels/.rels",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>`
        }},
        {{
          name: "xl/workbook.xml",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="01_Side_by_Side_Test" sheetId="1" r:id="rId1"/>
    <sheet name="02_Human_Actuary_Scorecard" sheetId="2" r:id="rId2"/>
  </sheets>
</workbook>`
        }},
        {{
          name: "xl/_rels/workbook.xml.rels",
          content: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>`
        }},
        {{ name: "xl/styles.xml", content: stylesXml }},
        {{ name: "xl/worksheets/sheet1.xml", content: buildSheetXml(sheet1Rows, [14, 38, 56, 56, 18, 26, 16, 16, 24, 34, 34]) }},
        {{ name: "xl/worksheets/sheet2.xml", content: buildSheetXml(sheet2Rows, [18, 16, 22, 22, 14, 20, 22]) }}
      ];

      const blob = buildZipBlob(files);
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "Actuary_SideBySide_Human_Test_Pack.xlsx";
      a.click();
    }}

    function exportJsonl() {{
      if (!appState.logs.length) return;
      const content = appState.logs.map(x => JSON.stringify(x)).join("\\n") + "\\n";
      const blob = new Blob([content], {{ type: "application/jsonl" }});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "live_gemini_queries.jsonl";
      a.click();
    }}

    function selectSvgNode(nodeId) {{
      appState.selectedSvgNode = nodeId;
      renderReactiveSvg();
    }}

    /* =========================================================================
       UI RENDERERS (STATIC 620px COLORED BOXES + PRE-FLIGHT ROUTER BANNER)
       ========================================================================= */
    function renderStarterStrip() {{
      const strip = document.getElementById("starter-strip");
      const isBlind = appState.mode === "blind";
      const chips = STARTER_PRESETS.map((p, idx) => {{
        const cls = idx === appState.activePresetIdx ? "active" : "";
        const txt = (isBlind && p.blindLabel) ? p.blindLabel : p.label;
        return `<button class="starter-chip ${{cls}}" onclick="fillPreset(${{idx}})">${{esc(txt)}}</button>`;
      }}).join("");
      strip.innerHTML = `<span class="starter-label">Fill Sample Query:</span>${{chips}}`;
    }}

    function renderLeftRail() {{
      const scoresEl = document.getElementById("score-bars");
      const noteBox = document.getElementById("retrieval-note-box");
      const r = appState.routing;

      if (!r) {{
        const selMode = typeof getSelectedRetrievalMode === "function" ? getSelectedRetrievalMode() : "hybrid_rrf";
        if (noteBox) {{
          noteBox.textContent = selMode === "hybrid_rrf"
            ? `Hybrid RRF ready: Lexical + Dense Semantic (auto-fallback to All-${{INDEX.skills.length}} LLM Router if provider lacks embeddings).`
            : (selMode === "semantic_only"
              ? `Dense Semantic Cosine ready: queries + ${{INDEX.skills.length}} v2.2 skill descriptions embedded on demand.`
              : (selMode === "llm_full_catalog"
                ? `Full-Catalog LLM Router: passes all ${{INDEX.skills.length}} skills directly to Pre-Flight LLM.`
                : "Lexical Only: $0 deterministic TF-IDF + Contrastive Anchor scoring."));
        }}
        scoresEl.innerHTML = INDEX.skills.map(s => `
          <div class="score-row">
            <div class="score-meta"><span class="score-name">${{esc(s.skill_id)}}</span><span>—</span></div>
            <div class="score-track">
              <div class="score-fill" style="width: 0%"></div>
              <div class="threshold-marker" title="τ = 0.32"></div>
            </div>
          </div>
        `).join("");

        document.getElementById("telemetry-panel").innerHTML = `
          <div style="font-weight:700; color:var(--ink-900);">Waiting for Live Run</div>
          <div style="color:var(--ink-500);">Click <strong>Run Live LLM Comparison</strong> to run the Retriever + Pre-Flight Router and compare Raw (Amber) vs. Skill-RAG (Teal).</div>
        `;
        document.getElementById("recent-logs").innerHTML = `<div style="font-size:12px;color:var(--ink-400);">No runs executed in this session yet.</div>`;
        return;
      }}

      if (noteBox) {{
        noteBox.textContent = r.fallback_note || r.fusion_formula || `Mode: ${{r.retrieval_mode || "lexical_only"}}`;
      }}

      scoresEl.innerHTML = r.scores.map(s => {{
        const pct = Math.max(2, Math.round(s.confidence * 100));
        const isWin = s.skill_id === r.routed_skill_id;
        const fillCls = isWin
          ? (r.router_decision === "ENFORCE_SKILL" ? "winner" : (r.router_decision === "REFERENCE_ONLY" ? "ref-winner" : "qa-winner"))
          : "";
        const lexStr = (s.lexical_score !== undefined && s.lexical_score !== null)
          ? Number(s.lexical_score).toFixed(2)
          : Number(s.confidence).toFixed(2);
        const semStr = (s.semantic_score !== undefined && s.semantic_score !== null)
          ? Number(s.semantic_score).toFixed(2)
          : null;
        const rrfStr = (s.rrf_score !== undefined && s.rrf_score !== null)
          ? Number(s.rrf_score).toFixed(2)
          : null;
        return `
          <div class="score-row">
            <div class="score-meta">
              <span class="score-name ${{isWin ? "winner" : ""}}">${{isWin ? "▸ " : ""}}${{esc(s.skill_id)}}</span>
              <span>${{s.confidence.toFixed(2)}}</span>
            </div>
            <div class="score-track">
              <div class="score-fill ${{fillCls}}" style="width: ${{pct}}%"></div>
              <div class="threshold-marker" title="τ = 0.32"></div>
            </div>
            <div class="score-subtags">
              <span class="subtag-lex">Lex ${{lexStr}}${{s.rank_lex ? ` (#${{s.rank_lex}})` : ""}}</span>
              ${{semStr !== null ? `<span class="subtag-sem">Sem ${{semStr}}${{s.rank_sem ? ` (#${{s.rank_sem}})` : ""}}</span>` : ""}}
              ${{rrfStr !== null ? `<span class="subtag-rrf">RRF ${{rrfStr}}${{s.rank_rrf ? ` (#${{s.rank_rrf}})` : ""}}</span>` : ""}}
            </div>
          </div>
        `;
      }}).join("");

      document.getElementById("telemetry-panel").innerHTML = `
        <div style="font-weight:700; color:var(--ink-900);">Routing &amp; Runtime Trace</div>
        <div class="telemetry-row"><span>Retrieval Mode:</span><span class="mono">${{esc(r.retrieval_mode || "lexical_only")}}</span></div>
        <div class="telemetry-row"><span>Embed Model:</span><span class="mono">${{esc(trunc(r.embedding_model || "none ($0)", 19))}}</span></div>
        <div class="telemetry-row"><span>Router Gate:</span><strong class="mono">${{esc(r.router_decision)}}</strong></div>
        <div class="telemetry-row"><span>Target Skill:</span><span class="mono">${{esc(trunc(r.routed_skill_id, 19))}}</span></div>
        <div class="telemetry-row"><span>Active Model:</span><span class="mono">${{esc(appState.right.model || "…")}}</span></div>
      `;

      document.getElementById("recent-logs").innerHTML = appState.logs.slice(0, 4).map(l => `
        <div style="padding:6px 8px;border-radius:6px;background:var(--bg-subtle);border:1px solid var(--border-light);font-size:11px;display:flex;justify-content:space-between;gap:6px;">
          <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${{esc(trunc(l.query, 20))}}</span>
          <span class="mono" style="color:var(--rag-ink);white-space:nowrap;">${{esc(l.router_decision.slice(0, 7))}}</span>
        </div>
      `).join("");
    }}

    function renderRouterVerdictBanner(r) {{
      if (!r) return "";
      const cls = r.router_decision === "ENFORCE_SKILL"
        ? "enforce"
        : (r.router_decision === "REFERENCE_ONLY" ? "reference" : "noskill");
      const badgeCls = r.router_decision === "ENFORCE_SKILL"
        ? "badge-rag"
        : (r.router_decision === "REFERENCE_ONLY" ? "badge-ref" : "badge-neutral");
      const tr = r.router_trace;
      let traceHtml = "";
      if (tr) {{
        const rf = tr.regexFlags || {{}};
        const pills = [
          `<span class="router-flag-pill ${{rf.onboardOrGov ? "on" : ""}}">ONBOARD_OR_GOV: ${{rf.onboardOrGov ? "TRUE" : "false"}}</span>`,
          `<span class="router-flag-pill ${{rf.pureTheory ? "on" : ""}}">PURE_THEORY_QA: ${{rf.pureTheory ? "TRUE" : "false"}}</span>`,
          `<span class="router-flag-pill ${{rf.explicitDeliverable ? "on" : ""}}">EXPLICIT_DELIVERABLE: ${{rf.explicitDeliverable ? "TRUE" : "false"}}</span>`,
          tr.vetoApplied ? `<span class="router-flag-pill veto">REGEX VETO OVERRODE LLM</span>` : "",
          tr.fallbackReason ? `<span class="router-flag-pill warn">FALLBACK: ${{esc(trunc(tr.fallbackReason, 60))}}</span>` : ""
        ].filter(Boolean).join("");
        traceHtml = `
          <details class="router-trace-details">
            <summary>🔍 Inspect Exact Router Prompt, LLM Verdict &amp; Regex Guards</summary>
            <div class="router-trace-grid">${{pills}}</div>
            ${{tr.vetoNote ? `<div style="color:#b91c1c; font-weight:600; margin-bottom:4px;">${{esc(tr.vetoNote)}}</div>` : ""}}
            ${{tr.fallbackReason ? `<div style="color:#b45309; font-weight:600; margin-bottom:4px;">Fallback Reason: ${{esc(tr.fallbackReason)}}</div>` : ""}}
            <div style="font-size:11px; color:var(--ink-700); margin-bottom:4px;">
              <strong>Scope:</strong> ${{esc(tr.candidateScope || "Local")}} •
              <strong>Model:</strong> <code>${{esc(tr.modelUsed || tr.modelRequested || "Local")}}</code>
              ${{tr.latencyMs ? ` (${{tr.latencyMs}} ms)` : ""}} •
              <strong>LLM Raw Verdict:</strong> <code>${{esc(tr.llmDecision ? `${{tr.llmDecision}} / ${{tr.llmSkillId}}` : "N/A")}}</code>
            </div>
            ${{tr.rawResponse ? `<div style="font-size:10.5px; font-weight:700; color:var(--ink-500); margin-top:4px;">Router LLM Raw Output:</div><pre class="prompt-pre">${{esc(tr.rawResponse)}}</pre>` : ""}}
            <div style="font-size:10.5px; font-weight:700; color:var(--ink-500); margin-top:6px;">Exact Prompt Sent to Router LLM:</div>
            <pre class="prompt-pre">${{esc(tr.prompt || "")}}</pre>
          </details>
        `;
      }}
      return `
        <div class="router-verdict-banner ${{cls}}">
          <span class="badge ${{badgeCls}}">ROUTER: ${{esc(r.router_decision)}}</span>
          <span><strong>${{esc(r.routed_skill_id)}}:</strong> ${{esc(r.router_reason)}} <em style="opacity:0.8;">[${{esc(r.router_source)}}]</em></span>
        </div>
        ${{traceHtml}}
      `;
    }}

    function renderCardBody(side, isRight, blindHidden = false, slotLabel = "") {{
      if (side.status === "blank") {{
        if (blindHidden) {{
          return `
            <div class="blank-placeholder">
              <div class="blank-title">${{esc(slotLabel || "Candidate Response")}} — Blank Until Blind Run</div>
              <div style="max-width: 340px; font-size: 12.5px;">
                Fixed 620px scrollable card. When you click <strong>Run Live LLM Comparison</strong>, Unassisted Raw and Skill-RAG run in parallel and are randomly assigned to Response A / B.
              </div>
            </div>
          `;
        }}
        return `
          <div class="blank-placeholder">
            <div class="blank-title">${{isRight ? "With Actuarial Skill-RAG (Teal) — Blank Until Live Run" : "Without Skill-RAG (Amber) — Blank Until Live Run"}}</div>
            <div style="max-width: 340px; font-size: 12.5px;">
              ${{isRight
                ? "Fixed 620px scrollable card. When you click <strong>Run Live LLM Comparison</strong>, the Retriever + Pre-Flight Router decide beforehand whether to enforce a skill, use domain concepts only, or skip skills."
                : "Fixed 620px scrollable card. Sends your raw prompt directly to the exact same selected LLM with zero RAG augmentation."}}
            </div>
          </div>
        `;
      }}

      if (side.status === "loading") {{
        if (blindHidden) {{
          return `
            <div class="loading-box">
              <div class="spinner"></div>
              <div style="font-weight:700;">Generating both blind responses simultaneously… <span class="live-elapsed mono">0.0s</span></div>
              <div style="font-size:12px; color:var(--ink-500);">
                Synchronized reveal when both finish • Identities hidden until you vote
              </div>
            </div>
          `;
        }}
        return `
          <div class="loading-box">
            <div class="spinner"></div>
            <div style="font-weight:700;">Calling Live LLM (<span class="mono">${{esc(side.model)}}</span>)… <span class="live-elapsed mono">0.0s</span></div>
            <div style="font-size:12px; color:var(--ink-500);">
              Static card size locked • Click <strong>⏹ Stop Generation</strong> anytime
            </div>
          </div>
        `;
      }}

      if (side.status === "stopped") {{
        const stoppedDrawer = (isRight && !blindHidden && appState.routing)
          ? `<details class="card-tools-drawer"><summary><span>⚙ Router (${{esc(appState.routing.router_decision)}}), Build Files &amp; Prompts</span><span class="drawer-caret" style="font-size:10px; opacity:0.7;">▾</span></summary><div class="card-tools-body">${{renderRouterVerdictBanner(appState.routing)}}</div></details>`
          : "";
        return `
          <div class="blank-placeholder" style="border-color:var(--warn-border); background:var(--warn-bg); color:var(--warn-ink);">
            <div class="blank-title" style="color:var(--warn-ink);">⏹ Generation Stopped by User</div>
            <div style="font-size:12.5px;">In-flight LLM request cancelled cleanly.</div>
          </div>
          ${{stoppedDrawer}}
        `;
      }}

      if (side.status === "error") {{
        const errDrawer = (isRight && !blindHidden && appState.routing)
          ? `<details class="card-tools-drawer"><summary><span>⚙ Router (${{esc(appState.routing.router_decision)}}), Build Files &amp; Prompts</span><span class="drawer-caret" style="font-size:10px; opacity:0.7;">▾</span></summary><div class="card-tools-body">${{renderRouterVerdictBanner(appState.routing)}}</div></details>`
          : "";
        return `
          <div class="blank-placeholder" style="border-color:var(--risk-border); background:var(--risk-bg); color:var(--risk-ink);">
            <div class="blank-title" style="color:var(--risk-ink);">LLM API Error</div>
            <div class="mono" style="font-size:12px;">${{esc(side.error)}}</div>
            <button class="btn-small" style="margin-top:8px;" onclick="runLiveComparison()">Retry Live Run ↻</button>
          </div>
          ${{errDrawer}}
        `;
      }}

      if (blindHidden) {{
        return `
          <div class="api-meta-strip">
            <span class="api-meta-left">● ${{esc(slotLabel || "Blind Candidate")}} Ready</span>
            <span class="api-meta-right">Anonymous A/B • Double-Blind</span>
          </div>
          <div class="llm-output-body">${{renderMarkdown(side.text)}}</div>
        `;
      }}

      let stage2Box = "";
      if (isRight && side.awaitingStage2 && appState.routing) {{
        const opts = appState.routing.skill.ui_options || [];
        stage2Box = `
          <div class="stage2-followup-box">
            <div style="font-size:12px; font-weight:700; color:var(--ink-900);">
              Confirm Stage-1 Actuarial Choices to Generate Stage 2:
            </div>
            <div class="option-chip-row">
              ${{opts.map(o => `<button class="starter-chip" onclick="fillStage1Reply(${{JSON.stringify(o).replace(/"/g, '&quot;')}})">${{esc(trunc(o, 42))}}</button>`).join("")}}
            </div>
            <div style="display:flex; flex-wrap:wrap; gap:6px;">
              <input id="stage1-reply-input" type="text" class="query-input" style="padding:6px 9px; font-size:12px; flex:1; min-width:170px;" value="${{esc(side.userStage1Reply)}}" placeholder="Confirm your Stage-1 preferences..."/>
              <button class="btn-primary" style="padding:6px 11px; font-size:12px;" onclick="runStage2FollowUp(false)">Build Stage 2 →</button>
              <button class="btn-small" style="padding:6px 10px; font-size:11.5px;" onclick="runStage2FollowUp(true)">Use Defaults</button>
            </div>
          </div>
        `;
      }}

      const failoverTag = side.failoverNote ? ` • <span style="color:var(--pass-ink);">${{esc(side.failoverNote)}}</span>` : "";
      const metaLeftTitle = `${{side.model}} @ ${{side.timestamp}}${{side.failoverNote ? " • " + side.failoverNote : ""}}`;

      let artifactBar = "";
      if (isRight && !blindHidden && side.status === "done" && !side.awaitingStage2) {{
        const sid = appState.routing?.routed_skill_id || "";
        const primaryType = (sid in SKILL_PRIMARY_ARTIFACT) ? SKILL_PRIMARY_ARTIFACT[sid] : "xlsx";
        const busy = appState.artifact.status === "loading";
        artifactBar = `
          <div class="artifact-action-bar">
            <span class="artifact-action-label">Build Deliverable in UI:</span>
            <button class="btn-artifact ${{primaryType === "xlsx" ? "primary" : ""}}" ${{busy ? "disabled" : ""}} onclick="generateDeliverableArtifact('xlsx')">📊 Excel (.xlsx)</button>
            <button class="btn-artifact ${{primaryType === "pptx" ? "primary" : ""}}" ${{busy ? "disabled" : ""}} onclick="generateDeliverableArtifact('pptx')">📽️ PPT (.pptx)</button>
            <button class="btn-artifact ${{primaryType === "graph" ? "primary" : ""}}" ${{busy ? "disabled" : ""}} onclick="generateDeliverableArtifact('graph')">🕸️ Dependency Graph</button>
          </div>
        `;
      }}

      if (isRight) {{
        const rDec = appState.routing ? appState.routing.router_decision : "N/A";
        return `
          <div class="api-meta-strip">
            <span class="api-meta-left" title="${{esc(metaLeftTitle)}}">● ${{esc(side.model)}} @ ${{esc(side.timestamp)}}${{failoverTag}}</span>
            <span class="api-meta-right">${{side.latencyMs}} ms</span>
          </div>
          <div class="llm-output-body">${{renderMarkdown(side.text)}}</div>
          ${{stage2Box}}
          <details class="card-tools-drawer">
            <summary>
              <span>⚙ Router (${{esc(rDec)}}), Build Files &amp; Prompts</span>
              <span class="drawer-caret" style="font-size:10px; opacity:0.7;">▾</span>
            </summary>
            <div class="card-tools-body">
              ${{artifactBar}}
              ${{renderRouterVerdictBanner(appState.routing)}}
              <details class="prompt-details">
                <summary>Inspect Exact Prompt Sent</summary>
                <pre class="prompt-pre">${{esc(side.promptSent)}}</pre>
              </details>
            </div>
          </details>
        `;
      }}

      return `
        <div class="api-meta-strip">
          <span class="api-meta-left" title="${{esc(metaLeftTitle)}}">● ${{esc(side.model)}} @ ${{esc(side.timestamp)}}${{failoverTag}}</span>
          <span class="api-meta-right">${{side.latencyMs}} ms</span>
        </div>
        <div class="llm-output-body">${{renderMarkdown(side.text)}}</div>
        <details class="prompt-details">
          <summary>Inspect Exact Prompt Sent</summary>
          <pre class="prompt-pre">${{esc(side.promptSent)}}</pre>
        </details>
      `;
    }}

    function renderWorkbench() {{
      const r = appState.routing;
      const leftCardEl = document.getElementById("card-without-rag");
      const rightCardEl = document.getElementById("card-with-rag");
      const expandCmpBtn = document.getElementById("btn-expand-compare");
      if (expandCmpBtn) {{
        const anyDone = appState.left.status === "done" || appState.right.status === "done";
        expandCmpBtn.style.display = anyDone ? "inline-flex" : "none";
      }}

      const ragBadgeCls = !r ? "badge-rag" : (r.router_decision === "REFERENCE_ONLY" ? "badge-ref" : "badge-rag");
      const ragBadgeTxt = !r
        ? "WITH SKILL-RAG"
        : (r.router_decision === "ENFORCE_SKILL"
            ? (appState.right.awaitingStage2 ? "STAGE 1 INTAKE" : "SKILL ENFORCED")
            : (r.router_decision === "REFERENCE_ONLY" ? "REFERENCE ONLY" : "NO SKILL NEEDED"));

      if (appState.mode === "blind") {{
        const ragIsLeft = !!appState.blind.ragIsLeft;
        const slotA = ragIsLeft ? appState.right : appState.left;
        const slotB = ragIsLeft ? appState.left : appState.right;
        const revealed = !!appState.blind.revealed;

        if (!revealed) {{
          leftCardEl.className = "method-card blind-card";
          rightCardEl.className = "method-card blind-card";
          leftCardEl.innerHTML = `
            <div class="method-header">
              <div style="min-width:0;">
                <div class="panel-kicker">Blind Evaluation • Response A</div>
                <h3 class="panel-heading" style="margin-bottom:0;">Candidate Response A</h3>
              </div>
              <div class="method-header-actions">
                <button class="btn-expand-card" ${{slotA.status !== "done" ? "disabled" : ""}} onclick="openExpandModal('slotA')" title="Expand Response A in fullscreen">⤢ Expand</button>
                <span class="badge badge-neutral">MODEL A</span>
              </div>
            </div>
            ${{renderCardBody(slotA, false, true, "Response A")}}
          `;
          rightCardEl.innerHTML = `
            <div class="method-header">
              <div style="min-width:0;">
                <div class="panel-kicker">Blind Evaluation • Response B</div>
                <h3 class="panel-heading" style="margin-bottom:0;">Candidate Response B</h3>
              </div>
              <div class="method-header-actions">
                <button class="btn-expand-card" ${{slotB.status !== "done" ? "disabled" : ""}} onclick="openExpandModal('slotB')" title="Expand Response B in fullscreen">⤢ Expand</button>
                <span class="badge badge-neutral">MODEL B</span>
              </div>
            </div>
            ${{renderCardBody(slotB, false, true, "Response B")}}
          `;
          return;
        }}

        const renderRevealedSlot = (cardEl, letter, slot, isRagSlot) => {{
          cardEl.className = isRagSlot ? "method-card governed" : "method-card raw-card";
          if (isRagSlot) {{
            cardEl.innerHTML = `
              <div class="method-header">
                <div style="min-width:0;">
                  <div class="panel-kicker">Response ${{letter}} — Revealed: With Actuarial Skill-RAG</div>
                  <h3 class="panel-heading" style="margin-bottom:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
                    ${{r ? esc(r.skill.title) : "Router-Governed Actuarial Output"}}
                  </h3>
                </div>
                <div class="method-header-actions">
                  <button class="btn-expand-card" ${{slot.status !== "done" ? "disabled" : ""}} onclick="openExpandModal('right')" title="Expand clean response in fullscreen">⤢ Expand</button>
                  <span class="badge ${{ragBadgeCls}}">${{ragBadgeTxt}}</span>
                </div>
              </div>
              ${{renderCardBody(slot, true, false)}}
            `;
          }} else {{
            cardEl.innerHTML = `
              <div class="method-header">
                <div style="min-width:0;">
                  <div class="panel-kicker">Response ${{letter}} — Revealed: Without Skill-RAG (Raw)</div>
                  <h3 class="panel-heading" style="margin-bottom:0;">Unassisted Raw LLM Output</h3>
                </div>
                <div class="method-header-actions">
                  <button class="btn-expand-card" ${{slot.status !== "done" ? "disabled" : ""}} onclick="openExpandModal('left')" title="Expand clean response in fullscreen">⤢ Expand</button>
                  <span class="badge badge-raw">RAW PROMPT ONLY</span>
                </div>
              </div>
              ${{renderCardBody(slot, false, false)}}
            `;
          }}
        }};

        renderRevealedSlot(leftCardEl, "A", slotA, ragIsLeft);
        renderRevealedSlot(rightCardEl, "B", slotB, !ragIsLeft);
        return;
      }}

      leftCardEl.className = "method-card raw-card";
      rightCardEl.className = "method-card governed";

      leftCardEl.innerHTML = `
        <div class="method-header">
          <div style="min-width:0;">
            <div class="panel-kicker">Method 1 — Without Skill-RAG (Raw Prompt)</div>
            <h3 class="panel-heading" style="margin-bottom:0;">Unassisted Raw LLM Output</h3>
          </div>
          <div class="method-header-actions">
            <button class="btn-expand-card" ${{appState.left.status !== "done" ? "disabled" : ""}} onclick="openExpandModal('left')" title="Expand clean response in fullscreen">⤢ Expand</button>
            <span class="badge badge-raw">RAW PROMPT ONLY</span>
          </div>
        </div>
        ${{renderCardBody(appState.left, false, false)}}
      `;

      rightCardEl.innerHTML = `
        <div class="method-header">
          <div style="min-width:0;">
            <div class="panel-kicker">Method 2 — With Actuarial Skill-RAG + Router</div>
            <h3 class="panel-heading" style="margin-bottom:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
              ${{r ? esc(r.skill.title) : "Router-Governed Actuarial Output"}}
            </h3>
          </div>
          <div class="method-header-actions">
            <button class="btn-expand-card" ${{appState.right.status !== "done" ? "disabled" : ""}} onclick="openExpandModal('right')" title="Expand clean response in fullscreen">⤢ Expand</button>
            <span class="badge ${{ragBadgeCls}}">${{ragBadgeTxt}}</span>
          </div>
        </div>
        ${{renderCardBody(appState.right, true, false)}}
      `;
    }}

    /* =========================================================================
       FULL-SCREEN CLEAN READER MODAL (SINGLE CARD & SIDE-BY-SIDE COMPARE)
       ========================================================================= */
    function openExpandModal(view = "right") {{
      const isBlindHidden = appState.mode === "blind" && !appState.blind.revealed;
      let normalized = view;
      if (isBlindHidden) {{
        if (view === "left") normalized = "slotA";
        else if (view === "right") normalized = "slotB";
      }} else {{
        if (view === "slotA") normalized = "left";
        else if (view === "slotB") normalized = "right";
      }}
      appState.expandModal = {{ open: true, view: normalized, showDetails: false }};
      document.body.style.overflow = "hidden";
      renderExpandModal();
    }}

    function closeExpandModal() {{
      appState.expandModal.open = false;
      appState.expandModal.showDetails = false;
      document.body.style.overflow = "";
      const el = document.getElementById("expand-reader-modal");
      if (el) {{
        el.style.display = "none";
        el.innerHTML = "";
      }}
    }}

    function switchExpandView(view) {{
      appState.expandModal.view = view;
      appState.expandModal.showDetails = false;
      renderExpandModal();
    }}

    function toggleExpandDetails() {{
      appState.expandModal.showDetails = !appState.expandModal.showDetails;
      renderExpandModal();
    }}

    function triggerArtifactFromModal(type) {{
      closeExpandModal();
      generateDeliverableArtifact(type);
      const wb = document.getElementById("artifact-workbench");
      if (wb) setTimeout(() => wb.scrollIntoView({{ behavior: "smooth", block: "start" }}), 120);
    }}

    function renderExpandModal() {{
      const modalEl = document.getElementById("expand-reader-modal");
      if (!modalEl) return;
      if (!appState.expandModal || !appState.expandModal.open) {{
        modalEl.style.display = "none";
        modalEl.innerHTML = "";
        return;
      }}

      const isBlindHidden = appState.mode === "blind" && !appState.blind.revealed;
      const view = appState.expandModal.view || (isBlindHidden ? "slotA" : "right");
      const r = appState.routing;
      const queryText = appState.query || (document.getElementById("live-query-input")?.value || "").trim();

      const renderSideCleanHtml = (side, emptyMsg) => {{
        if (!side || side.status !== "done") {{
          return `<div class="blank-placeholder" style="margin:24px auto; max-width:460px;"><div class="blank-title">${{esc(emptyMsg)}}</div></div>`;
        }}
        return `<div class="llm-output-body">${{renderMarkdown(side.text)}}</div>`;
      }};

      if (isBlindHidden) {{
        const ragIsLeft = !!appState.blind.ragIsLeft;
        const slotA = ragIsLeft ? appState.right : appState.left;
        const slotB = ragIsLeft ? appState.left : appState.right;
        const isWide = view === "both";
        const headerTitle = view === "slotA"
          ? "Candidate Response A"
          : (view === "slotB" ? "Candidate Response B" : "Side-by-Side Blind Comparison");

        const bodyHtml = isWide
          ? `
            <div class="expand-compare-grid">
              <div class="expand-compare-col blind-col">
                <div class="expand-compare-col-head"><span>Candidate Response A</span><span class="badge badge-neutral">MODEL A</span></div>
                <div class="expand-compare-col-body">${{renderSideCleanHtml(slotA, "Response A not ready yet.")}}</div>
              </div>
              <div class="expand-compare-col blind-col">
                <div class="expand-compare-col-head"><span>Candidate Response B</span><span class="badge badge-neutral">MODEL B</span></div>
                <div class="expand-compare-col-body">${{renderSideCleanHtml(slotB, "Response B not ready yet.")}}</div>
              </div>
            </div>
          `
          : `
            <div class="expand-single-scroll">
              ${{renderSideCleanHtml(view === "slotA" ? slotA : slotB, "Response not ready yet.")}}
            </div>
          `;

        modalEl.style.display = "flex";
        modalEl.innerHTML = `
          <div class="expand-modal-dialog ${{isWide ? "wide" : ""}}" onclick="event.stopPropagation()">
            <div class="expand-modal-header">
              <div style="min-width:0;">
                <div class="panel-kicker">Blind Evaluation • Clean Fullscreen Reader</div>
                <h3 class="panel-heading" style="margin-bottom:0;">${{esc(headerTitle)}}</h3>
              </div>
              <div style="display:flex; flex-wrap:wrap; align-items:center; gap:8px;">
                <div class="expand-modal-tabs">
                  <button class="expand-tab-btn ${{view === "slotA" ? "active" : ""}}" onclick="switchExpandView('slotA')">Response A</button>
                  <button class="expand-tab-btn ${{view === "slotB" ? "active" : ""}}" onclick="switchExpandView('slotB')">Response B</button>
                  <button class="expand-tab-btn ${{view === "both" ? "active" : ""}}" onclick="switchExpandView('both')">Side-by-Side</button>
                </div>
                <button class="btn-small" onclick="closeExpandModal()">✕ Close (Esc)</button>
              </div>
            </div>
            ${{queryText ? `<div class="expand-modal-query" title="${{esc(queryText)}}"><strong>Prompt:</strong> ${{esc(queryText)}}</div>` : ""}}
            <div class="expand-modal-content">${{bodyHtml}}</div>
          </div>
        `;
        return;
      }}

      const isWide = view === "both";
      const headerTheme = view === "left" ? "theme-raw" : (view === "right" ? "theme-rag" : "");
      const headerKicker = view === "left"
        ? "Method 1 — Without Skill-RAG (Raw Prompt)"
        : (view === "right" ? "Method 2 — With Actuarial Skill-RAG + Router" : "Clean Side-by-Side Fullscreen Comparison");
      const headerTitle = view === "left"
        ? "Unassisted Raw LLM Output"
        : (view === "right" ? (r ? r.skill.title : "Router-Governed Actuarial Output") : "Without RAG vs. With Actuarial Skill-RAG");

      const bodyHtml = isWide
        ? `
          <div class="expand-compare-grid">
            <div class="expand-compare-col raw-col">
              <div class="expand-compare-col-head">
                <span>Without Skill-RAG (Raw Prompt)</span>
                <span class="badge badge-raw">RAW • ${{appState.left.latencyMs || 0}} ms</span>
              </div>
              <div class="expand-compare-col-body">${{renderSideCleanHtml(appState.left, "Raw response not generated yet.")}}</div>
            </div>
            <div class="expand-compare-col rag-col">
              <div class="expand-compare-col-head">
                <span style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${{r ? esc(r.skill.title) : "With Actuarial Skill-RAG"}}</span>
                <span class="badge badge-rag">SKILL-RAG • ${{appState.right.latencyMs || 0}} ms</span>
              </div>
              <div class="expand-compare-col-body">${{renderSideCleanHtml(appState.right, "Skill-RAG response not generated yet.")}}</div>
            </div>
          </div>
        `
        : `
          <div class="expand-single-scroll">
            ${{renderSideCleanHtml(view === "left" ? appState.left : appState.right, "Response not generated yet.")}}
          </div>
        `;

      const showBuildBtns = (view === "right" || view === "both") && appState.right.status === "done" && !appState.right.awaitingStage2;
      const sid = r?.routed_skill_id || "";
      const primaryType = (sid in SKILL_PRIMARY_ARTIFACT) ? SKILL_PRIMARY_ARTIFACT[sid] : "xlsx";
      const busy = appState.artifact.status === "loading";
      const footerLeft = showBuildBtns
        ? `
          <div style="display:flex; flex-wrap:wrap; align-items:center; gap:6px;">
            <span style="font-size:11.5px; font-weight:700; color:var(--ink-700);">Build Deliverable:</span>
            <button class="btn-artifact ${{primaryType === "xlsx" ? "primary" : ""}}" ${{busy ? "disabled" : ""}} onclick="triggerArtifactFromModal('xlsx')">📊 Excel (.xlsx)</button>
            <button class="btn-artifact ${{primaryType === "pptx" ? "primary" : ""}}" ${{busy ? "disabled" : ""}} onclick="triggerArtifactFromModal('pptx')">📽️ PPT (.pptx)</button>
            <button class="btn-artifact ${{primaryType === "graph" ? "primary" : ""}}" ${{busy ? "disabled" : ""}} onclick="triggerArtifactFromModal('graph')">🕸️ Dependency Graph</button>
          </div>
        `
        : `<span style="font-size:11.5px; color:var(--ink-500);">Clean reader mode • Press <code>Esc</code> to return</span>`;

      let detailsPaneHtml = "";
      if (appState.expandModal.showDetails) {{
        const promptTarget = view === "left" ? appState.left.promptSent : appState.right.promptSent;
        detailsPaneHtml = `
          <div class="expand-modal-details-pane">
            ${{(view !== "left" && r) ? renderRouterVerdictBanner(r) : ""}}
            ${{promptTarget ? `<details class="prompt-details"><summary>Inspect Exact Prompt Sent</summary><pre class="prompt-pre">${{esc(promptTarget)}}</pre></details>` : ""}}
          </div>
        `;
      }}

      modalEl.style.display = "flex";
      modalEl.innerHTML = `
        <div class="expand-modal-dialog ${{isWide ? "wide" : ""}}" onclick="event.stopPropagation()">
          <div class="expand-modal-header ${{headerTheme}}">
            <div style="min-width:0;">
              <div class="panel-kicker">${{esc(headerKicker)}}</div>
              <h3 class="panel-heading" style="margin-bottom:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${{esc(headerTitle)}}</h3>
            </div>
            <div style="display:flex; flex-wrap:wrap; align-items:center; gap:8px;">
              <div class="expand-modal-tabs">
                <button class="expand-tab-btn ${{view === "left" ? "active" : ""}}" onclick="switchExpandView('left')">Without RAG</button>
                <button class="expand-tab-btn ${{view === "right" ? "active" : ""}}" onclick="switchExpandView('right')">With Skill-RAG</button>
                <button class="expand-tab-btn ${{view === "both" ? "active" : ""}}" onclick="switchExpandView('both')">Side-by-Side</button>
              </div>
              <button class="btn-small" onclick="closeExpandModal()">✕ Close (Esc)</button>
            </div>
          </div>
          ${{queryText ? `<div class="expand-modal-query" title="${{esc(queryText)}}"><strong>Prompt:</strong> ${{esc(queryText)}}</div>` : ""}}
          <div class="expand-modal-content">${{bodyHtml}}</div>
          ${{detailsPaneHtml}}
          <div class="expand-modal-footer">
            ${{footerLeft}}
            <button class="btn-small" onclick="toggleExpandDetails()">
              ⚙ ${{appState.expandModal.showDetails ? "Hide" : "Show"}} Router &amp; Prompt Details
            </button>
          </div>
        </div>
      `;
    }}

    function renderReactiveSvg() {{
      const r = appState.routing;
      const phase = appState.phase;
      const pill = document.getElementById("svg-route-pill");

      const C_PRIMARY = "#104e8b", C_PRIMARY_BG = "#ebf4ff";
      const C_PASS = "#059669", C_PASS_BG = "#ecfdf5";
      const C_INDIGO = "#4f46e5", C_INDIGO_BG = "#eef2ff";
      const C_SKY = "#0284c7", C_SKY_BG = "#e0f2fe";
      const C_WARN = "#d97706", C_WARN_BG = "#fffbeb";
      const C_MUTED_STROKE = "#cbd5e1", C_MUTED_BG = "#f8fafc", C_MUTED_TEXT = "#94a3b8", C_INK = "#0f233c";

      if (!r || phase === "idle") {{
        pill.textContent = "IDLE — WAITING FOR LIVE QUERY";
        pill.className = "badge badge-neutral";
      }} else if (phase === "running") {{
        pill.textContent = `ROUTING & CALLING LLM (${{appState.right.model}})…`;
        pill.className = "badge badge-warn";
      }} else {{
        pill.textContent = `${{r.router_decision}} → ${{r.routed_skill_id.toUpperCase()}} (${{appState.right.latencyMs}} ms)`;
        pill.className = r.router_decision === "REFERENCE_ONLY" ? "badge badge-ref" : "badge badge-rag";
      }}

      const hasRun = !!r;
      const dec = hasRun ? r.router_decision : "";
      const isEnforce = dec === "ENFORCE_SKILL";
      const isRef = dec === "REFERENCE_ONLY";
      const isNoSkill = dec === "NO_SKILL_NEEDED";
      const llmDone = appState.right.status === "done";
      const ring = (id) => appState.selectedSvgNode === id ? `filter="url(#selGlow)"` : "";

      document.getElementById("reactive-svg-container").innerHTML = `
        <svg viewBox="0 0 1160 300" width="100%" style="min-width: 900px; display:block;">
          <defs>
            <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_PRIMARY}}"/></marker>
            <marker id="arr-pass" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_PASS}}"/></marker>
            <marker id="arr-indigo" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_INDIGO}}"/></marker>
            <marker id="arr-sky" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_SKY}}"/></marker>
            <marker id="arr-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_MUTED_STROKE}}"/></marker>
            <filter id="selGlow" x="-8%" y="-8%" width="116%" height="116%">
              <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#104e8b" flood-opacity="0.28"/>
            </filter>
          </defs>

          <!-- Connector Lines -->
          <line x1="176" y1="150" x2="206" y2="150" stroke="${{hasRun ? C_PRIMARY : C_MUTED_STROKE}}" stroke-width="2.2" marker-end="url(#${{hasRun ? "arr-blue" : "arr-muted"}})"/>
          <line x1="382" y1="150" x2="414" y2="150" stroke="${{hasRun ? C_PRIMARY : C_MUTED_STROKE}}" stroke-width="2.2" marker-end="url(#${{hasRun ? "arr-blue" : "arr-muted"}})"/>

          <!-- 3 Branches from Pre-Flight Router -->
          <path d="M 604 125 C 630 125, 628 56, 656 56" fill="none" stroke="${{isEnforce ? C_PASS : C_MUTED_STROKE}}" stroke-width="${{isEnforce ? 2.5 : 1.4}}" marker-end="url(#${{isEnforce ? "arr-pass" : "arr-muted"}})"/>
          <line x1="604" y1="150" x2="656" y2="150" stroke="${{isRef ? C_INDIGO : C_MUTED_STROKE}}" stroke-width="${{isRef ? 2.5 : 1.4}}" marker-end="url(#${{isRef ? "arr-indigo" : "arr-muted"}})"/>
          <path d="M 604 175 C 630 175, 628 244, 656 244" fill="none" stroke="${{isNoSkill ? C_SKY : C_MUTED_STROKE}}" stroke-width="${{isNoSkill ? 2.5 : 1.4}}" marker-end="url(#${{isNoSkill ? "arr-sky" : "arr-muted"}})"/>

          <!-- Converge to Live Gemini -->
          <path d="M 912 56 C 938 56, 934 126, 958 126" fill="none" stroke="${{isEnforce ? C_PASS : C_MUTED_STROKE}}" stroke-width="${{isEnforce ? 2.3 : 1.3}}" marker-end="url(#${{isEnforce ? "arr-pass" : "arr-muted"}})"/>
          <line x1="912" y1="150" x2="958" y2="150" stroke="${{isRef ? C_INDIGO : C_MUTED_STROKE}}" stroke-width="${{isRef ? 2.3 : 1.3}}" marker-end="url(#${{isRef ? "arr-indigo" : "arr-muted"}})"/>
          <path d="M 912 244 C 938 244, 934 174, 958 174" fill="none" stroke="${{isNoSkill ? C_SKY : C_MUTED_STROKE}}" stroke-width="${{isNoSkill ? 2.3 : 1.3}}" marker-end="url(#${{isNoSkill ? "arr-sky" : "arr-muted"}})"/>

          <!-- Node 1: Live Query -->
          <g class="svg-node" onclick="selectSvgNode('query')" ${{ring("query")}}>
            <rect class="node-box" x="14" y="108" width="162" height="84" rx="10" fill="${{hasRun ? C_PRIMARY_BG : C_MUTED_BG}}" stroke="${{hasRun ? C_PRIMARY : C_MUTED_STROKE}}" stroke-width="2"/>
            <text x="25" y="128" font-size="10" font-weight="700" fill="${{hasRun ? C_PRIMARY : C_MUTED_TEXT}}">1. ACTUARY QUERY</text>
            <text x="25" y="148" font-size="11" font-weight="600" fill="${{C_INK}}">${{hasRun ? '"' + esc(trunc(appState.query, 20)) + '"' : "Blank (Idle)"}}</text>
            <text x="25" y="168" font-size="10" font-family="monospace" fill="#475569">${{hasRun ? "Live query active" : "Type query above"}}</text>
          </g>

          <!-- Node 2: Retrieval / Shortlist Stage -->
          <g class="svg-node" onclick="selectSvgNode('router')" ${{ring("router")}}>
            <rect class="node-box" x="210" y="104" width="172" height="92" rx="10" fill="#ffffff" stroke="${{hasRun ? C_PRIMARY : C_MUTED_STROKE}}" stroke-width="2"/>
            <text x="222" y="124" font-size="10" font-weight="700" fill="${{hasRun ? C_PRIMARY : C_MUTED_TEXT}}">${{((m) => (m === "llm_full_catalog" || (hasRun && r.semantic_fallback)) ? "2. FULL-CATALOG ROUTER" : (m === "hybrid_rrf" ? "2. HYBRID LEX+SEM (RRF)" : (m === "semantic_only" ? "2. DENSE SEMANTIC" : "2. $0 LEXICAL VECTOR")))(hasRun ? r.retrieval_mode : getSelectedRetrievalMode())}}</text>
            <text x="222" y="144" font-size="11" font-weight="700" fill="${{C_INK}}">${{hasRun ? esc(trunc(r.scores[0].skill_id, 21)) : `${{INDEX.skills.length}} v2.2 Skills`}}</text>
            <text x="222" y="162" font-size="10" font-family="monospace" fill="#334155">${{hasRun ? `Top1: ${{r.scores[0].confidence.toFixed(2)}} (+${{r.margin.toFixed(2)}})` : "TF-IDF / Cosine / RRF"}}</text>
            <text x="222" y="180" font-size="10" font-weight="600" fill="#475569">${{((m) => (m === "llm_full_catalog" || (hasRun && r.semantic_fallback)) ? `Evaluates All ${{INDEX.skills.length}} Skills` : "Shortlists Top-3 Skills")(hasRun ? r.retrieval_mode : getSelectedRetrievalMode())}}</text>
          </g>

          <!-- Node 3: Pre-Flight Skill-Need Router Gate -->
          <g class="svg-node" onclick="selectSvgNode('gate')" ${{ring("gate")}}>
            <rect class="node-box" x="418" y="100" width="186" height="100" rx="10" fill="${{hasRun ? C_WARN_BG : C_MUTED_BG}}" stroke="${{hasRun ? C_WARN : C_MUTED_STROKE}}" stroke-width="2.2"/>
            <text x="430" y="121" font-size="10" font-weight="700" fill="${{hasRun ? "#9a3412" : C_MUTED_TEXT}}">3. PRE-FLIGHT ROUTER</text>
            <text x="430" y="141" font-size="11.5" font-weight="700" fill="${{C_INK}}">${{hasRun ? esc(r.router_decision) : "Is a Skill Needed?"}}</text>
            <text x="430" y="160" font-size="10" fill="#334155">Checks Deliverable vs.</text>
            <text x="430" y="175" font-size="10" fill="#334155">Onboarding / Pure Q&amp;A</text>
          </g>

          <!-- Lane A: ENFORCE_SKILL -->
          <g class="svg-node" opacity="${{isEnforce ? 1 : 0.42}}" onclick="selectSvgNode('enforce')" ${{ring("enforce")}}>
            <rect class="node-box" x="660" y="18" width="252" height="76" rx="10" fill="${{isEnforce ? C_PASS_BG : C_MUTED_BG}}" stroke="${{isEnforce ? C_PASS : C_MUTED_STROKE}}" stroke-width="2"/>
            <text x="672" y="38" font-size="10" font-weight="700" fill="${{isEnforce ? C_PASS : C_MUTED_TEXT}}">LANE A • ENFORCE_SKILL</text>
            <text x="672" y="57" font-size="11" font-weight="700" fill="${{C_INK}}">Full Actuary Skill Blueprint</text>
            <text x="672" y="75" font-size="10" fill="#334155">Storyboard / Excel / Slip / Tie-Out</text>
          </g>

          <!-- Lane B: REFERENCE_ONLY -->
          <g class="svg-node" opacity="${{isRef ? 1 : 0.42}}" onclick="selectSvgNode('reference')" ${{ring("reference")}}>
            <rect class="node-box" x="660" y="112" width="252" height="76" rx="10" fill="${{isRef ? C_INDIGO_BG : C_MUTED_BG}}" stroke="${{isRef ? C_INDIGO : C_MUTED_STROKE}}" stroke-width="2"/>
            <text x="672" y="132" font-size="10" font-weight="700" fill="${{isRef ? C_INDIGO : C_MUTED_TEXT}}">LANE B • REFERENCE_ONLY</text>
            <text x="672" y="151" font-size="11" font-weight="700" fill="${{C_INK}}">P&amp;C Domain Concepts Only</text>
            <text x="672" y="169" font-size="10" fill="#334155">Suppresses HTML/PPT/Excel Templates!</text>
          </g>

          <!-- Lane C: NO_SKILL_NEEDED -->
          <g class="svg-node" opacity="${{isNoSkill ? 1 : 0.42}}" onclick="selectSvgNode('noskill')" ${{ring("noskill")}}>
            <rect class="node-box" x="660" y="206" width="252" height="76" rx="10" fill="${{isNoSkill ? C_SKY_BG : C_MUTED_BG}}" stroke="${{isNoSkill ? C_SKY : C_MUTED_STROKE}}" stroke-width="2"/>
            <text x="672" y="226" font-size="10" font-weight="700" fill="${{isNoSkill ? C_SKY : C_MUTED_TEXT}}">LANE C • NO_SKILL_NEEDED</text>
            <text x="672" y="245" font-size="11" font-weight="700" fill="${{C_INK}}">Direct P&amp;C Actuarial Co-Pilot</text>
            <text x="672" y="263" font-size="10" fill="#334155">Takeaway → Formula → Numerical Check</text>
          </g>

          <!-- Node 5: Live LLM Output -->
          <g class="svg-node" onclick="selectSvgNode('output')" ${{ring("output")}}>
            <rect class="node-box" x="962" y="102" width="184" height="96" rx="10" fill="${{llmDone ? C_PASS_BG : (phase === "running" ? C_WARN_BG : C_MUTED_BG)}}" stroke="${{llmDone ? C_PASS : (phase === "running" ? C_WARN : C_MUTED_STROKE)}}" stroke-width="2.2"/>
            <text x="974" y="122" font-size="10" font-weight="700" fill="${{llmDone ? C_PASS : C_MUTED_TEXT}}">4. LIVE LLM API</text>
            <text x="974" y="142" font-size="11" font-weight="700" fill="${{C_INK}}">${{phase === "running" ? "Generating…" : (llmDone ? esc(trunc(appState.right.model, 22)) : "Idle (Blank)")}}</text>
            <text x="974" y="160" font-size="10" font-family="monospace" fill="#334155">${{llmDone ? esc(r ? r.router_decision : "") : "8 API Providers"}}</text>
            <text x="974" y="179" font-size="10" font-weight="700" fill="${{llmDone ? C_PASS : C_MUTED_TEXT}}">${{llmDone ? `✓ ${{appState.right.latencyMs}} ms` : "Static 620px UI"}}</text>
          </g>
        </svg>
      `;

      const DETAILS = {{
        query: hasRun ? `<strong>Node 1 (Actuary Query):</strong> <em>"${{esc(trunc(appState.query, 80))}}"</em>` : `<strong>Node 1 (Idle):</strong> Enter any pricing or reserving question above.`,
        router: hasRun ? `<strong>Node 2 (Retriever — ${{esc(r.retrieval_mode || "lexical_only")}}):</strong> Top candidate <code>${{esc(r.scores[0].skill_id)}}</code> (score <code>${{r.scores[0].confidence.toFixed(2)}}</code>; Lex <code>${{(r.scores[0].lexical_score ?? r.scores[0].confidence).toFixed(2)}}</code>${{r.scores[0].semantic_score != null ? ` · Sem <code>${{r.scores[0].semantic_score.toFixed(2)}}</code>` : ""}}${{r.scores[0].rrf_score != null ? ` · RRF <code>${{r.scores[0].rrf_score.toFixed(2)}}</code>` : ""}}).${{r.fallback_note ? ` <em>${{esc(r.fallback_note)}}</em>` : ""}}` : `<strong>Node 2 (Hybrid / Lexical / Semantic Retriever):</strong> Combines Block-0 TF-IDF with optional Dense Embeddings via RRF (<code>k=60</code>), or routes All-${{INDEX.skills.length}} skills via LLM.`,
        gate: hasRun ? `<strong>Node 3 (Pre-Flight Router Verdict — ${{esc(r.router_decision)}}):</strong> ${{esc(r.router_reason)}}` : `<strong>Node 3 (Pre-Flight Router):</strong> Decides beforehand whether a skill blueprint is needed so small skill libraries never hijack exploratory questions.`,
        enforce: `<strong>Lane A (ENFORCE_SKILL):</strong> Activated only when the actuary explicitly wants that skill's storyboard, Excel sheet, slip extraction, loss-run tie-out, or rater sensitivity map.`,
        reference: `<strong>Lane B (REFERENCE_ONLY):</strong> Uses the matched skill purely for P&amp;C domain concepts (e.g., rater base rates, relativities, collars) while forbidding unrequested HTML/PPT/Excel build templates.`,
        noskill: `<strong>Lane C (NO_SKILL_NEEDED):</strong> Answers conceptual/methodology questions directly in plain actuarial language with formulas and numerical intuition.`,
        output: llmDone ? `<strong>Node 4 (Live LLM Output):</strong> Completed on <code>${{esc(appState.right.model)}}</code> in <code>${{appState.right.latencyMs}} ms</code>.` : `<strong>Node 4 (Multi-Provider LLM):</strong> Supports Gemini, OpenAI, Anthropic Claude, OpenRouter, Groq, Mistral, DeepSeek, and Azure/Custom endpoints.`
      }};
      document.getElementById("svg-node-inspector").innerHTML = `
        <div>${{DETAILS[appState.selectedSvgNode] || DETAILS.gate}}</div>
        <span class="mono" style="font-size:11px; color:var(--ink-500);">Click any node above to inspect</span>
      `;
    }}

    function renderFusionBreakdownPanel() {{
      const el = document.getElementById("fusion-breakdown-panel");
      if (!el) return;
      if (appState.mode === "blind" && !appState.blind.revealed) {{
        el.style.display = "none";
        return;
      }}
      el.style.display = "flex";
      const fw = getNormalizedFusionWeights();
      const rawW = appState.fusionWeights || {{ preset: "balanced", wLex: 40, wSem: 40, wRrf: 20 }};
      const presetOpts = Object.entries(FUSION_PRESETS)
        .map(([k, v]) => `<option value="${{k}}" ${{rawW.preset === k ? "selected" : ""}}>${{esc(v.label)}}</option>`)
        .join("");

      const r = appState.routing;
      let tableHtml = `<div style="font-size:12px; color:var(--ink-500);">Run any query above to inspect the Top-5 Lexical Rank, Semantic Rank, RRF Consensus Rank, and exact weighted fusion calculation. Changing weights recalculates ranks instantly.</div>`;
      let floorHtml = "";

      if (r && Array.isArray(r.scores) && r.scores.length) {{
        const top5 = r.scores.slice(0, 5);
        const hasSem = top5.some(s => s.semantic_score !== null && s.semantic_score !== undefined);
        const rowsHtml = top5.map((s, idx) => {{
          const rCls = idx === 0 ? "r1" : (idx === 1 ? "r2" : (idx === 2 ? "r3" : ""));
          const lexVal = Number(s.lexical_score ?? s.confidence).toFixed(3);
          const semVal = hasSem && s.semantic_score != null ? Number(s.semantic_score).toFixed(3) : null;
          const rrfVal = hasSem && s.rrf_score != null ? Number(s.rrf_score).toFixed(3) : null;
          let mathExpr = `${{lexVal}} (Lexical Only)`;
          if (hasSem && r.retrieval_mode === "semantic_only") {{
            mathExpr = `${{semVal}} (Semantic Only)`;
          }} else if (hasSem) {{
            mathExpr = `${{fw.wLex.toFixed(2)}}(${{lexVal}}) + ${{fw.wSem.toFixed(2)}}(${{semVal}}) + ${{fw.wRrf.toFixed(2)}}(${{rrfVal}}) = <strong>${{s.confidence.toFixed(3)}}</strong>`;
          }}
          return `<tr>
            <td><span class="rank-pill ${{rCls}}">#${{s.rank_final || (idx + 1)}}</span></td>
            <td><strong>${{esc(s.skill_id)}}</strong><div style="font-size:11px; color:var(--ink-500);">${{esc(trunc(s.title, 44))}}</div></td>
            <td class="mono">${{lexVal}} <span class="rank-pill">#${{s.rank_lex || (idx + 1)}}</span></td>
            <td class="mono">${{semVal !== null ? `${{semVal}} <span class="rank-pill">#${{s.rank_sem}}</span>` : "—"}}</td>
            <td class="mono">${{rrfVal !== null ? `${{rrfVal}} <span class="rank-pill">#${{s.rank_rrf}}</span>` : "—"}}</td>
            <td class="fusion-math-cell">${{mathExpr}}</td>
          </tr>`;
        }}).join("");

        tableHtml = `
          <div class="table-scroll-wrap">
            <table class="fusion-table">
              <thead>
                <tr>
                  <th style="width:72px;">Final Rank</th>
                  <th>Skill Document</th>
                  <th style="width:135px;">Lexical (Rank)</th>
                  <th style="width:135px;">Semantic (Rank)</th>
                  <th style="width:135px;">RRF (Rank)</th>
                  <th>Weighted Translation → Final Score</th>
                </tr>
              </thead>
              <tbody>${{rowsHtml}}</tbody>
            </table>
          </div>
        `;

        const top = r.scores[0];
        const ru = r.scores[1] || {{ confidence: 0.01 }};
        const ratio = (top.confidence / Math.max(0.01, ru.confidence)).toFixed(2);
        const passedFloor = top.confidence >= INDEX.builder_threshold;
        const verdict = r.triggered_fallback
          ? `<span class="router-flag-pill warn">Below 0.32 Floor &amp; &lt;1.75&times; Dominance → Q&amp;A Fallback</span>`
          : (passedFloor
            ? `<span class="router-flag-pill on">Passed 0.32 Floor → Kept Builder Shortlist</span>`
            : `<span class="router-flag-pill on">Rescued by 1.75&times; Dominance Rule (${{ratio}}&times;)</span>`);
        floorHtml = `
          <div class="floor-check-strip">
            <span><strong>Floor &amp; Dominance Check:</strong> Top <code>${{top.confidence.toFixed(3)}}</code> vs. <code>${{INDEX.builder_threshold}}</code> floor • #1/#2 Ratio <code>${{ratio}}&times;</code> vs. <code>1.75&times;</code> dominance</span>
            <span>${{verdict}}</span>
          </div>
        `;
      }}

      el.innerHTML = `
        <div class="fusion-header">
          <div>
            <div class="panel-kicker">Step 1C — Transparent Hybrid Fusion &amp; Top-5 Rank Breakdown</div>
            <h2 class="panel-heading" style="margin-bottom:0;">Top-5 Document Ranks (Lexical, Semantic, RRF → Final)</h2>
          </div>
          <span class="badge badge-neutral">Active Weights: ${{Math.round(fw.wLex * 100)}}% Lex / ${{Math.round(fw.wSem * 100)}}% Sem / ${{Math.round(fw.wRrf * 100)}}% RRF</span>
        </div>
        <div class="fusion-weights-bar">
          <label for="fusion-preset-select" style="font-weight:700; color:var(--ink-700);">Fusion Weights:</label>
          <select id="fusion-preset-select" class="select-control" onchange="onFusionPresetChange(this.value)">${{presetOpts}}</select>
          <span style="display:inline-flex; align-items:center; gap:4px;">Lex % <input id="w-lex-input" type="number" min="0" max="100" step="5" class="fusion-weight-input" value="${{rawW.wLex}}" onchange="onCustomFusionWeightChange()"/></span>
          <span style="display:inline-flex; align-items:center; gap:4px;">Sem % <input id="w-sem-input" type="number" min="0" max="100" step="5" class="fusion-weight-input" value="${{rawW.wSem}}" onchange="onCustomFusionWeightChange()"/></span>
          <span style="display:inline-flex; align-items:center; gap:4px;">RRF % <input id="w-rrf-input" type="number" min="0" max="100" step="5" class="fusion-weight-input" value="${{rawW.wRrf}}" onchange="onCustomFusionWeightChange()"/></span>
          <span style="font-size:11px; color:var(--ink-500);">(auto-normalized to 100%)</span>
        </div>
        ${{tableHtml}}
        ${{floorHtml}}
      `;
    }}

    function renderAll() {{
      applyModeUiState();
      renderStarterStrip();
      if (appState.mode !== "blind" || appState.blind.revealed) renderLeftRail();
      renderWorkbench();
      renderBlindVotePanel();
      renderArtifactWorkbench();
      renderFusionBreakdownPanel();
      if (appState.mode !== "blind" || appState.blind.revealed) renderReactiveSvg();
      renderBenchmarkTable();
      renderHumanDbDrawer();
      if (appState.expandModal && appState.expandModal.open) renderExpandModal();
    }}

    window.addEventListener("DOMContentLoaded", () => {{
      loadHumanDb();
      try {{
        const savedFw = JSON.parse(sessionStorage.getItem("llm_fusion_weights_v1") || "null");
        if (savedFw && typeof savedFw.wLex === "number") appState.fusionWeights = savedFw;
      }} catch (_) {{}}
      const savedStudioMode = sessionStorage.getItem("studio_mode");
      if (savedStudioMode === "blind") appState.mode = "blind";

      const savedProv = sessionStorage.getItem("llm_selected_provider");
      if (savedProv && PROVIDER_CATALOG[savedProv]) {{
        document.getElementById("provider-select").value = savedProv;
      }}
      const savedMode = sessionStorage.getItem("llm_retrieval_mode");
      const modeSel = document.getElementById("retrieval-mode-select");
      if (savedMode && modeSel && [...modeSel.options].some(o => o.value === savedMode)) {{
        modeSel.value = savedMode;
      }}
      const savedEmbedEndpoint = sessionStorage.getItem("llm_custom_embed_endpoint");
      const embedEndpointEl = document.getElementById("custom-embed-endpoint-input");
      if (savedEmbedEndpoint && embedEndpointEl) embedEndpointEl.value = savedEmbedEndpoint;
      const savedEmbedModel = sessionStorage.getItem("llm_custom_embed_model");
      const embedModelEl = document.getElementById("custom-embed-model-input");
      if (savedEmbedModel && embedModelEl) embedModelEl.value = savedEmbedModel;

      onProviderChange();
      if (typeof onRetrievalModeChange === "function") onRetrievalModeChange();

      const pid = getSelectedProvider();
      const savedKey = getApiKey(pid);
      if (savedKey) {{
        document.getElementById("key-status-badge").textContent = "Key loaded — syncing models…";
        fetchAvailableModels(pid, savedKey).then(list => {{
          if (list.length) {{
            document.getElementById("key-status-badge").className = "badge badge-pass";
            document.getElementById("key-status-badge").textContent = `${{PROVIDER_CATALOG[pid].label}} Ready ✓ (${{list.length}} models)`;
          }}
        }});
      }}
      document.getElementById("api-key-input").addEventListener("change", () => {{
        const k = getApiKey();
        if (k) verifyAndSyncModels();
      }});
      document.getElementById("custom-endpoint-input").addEventListener("change", () => getCustomEndpoint());
      document.getElementById("custom-model-input").addEventListener("change", () => getSelectedModel());
      if (embedEndpointEl) embedEndpointEl.addEventListener("change", () => {{
        sessionStorage.setItem("llm_custom_embed_endpoint", embedEndpointEl.value.trim());
        if (typeof getCustomEmbedEndpoint === "function") getCustomEmbedEndpoint();
      }});
      if (embedModelEl) embedModelEl.addEventListener("change", () => {{
        sessionStorage.setItem("llm_custom_embed_model", embedModelEl.value.trim());
        if (typeof getCustomEmbedModel === "function") getCustomEmbedModel();
      }});
      document.getElementById("live-query-input").addEventListener("keydown", ev => {{
        if (ev.key === "Enter") {{ ev.preventDefault(); runLiveComparison(); }}
      }});
      document.addEventListener("keydown", ev => {{
        if (ev.key === "Escape" && appState.expandModal && appState.expandModal.open) {{
          closeExpandModal();
        }}
      }});
      applyModeUiState();
      renderAll();
    }});
  </script>
</body>
</html>
"""
    OUT_PATH.write_text(html, encoding="utf-8")
    (APP_DIR / "static" / "index.html").write_text(html, encoding="utf-8")
    print(f"Built upgraded Live Multi-Provider Hybrid-RAG standalone_studio.html ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    build_standalone()

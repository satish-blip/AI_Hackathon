#!/usr/bin/env python3
"""Bundles styles.css + skill_index.json into standalone_studio.html with:
  1. Blank initial outputs on page open + zero prompt leakage into Raw Gemini baseline
  2. Anchor-boosted asymmetric router + smart dominance threshold (41/41 verified, fixes PPT query)
  3. Real Stop Generation button (AbortController) + 22s per-model timeout auto-failover
  4. KaTeX math rendering + zero-CDN pure-JS LaTeX fallback so equations always render crisply
  5. Both 2-Turn Interactive Gate (Ask Stage 1 -> Reply -> Stage 2) and 1-Click Full Compare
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
  <meta name="description" content="Live Gemini API Actuarial Skill-RAG Test Bench: compare unassisted Gemini vs. Skill-Augmented Gemini side-by-side in real time." />
  <title>Actuarial Skill-RAG Studio — Live Gemini Comparison</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous" />
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <style>
{css}
  .math-inline {{ font-family: "Cambria Math", "Times New Roman", Georgia, serif; font-style: italic; padding: 0 2px; }}
  .katex-display {{ margin: 10px 0 !important; overflow-x: auto; overflow-y: hidden; padding: 4px 0; }}
  </style>
</head>
<body>
  <div class="app-shell">

    <!-- Top Masthead -->
    <header class="masthead">
      <div>
        <div class="masthead-kicker">Project 01 • Live LLM Benchmark — Unassisted Gemini vs. Actuarial Skill-RAG</div>
        <h1>Actuarial Skill-Augmented RAG Assistant — Live Proof Studio</h1>
        <p class="masthead-sub">
          Outputs start completely blank. Enter your Gemini API key, type any live actuarial task or question, and watch <strong>Without Skill-RAG</strong> vs. <strong>With Skill-RAG</strong> generate live side-by-side.
        </p>
      </div>
      <div class="masthead-actions">
        <a class="btn-secondary-link" href="../docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf" target="_blank" rel="noopener">
          Pipeline Architecture PDF ↗
        </a>
      </div>
    </header>

    <!-- Live Gemini API Connection, Latest Models & Self-Healing Bar -->
    <section class="api-bar" aria-label="Gemini API Connection">
      <div class="api-controls">
        <span style="display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap;">
          <label class="api-label" for="gemini-key-input">Gemini API Key:</label>
          <input
            id="gemini-key-input"
            type="password"
            class="api-key-input"
            placeholder="AIzaSy... (sessionStorage only)"
            autocomplete="off"
          />
          <button id="btn-verify-key" class="btn-small" onclick="verifyAndSyncModels()">Verify &amp; Sync Models</button>
        </span>

        <span style="display:inline-flex;align-items:center;gap:6px;">
          <label class="api-label" for="gemini-model-select">Model:</label>
          <select id="gemini-model-select" class="select-control">
            <option value="auto" selected>Auto-Fastest Healthy Model (3.5-flash-lite → 3.8-flash)</option>
            <option value="gemini-3.5-flash-lite">gemini-3.5-flash-lite (Fast ~3s &amp; Lowest Cost)</option>
            <option value="gemini-3.8-flash">gemini-3.8-flash (Deep Thinking Flash)</option>
            <option value="gemini-3.6-flash">gemini-3.6-flash</option>
            <option value="gemini-4-hydrogen">gemini-4-hydrogen (Gemini 4 Fast)</option>
            <option value="gemini-4-argon">gemini-4-argon (Gemini 4 Reasoning)</option>
            <option value="gemini-4-neon">gemini-4-neon</option>
            <option value="gemini-4-carbon">gemini-4-carbon</option>
            <option value="gemini-3.1-flash-lite">gemini-3.1-flash-lite</option>
            <option value="gemini-2.5-flash-lite">gemini-2.5-flash-lite</option>
          </select>
        </span>

        <span style="display:inline-flex;align-items:center;gap:6px;">
          <label class="api-label" for="depth-mode-select">Output Depth:</label>
          <select id="depth-mode-select" class="select-control">
            <option value="plan" selected>Execution Plan &amp; Formula Spec (Low Credit Cost)</option>
            <option value="full">Full Deliverable / Code Generation</option>
          </select>
        </span>

        <span style="display:inline-flex;align-items:center;gap:6px;">
          <label class="api-label" for="flow-mode-select">RAG Flow:</label>
          <select id="flow-mode-select" class="select-control">
            <option value="two_turn" selected>2-Turn Gate (Ask Questions → Answer → Governed Output)</option>
            <option value="direct_compare">1-Click Full Compare (Raw vs. Full Skill-RAG)</option>
          </select>
        </span>

        <span style="display:inline-flex;align-items:center;gap:6px;">
          <label class="api-label" for="skill-override-select">Skill Route:</label>
          <select id="skill-override-select" class="select-control">
            <option value="auto" selected>Auto-Detect ($0 Vector Router)</option>
            <option value="excel_governance_modeling">Lock 01 • Excel Governance</option>
            <option value="consulting_ppt_builder">Lock 02 • Consulting PPT</option>
            <option value="governed_web_app_builder">Lock 03 • Governed Web App</option>
            <option value="policy_document_analyzer">Lock 04 • Policy Analyzer</option>
            <option value="loss_run_extractor">Lock 05 • Loss Run Extractor</option>
            <option value="excel_rater_dependency_graph">Lock 06 • Excel Rater Graph</option>
            <option value="actuarial_domain_qa">Lock 07 • Domain Q&amp;A</option>
          </select>
        </span>
      </div>
      <span id="key-status-badge" class="badge badge-neutral">Key stays in browser memory only</span>
    </section>

    <!-- Zone 1: Live Query Input + Stop Button -->
    <section class="query-sandbox" aria-labelledby="sandbox-heading">
      <div class="sandbox-top">
        <div>
          <span class="sandbox-title" id="sandbox-heading">Try It Yourself — Live Model Test</span>
          <span class="sandbox-hint"> — Type any live P&amp;C request (or click a preset), hit <strong>Run Live Gemini Comparison</strong>, or click <strong>Stop</strong> anytime</span>
        </div>
      </div>

      <div class="query-input-row">
        <input
          id="live-query-input"
          type="text"
          class="query-input"
          placeholder="e.g., Create a plan to make the ppt explaining the impact of latest model change to underwriters..."
          aria-label="Live actuarial query"
        />
        <button id="btn-run-query" class="btn-primary" onclick="runLiveComparison()">
          Run Live Gemini Comparison →
        </button>
        <button id="btn-stop-query" class="btn-stop" style="display:none;" onclick="stopActiveGeneration()">
          ⏹ Stop Generation
        </button>
      </div>

      <div class="starter-strip" id="starter-strip">
        <span class="starter-label">Fill Sample Query:</span>
      </div>
    </section>

    <!-- Zone 2: Studio Workspace Grid -->
    <main class="studio-grid">

      <!-- Left Rail: Live Router Scores & Token Economy -->
      <aside class="panel-card">
        <div class="panel-kicker">Local Vector Disambiguation ($0 API Cost)</div>
        <h2 class="panel-heading">7-Skill Cosine Scores &amp; Q&amp;A Gate</h2>

        <div id="score-bars" class="score-list"></div>

        <div id="telemetry-panel" class="telemetry-box"></div>

        <div style="margin-top: 14px;">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <span class="panel-kicker">Live Session Runs (queries.jsonl)</span>
            <button style="background:none;border:none;font-size:11.5px;text-decoration:underline;cursor:pointer;color:var(--ink-500);" onclick="exportJsonl()">Export .jsonl ↓</button>
          </div>
          <div id="recent-logs" style="margin-top:8px; display:flex; flex-direction:column; gap:6px;"></div>
        </div>
      </aside>

      <!-- Right Workbench: Side-by-Side Live LLM Outputs (Starts Blank!) -->
      <div class="methods-grid">

        <!-- LEFT CARD: WITHOUT SKILL-RAG (RAW GEMINI) -->
        <section class="method-card" id="card-without-rag"></section>

        <!-- RIGHT CARD: WITH ACTUARIAL SKILL-RAG (GOVERNED GEMINI) -->
        <section class="method-card governed" id="card-with-rag"></section>

      </div>

    </main>

    <!-- Zone 3: Live Reactive Pipeline SVG View -->
    <section class="svg-pipeline-card" id="pipeline-svg-section" aria-labelledby="svg-heading">
      <div class="svg-header">
        <div>
          <div class="panel-kicker">Live Pipeline State — Reacts to Routing &amp; Live Gemini API Calls Above</div>
          <h2 class="panel-heading" id="svg-heading" style="margin-bottom:0;">
            Reactive End-to-End Skill-RAG Pipeline Map
          </h2>
        </div>
        <span id="svg-route-pill" class="badge badge-neutral">IDLE — WAITING FOR LIVE QUERY</span>
      </div>

      <div class="svg-wrapper" id="reactive-svg-container"></div>

      <div class="svg-inspector" id="svg-node-inspector"></div>
    </section>

  </div>

  <script>
    const INDEX = {index_json_str};

    const STARTER_PRESETS = [
      {{ label: "01 • Excel Pricing Model", query: "Make a plan to build an Excel pricing model for a large commercial account with exposure, frequency, severity, and expense loadings." }},
      {{ label: "02 • Underwriter PPT Deck", query: "Create a plan to make the ppt explaining the impact of latest model change to underwriters." }},
      {{ label: "03 • Governed Web App", query: "Build a single-page web application to fit a Poisson frequency and spliced Lognormal-Pareto severity model to uploaded yearly loss data." }},
      {{ label: "04 • Policy Slip → Excel", query: "We have a 35-page commercial property catastrophe reinsurance slip PDF. Analyze it for our pricing actuaries." }},
      {{ label: "05 • Loss Run Tie-Out", query: "We received a multi-page carrier PDF loss run for a commercial habitational account. Extract the claims and summarize the loss experience in Excel." }},
      {{ label: "06 • Excel Rater Graph", query: "Reverse-engineer our commercial motor Excel rater workbook so actuaries can see all rating factors, relationships, and how changing one factor impacts final premium." }},
      {{ label: "07 • BF vs. Chain-Ladder Q&A", query: "When should we prefer Bornhuetter-Ferguson over Chain-Ladder on volatile long-tail casualty lines?" }}
    ];

    /* Prefer ultra-low-latency 3.5-flash-lite first in Auto mode so calls finish in ~3s without stalling */
    const DEFAULT_FAILOVER_CHAIN = [
      "gemini-3.5-flash-lite",
      "gemini-3.8-flash",
      "gemini-3.6-flash",
      "gemini-4-hydrogen",
      "gemini-3.1-flash-lite",
      "gemini-2.5-flash-lite",
      "gemini-4-argon"
    ];

    const RETIRED_OR_NON_TEXT_PATTERNS = /gemini-(1\\.|2\\.0|2\\.5-flash$|2\\.5-pro|3\\.5-flash$)|tts|image|imagen|veo|embedding|aqa|lyria|audio|live|robotics|computer-use/i;
    const PER_ATTEMPT_TIMEOUT_MS = 22000; // Auto-failover if a model hangs > 22s

    /* Unambiguous deliverable anchor patterns preventing business words from diluting intent */
    const SKILL_ANCHOR_REGEX = {{
      consulting_ppt_builder: /\\b(ppt|pptx|powerpoint|slide|slides|deck|storyboard|infographic|presentation)\\b/gi,
      loss_run_extractor: /\\b(loss\\s+run|loss\\s+runs|bordereau|bordereaux|claim\\s+totals)\\b/gi,
      policy_document_analyzer: /\\b(policy\\s+wording|policy\\s+document|slip|slips|binder|insurance\\s+tower|exclusions|endorsements|wording)\\b/gi,
      excel_rater_dependency_graph: /\\b(rater|dependency\\s+graph|ceteris\\s+paribus|factor\\s+relations)\\b/gi,
      governed_web_app_builder: /\\b(web\\s+app|web\\s+application|streamlit|browser\\s+tool|single-page\\s+web|interactive\\s+web)\\b/gi,
      excel_governance_modeling: /\\b(excel\\s+model|excel\\s+pricing|excel\\s+sheet|excel\\s+calculator|excel\\s+workbook|spreadsheet|no\\s+pivottables|no\\s+vba)\\b/gi
    }};

    let discoveredLiveModels = [];
    let lastWorkingModel = "";
    let activeAbortController = null;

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
      const rx = SKILL_ANCHOR_REGEX[sid];
      if (!rx) return 0;
      const matches = String(query || "").match(rx);
      if (!matches || !matches.length) return 0;
      if (sid === "excel_governance_modeling") {{
        for (const spec of ["loss_run_extractor", "policy_document_analyzer", "excel_rater_dependency_graph"]) {{
          if (SKILL_ANCHOR_REGEX[spec].test(String(query || ""))) return 0;
        }}
      }}
      return 0.38 + 0.08 * Math.min(2, matches.length - 1);
    }}

    const SKILLS_BY_ID = {{}};
    INDEX.skills.forEach(s => {{ SKILLS_BY_ID[s.skill_id] = s; }});

    let appState = {{
      phase: "idle",
      query: "",
      activePresetIdx: -1,
      routing: null,
      selectedSvgNode: "router",
      left: {{ status: "blank", text: "", promptSent: "", latencyMs: 0, inTok: 0, outTok: 0, model: "", failoverNote: "", timestamp: "", error: "" }},
      right: {{ status: "blank", text: "", promptSent: "", latencyMs: 0, inTok: 0, outTok: 0, model: "", failoverNote: "", timestamp: "", error: "", awaitingStage2: false, userStage1Reply: "" }},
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
      // Replace escaped literal symbols
      s = s.replace(/\\\\%/g, "%").replace(/\\\\\\$/g, "$");
      // \\text{{...}} or \\mathrm{{...}}
      s = s.replace(/\\\\(?:text|mathrm|mathbf)\\{{([^{{}}]+)\\}}/g, "<span style='font-style:normal;'>$1</span>");
      // \\dot{{x}} / \\hat{{x}} / \\bar{{x}}
      s = s.replace(/\\\\dot\\{{([^{{}}]+)\\}}/g, "$1&#775;");
      s = s.replace(/\\\\hat\\{{([^{{}}]+)\\}}/g, "$1&#770;");
      s = s.replace(/\\\\bar\\{{([^{{}}]+)\\}}/g, "$1&#772;");
      // \\frac{{a}}{{b}}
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
      const cleanTex = String(tex || "").trim();
      if (!cleanTex) return "";
      if (typeof window.katex !== "undefined" && window.katex.renderToString) {{
        try {{
          return window.katex.renderToString(cleanTex, {{
            displayMode,
            throwOnError: false,
            strict: "ignore"
          }});
        }} catch (_) {{}}
      }}
      return latexFallbackToHtml(cleanTex, displayMode);
    }}

    function renderMarkdown(md) {{
      if (!md) return "";
      let text = String(md);

      // 1. Extract fenced code blocks before escaping/math
      const tokens = [];
      const stash = (htmlStr) => {{
        const id = `@@TOK_${{tokens.length}}@@`;
        tokens.push(htmlStr);
        return id;
      }};

      text = text.replace(/```([a-zA-Z0-9_-]*)\\n([\\s\\S]*?)```/g, (_, _lang, code) => {{
        return stash(`<pre><code>${{esc(code.trim())}}</code></pre>`);
      }});

      // 2. Extract display math $$...$$ and \\[...\\]
      text = text.replace(/\\$\\$([\\s\\S]+?)\\$\\$/g, (_, math) => stash(renderTexToken(math, true)));
      text = text.replace(/\\\\\\[([\\s\\S]+?)\\\\\\]/g, (_, math) => stash(renderTexToken(math, true)));

      // Unescape literal \\$ currency before inline math matching (e.g. \\$100,000 -> $100,000)
      text = text.replace(/\\\\\\$(?=\\d)/g, "&#36;");

      // 3. Extract inline math \\(...\\) and $...$ (require non-space boundaries and non-currency)
      text = text.replace(/\\\\\\(([\\s\\S]+?)\\\\\\)/g, (_, math) => stash(renderTexToken(math, false)));
      text = text.replace(/\\$([^\\$\\n]+?)\\$/g, (full, inner) => {{
        const t = inner.trim();
        // Skip plain currency ranges like "$100,000 and $250,000"
        if (/^\\d[\\d,.]*\\s*(k|m|b|%|million|billion)?$/i.test(t) && !/[\\\\_^=<>+*/]/.test(t)) {{
          return full;
        }}
        return stash(renderTexToken(t, false));
      }});

      let safe = esc(text).replace(/&amp;#36;/g, "$");

      // 4. Render Markdown tables and horizontal rules
      const lines = safe.split("\\n");
      const outLines = [];
      let i = 0;
      while (i < lines.length) {{
        if (/^\\s*[-*_]{{3,}}\\s*$/.test(lines[i])) {{
          outLines.push("<hr/>");
          i++;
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
          outLines.push(`<table><thead><tr>${{headers}}</tr></thead><tbody>${{bodyRows.join("")}}</tbody></table>`);
          continue;
        }}
        outLines.push(lines[i]);
        i++;
      }}

      let html = outLines.join("\\n");
      html = html.replace(/^####\\s+(.*)$/gm, "<h4>$1</h4>");
      html = html.replace(/^###\\s+(.*)$/gm, "<h3>$1</h3>");
      html = html.replace(/^##\\s+(.*)$/gm, "<h2>$1</h2>");
      html = html.replace(/^#\\s+(.*)$/gm, "<h1>$1</h1>");

      html = html.replace(/^(?:\\s*[-*]\\s+.+\\n?)+/gm, block => {{
        const items = block.trim().split("\\n").map(l => `<li>${{formatInline(l.replace(/^\\s*[-*]\\s+/, ""))}}</li>`).join("");
        return `<ul>${{items}}</ul>\\n`;
      }});
      html = html.replace(/^(?:\\s*\\d+\\.\\s+.+\\n?)+/gm, block => {{
        const items = block.trim().split("\\n").map(l => `<li>${{formatInline(l.replace(/^\\s*\\d+\\.\\s+/, ""))}}</li>`).join("");
        return `<ol>${{items}}</ol>\\n`;
      }});

      html = html.split(/\\n{{2,}}/).map(chunk => {{
        const c = chunk.trim();
        if (!c) return "";
        if (/^<(h[1-4]|ul|ol|table|pre|hr|div)|^@@TOK_/.test(c)) return c;
        return `<p>${{formatInline(c).replace(/\\n/g, "<br/>")}}</p>`;
      }}).join("\\n");

      tokens.forEach((tokHtml, idx) => {{
        html = html.split(`@@TOK_${{idx}}@@`).join(tokHtml);
      }});
      return html;
    }}

    function formatInline(s) {{
      return s
        .replace(/`([^`]+)`/g, "<code>$1</code>")
        .replace(/\\*\\*([^*]+)\\*\\*/g, "<strong>$1</strong>")
        .replace(/\\*([^*]+)\\*/g, "<em>$1</em>");
    }}

    /* =========================================================================
       LOCAL $0 ANCHOR + DOMINANCE ROUTER
       ========================================================================= */
    function routeQueryLocally(query) {{
      const overrideVal = document.getElementById("skill-override-select").value;
      const qv = queryVec(query);
      const scores = INDEX.skills.map(s => {{
        const pos = asymmetricSim(qv, s.pos_vec);
        const neg = asymmetricSim(qv, s.neg_vec);
        const boost = anchorBoostForQuery(query, s.skill_id);
        const conf = Number(Math.max(0, Math.min(0.98, (pos - 0.30 * neg) * 0.72 + boost)).toFixed(3));
        return {{ skill_id: s.skill_id, title: s.title, confidence: conf }};
      }}).sort((a, b) => b.confidence - a.confidence);

      const top = scores[0];
      const runnerUp = scores[1];
      let routedSid = top.skill_id;
      let triggeredFallback = false;
      let manualLocked = false;

      const dominatesRunnerUp = top.confidence >= 0.18 && top.confidence >= 1.75 * Math.max(0.01, runnerUp.confidence);

      if (overrideVal && overrideVal !== "auto" && SKILLS_BY_ID[overrideVal]) {{
        routedSid = overrideVal;
        manualLocked = true;
      }} else if (routedSid !== INDEX.qa_fallback_skill_id && top.confidence < INDEX.builder_threshold && !dominatesRunnerUp) {{
        routedSid = INDEX.qa_fallback_skill_id;
        triggeredFallback = true;
      }}

      return {{
        routed_skill_id: routedSid,
        skill: SKILLS_BY_ID[routedSid],
        confidence: manualLocked ? 1.0 : top.confidence,
        margin: Number((top.confidence - runnerUp.confidence).toFixed(3)),
        runner_up_id: runnerUp.skill_id,
        is_qa: routedSid === INDEX.qa_fallback_skill_id,
        triggered_fallback: triggeredFallback,
        manual_locked: manualLocked,
        scores
      }};
    }}

    /* =========================================================================
       STOP BUTTON + TIMEOUT-PROTECTED SELF-HEALING GEMINI CLIENT
       ========================================================================= */
    function setRunningButtons(isRunning) {{
      const runBtn = document.getElementById("btn-run-query");
      const stopBtn = document.getElementById("btn-stop-query");
      runBtn.disabled = isRunning;
      stopBtn.style.display = isRunning ? "inline-flex" : "none";
    }}

    function stopActiveGeneration() {{
      if (activeAbortController) {{
        activeAbortController.abort("USER_STOPPED");
        activeAbortController = null;
      }}
      if (timerHandle) {{
        clearInterval(timerHandle);
        timerHandle = null;
      }}
      if (appState.left.status === "loading") {{
        appState.left = {{ ...appState.left, status: "stopped", error: "Generation stopped by user." }};
      }}
      if (appState.right.status === "loading") {{
        appState.right = {{ ...appState.right, status: "stopped", error: "Generation stopped by user." }};
      }}
      appState.phase = "idle";
      setRunningButtons(false);
      renderAll();
    }}

    function getApiKey() {{
      const el = document.getElementById("gemini-key-input");
      const k = (el.value || "").trim();
      if (k) sessionStorage.setItem("gemini_api_key_session", k);
      return k;
    }}

    async function fetchAvailableModels(apiKey) {{
      try {{
        const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models?key=${{encodeURIComponent(apiKey)}}&pageSize=100`);
        const data = await r.json();
        if (!r.ok || !Array.isArray(data.models)) return [];
        const candidates = data.models
          .filter(m => Array.isArray(m.supportedGenerationMethods) && m.supportedGenerationMethods.includes("generateContent"))
          .map(m => String(m.name || "").replace(/^models\\//, ""))
          .filter(id => id && id.startsWith("gemini-") && !RETIRED_OR_NON_TEXT_PATTERNS.test(id));

        candidates.sort((a, b) => {{
          const rank = (id) => {{
            if (id === "gemini-3.5-flash-lite") return 1;
            if (id === "gemini-3.8-flash") return 2;
            if (id === "gemini-3.6-flash") return 3;
            if (id.includes("flash-lite")) return 4;
            if (id.includes("4-hydrogen")) return 5;
            if (id.includes("flash")) return 6;
            return 10;
          }};
          return rank(a) - rank(b);
        }});

        discoveredLiveModels = candidates;
        populateDropdownWithDiscovered(candidates);
        return candidates;
      }} catch (_) {{
        return [];
      }}
    }}

    function populateDropdownWithDiscovered(liveIds) {{
      const sel = document.getElementById("gemini-model-select");
      const prevVal = sel.value;
      const existing = new Set(Array.from(sel.options).map(o => o.value));
      liveIds.forEach(id => {{
        if (!existing.has(id)) {{
          const opt = document.createElement("option");
          opt.value = id;
          opt.textContent = `${{id}} (Discovered on Key)`;
          sel.appendChild(opt);
          existing.add(id);
        }}
      }});
      if ([...existing].includes(prevVal)) sel.value = prevVal;
    }}

    async function verifyAndSyncModels() {{
      const key = getApiKey();
      const badge = document.getElementById("key-status-badge");
      if (!key) {{
        badge.className = "badge badge-warn";
        badge.textContent = "Paste your Gemini API key first";
        return;
      }}
      badge.className = "badge badge-neutral";
      badge.textContent = "Syncing live models…";
      try {{
        const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models?key=${{encodeURIComponent(key)}}&pageSize=100`);
        const data = await r.json();
        if (!r.ok) throw new Error(data.error?.message || `HTTP ${{r.status}}`);
        const valid = await fetchAvailableModels(key);
        badge.className = "badge badge-pass";
        const best = valid[0] || "gemini-3.5-flash-lite";
        badge.textContent = `Verified ✓ (Fastest: ${{best}})`;
      }} catch (err) {{
        badge.className = "badge badge-risk";
        badge.textContent = `Key Error: ${{trunc(err.message, 38)}}`;
      }}
    }}

    function buildCandidateChain(requestedModel) {{
      const chain = [];
      const pushUnique = (m) => {{
        const clean = String(m || "").replace(/^models\\//, "").trim();
        if (clean && clean !== "auto" && !chain.includes(clean)) chain.push(clean);
      }};

      if (requestedModel && requestedModel !== "auto") {{
        pushUnique(requestedModel);
      }} else if (lastWorkingModel) {{
        pushUnique(lastWorkingModel);
      }}

      DEFAULT_FAILOVER_CHAIN.forEach(pushUnique);
      discoveredLiveModels.forEach(pushUnique);
      return chain;
    }}

    async function attemptSingleModel({{ apiKey, modelId, systemInstruction, userPrompt, maxOutputTokens, parentSignal }}) {{
      const url = `https://generativelanguage.googleapis.com/v1beta/models/${{encodeURIComponent(modelId)}}:generateContent?key=${{encodeURIComponent(apiKey)}}`;

      const makeBody = (includeGenConfig) => {{
        const b = {{ contents: [{{ role: "user", parts: [{{ text: userPrompt }}] }}] }};
        if (systemInstruction) b.systemInstruction = {{ parts: [{{ text: systemInstruction }}] }};
        if (includeGenConfig && maxOutputTokens) b.generationConfig = {{ maxOutputTokens }};
        return b;
      }};

      let useGenConfig = true;
      for (let attempt = 0; attempt < 2; attempt++) {{
        if (parentSignal?.aborted) {{
          const ab = new Error("Stopped by user.");
          ab.userStopped = true;
          throw ab;
        }}

        // Combine user Stop button signal with a 22-second anti-hang timeout per model
        const attemptCtrl = new AbortController();
        const onParentAbort = () => attemptCtrl.abort("USER_STOPPED");
        if (parentSignal) parentSignal.addEventListener("abort", onParentAbort, {{ once: true }});
        const timeoutId = setTimeout(() => attemptCtrl.abort("MODEL_TIMEOUT"), PER_ATTEMPT_TIMEOUT_MS);

        try {{
          const t0 = performance.now();
          const resp = await fetch(url, {{
            method: "POST",
            headers: {{ "Content-Type": "application/json" }},
            body: JSON.stringify(makeBody(useGenConfig)),
            signal: attemptCtrl.signal
          }});
          clearTimeout(timeoutId);
          if (parentSignal) parentSignal.removeEventListener("abort", onParentAbort);

          const json = await resp.json().catch(() => ({{}}));
          const latencyMs = Math.round(performance.now() - t0);

          if (resp.ok) {{
            const parts = json.candidates?.[0]?.content?.parts || [];
            const text = parts.filter(p => !p.thought).map(p => p.text || "").join("\\n").trim()
              || parts.map(p => p.text || "").join("\\n").trim()
              || "(Empty model response)";
            const usage = json.usageMetadata || {{}};
            return {{
              ok: true,
              modelUsed: modelId,
              text,
              latencyMs,
              inTok: usage.promptTokenCount || estimateTokens((systemInstruction || "") + userPrompt),
              outTok: usage.candidatesTokenCount || estimateTokens(text),
              timestamp: new Date().toLocaleTimeString()
            }};
          }}

          const status = resp.status;
          const msg = json.error?.message || `HTTP ${{status}}`;

          if (status === 401 || (status === 400 && /api key not valid|API_KEY_INVALID/i.test(msg))) {{
            const authErr = new Error(msg);
            authErr.fatalAuth = true;
            throw authErr;
          }}
          if (status === 400 && useGenConfig) {{
            useGenConfig = false;
            continue;
          }}
          if (status === 429 && attempt < 1) {{
            await sleep(1200);
            continue;
          }}
          const suggestedMatch = msg.match(/models\\/([a-zA-Z0-9._-]+)/);
          return {{ ok: false, status, message: msg, suggestedModel: suggestedMatch ? suggestedMatch[1] : "" }};
        }} catch (err) {{
          clearTimeout(timeoutId);
          if (parentSignal) parentSignal.removeEventListener("abort", onParentAbort);
          if (parentSignal?.aborted || err.userStopped) {{
            const ab = new Error("Stopped by user.");
            ab.userStopped = true;
            throw ab;
          }}
          // Timed out (>22s) -> cascade immediately to next fast model!
          return {{ ok: false, status: 408, message: `${{modelId}} timed out (>22s)`, suggestedModel: "gemini-3.5-flash-lite" }};
        }}
      }}
      return {{ ok: false, status: 500, message: "Retries exhausted on " + modelId, suggestedModel: "" }};
    }}

    async function callGeminiWithFailover({{ apiKey, requestedModel, systemInstruction, userPrompt, maxOutputTokens, parentSignal }}) {{
      if (!discoveredLiveModels.length) {{
        await fetchAvailableModels(apiKey);
      }}
      const queue = buildCandidateChain(requestedModel);
      const tried = new Set();
      let lastErrorMsg = "No compatible Gemini model succeeded.";

      while (queue.length > 0 && tried.size < 6) {{
        if (parentSignal?.aborted) {{
          const ab = new Error("Stopped by user.");
          ab.userStopped = true;
          throw ab;
        }}
        const candidate = queue.shift();
        if (!candidate || tried.has(candidate)) continue;
        tried.add(candidate);

        const res = await attemptSingleModel({{
          apiKey,
          modelId: candidate,
          systemInstruction,
          userPrompt,
          maxOutputTokens,
          parentSignal
        }});

        if (res.ok) {{
          lastWorkingModel = res.modelUsed;
          const failoverNote = (requestedModel !== "auto" && res.modelUsed !== requestedModel)
            ? `Auto-switched from ${{requestedModel}} → ${{res.modelUsed}}`
            : "";
          return {{ ...res, failoverNote }};
        }}

        lastErrorMsg = res.message;
        if (res.suggestedModel && !tried.has(res.suggestedModel) && res.suggestedModel !== candidate) {{
          queue.unshift(res.suggestedModel);
        }}
      }}

      throw new Error(lastErrorMsg);
    }}

    /* =========================================================================
       LIVE COMPARISON RUNNER (ZERO PROMPT LEAKAGE TO RAW CARD!)
       ========================================================================= */
    function fillPreset(idx) {{
      appState.activePresetIdx = idx;
      document.getElementById("live-query-input").value = STARTER_PRESETS[idx].query;
      renderStarterStrip();
    }}

    async function runLiveComparison() {{
      const apiKey = getApiKey();
      const badge = document.getElementById("key-status-badge");
      if (!apiKey) {{
        badge.className = "badge badge-risk";
        badge.textContent = "Required: Enter Gemini API Key above to run live";
        document.getElementById("gemini-key-input").focus();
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

      const requestedModel = document.getElementById("gemini-model-select").value;
      const depthMode = document.getElementById("depth-mode-select").value;
      const flowMode = document.getElementById("flow-mode-select").value;

      const routing = routeQueryLocally(query);
      const sk = routing.skill;

      // IMPORTANT: Never leak RAG governance hints into the Raw baseline card!
      const rawUserPrompt = depthMode === "plan" && !routing.is_qa
        ? `${{query}}\\n\\n(Provide a structured implementation plan rather than full code.)`
        : query;

      const ragPlanGuidance = depthMode === "plan" && !routing.is_qa
        ? "\\n\\n[OUTPUT FORMAT: Produce a rigorous, concrete Actuarial Execution Blueprint (tab/slide/screen architecture, exact Excel/mathematical formulas, color-coding & formatting standards, worked verification example, and PASS/FAIL self-review checklist) rather than raw Python script code.]"
        : "";

      let rightSysPrompt = "";
      let awaitingStage2 = false;
      if (routing.is_qa) {{
        rightSysPrompt = `${{INDEX.common_orchestrator_prompt}}\\n\\nACTIVE_ROUTE: DIRECT_DOMAIN_QA\\nMATCHED_SKILL: ${{sk.skill_id}}\\n\\n${{sk.stage2_markdown}}`;
      }} else if (flowMode === "two_turn") {{
        rightSysPrompt = `${{INDEX.common_orchestrator_prompt}}\\n\\nACTIVE_ROUTE: STAGE_1_INTAKE_QA\\nMATCHED_SKILL: ${{sk.skill_id}}\\n\\n${{sk.stage1_markdown}}`;
        awaitingStage2 = true;
      }} else {{
        rightSysPrompt = `${{INDEX.common_orchestrator_prompt}}\\n\\nACTIVE_ROUTE: STAGE_2_BUILD (1-Click Full Benchmark Mode: Open with a compact 3-bullet 'Governance Intake Assumptions Flagged for Sign-Off' box, then deliver the complete, deeply detailed Stage-2 Governed Deliverable Plan applying every rule below—action-title storyboard tables, exact formulas, color coding, reconciliation checks, and design justification.)\\nMATCHED_SKILL: ${{sk.skill_id}}\\n\\n${{sk.stage1_markdown}}\\n\\n${{sk.stage2_markdown}}`;
      }}
      const rightUserPrompt = query + ragPlanGuidance;

      const targetModel = requestedModel === "auto"
        ? (lastWorkingModel || discoveredLiveModels[0] || "gemini-3.5-flash-lite")
        : requestedModel;

      appState.phase = "running";
      appState.query = query;
      appState.routing = routing;
      appState.selectedSvgNode = routing.is_qa ? "qa" : "router";
      appState.left = {{ status: "loading", text: "", promptSent: rawUserPrompt, latencyMs: 0, inTok: 0, outTok: 0, model: targetModel, failoverNote: "", timestamp: "", error: "" }};
      appState.right = {{
        status: "loading",
        text: "",
        promptSent: `[SYSTEM INSTRUCTION]\\n${{rightSysPrompt}}\\n\\n[USER]\\n${{rightUserPrompt}}`,
        latencyMs: 0,
        inTok: 0,
        outTok: 0,
        model: targetModel,
        failoverNote: "",
        timestamp: "",
        error: "",
        awaitingStage2,
        userStage1Reply: sk.ui_options[0] || ""
      }};

      setRunningButtons(true);
      runStartTime = performance.now();
      if (timerHandle) clearInterval(timerHandle);
      timerHandle = setInterval(() => {{
        const elapsed = ((performance.now() - runStartTime) / 1000).toFixed(1);
        document.querySelectorAll(".live-elapsed").forEach(el => {{ el.textContent = `${{elapsed}}s`; }});
      }}, 150);

      renderAll();

      const maxTok = depthMode === "plan" ? 2800 : 4096;

      const pLeft = callGeminiWithFailover({{
        apiKey,
        requestedModel: targetModel,
        systemInstruction: "",
        userPrompt: rawUserPrompt,
        maxOutputTokens: maxTok,
        parentSignal: signal
      }})
        .then(res => {{
          appState.left = {{ ...appState.left, status: "done", model: res.modelUsed, ...res }};
          renderWorkbench();
        }})
        .catch(err => {{
          if (err.userStopped) {{
            appState.left = {{ ...appState.left, status: "stopped", error: "Stopped by user." }};
          }} else {{
            appState.left = {{ ...appState.left, status: "error", error: err.message }};
          }}
          renderWorkbench();
        }});

      const pRight = sleep(180).then(() => callGeminiWithFailover({{
        apiKey,
        requestedModel: lastWorkingModel || targetModel,
        systemInstruction: rightSysPrompt,
        userPrompt: rightUserPrompt,
        maxOutputTokens: maxTok,
        parentSignal: signal
      }}))
        .then(res => {{
          appState.right = {{ ...appState.right, status: "done", model: res.modelUsed, ...res }};
          badge.className = "badge badge-pass";
          badge.textContent = res.failoverNote ? `✓ ${{res.failoverNote}}` : `Live Connected: ${{res.modelUsed}} ✓`;
          renderWorkbench();
        }})
        .catch(err => {{
          if (err.userStopped) {{
            appState.right = {{ ...appState.right, status: "stopped", error: "Stopped by user." }};
          }} else {{
            appState.right = {{ ...appState.right, status: "error", error: err.message }};
            badge.className = "badge badge-risk";
            badge.textContent = `API Error: ${{trunc(err.message, 34)}}`;
          }}
          renderWorkbench();
        }});

      await Promise.allSettled([pLeft, pRight]);
      if (timerHandle) clearInterval(timerHandle);
      setRunningButtons(false);
      if (appState.left.status !== "stopped" || appState.right.status !== "stopped") {{
        appState.phase = (appState.left.status === "error" && appState.right.status === "error") ? "error" : "complete";
        appState.logs.unshift({{
          timestamp: new Date().toISOString(),
          query,
          matched_skill: routing.routed_skill_id,
          confidence: routing.confidence,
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
      const apiKey = getApiKey();
      if (!apiKey || !appState.routing) return;
      const replyInput = document.getElementById("stage1-reply-input");
      const sk = appState.routing.skill;
      const userReply = useDefaultsOnly
        ? `Use recommended corporate defaults (${{sk.ui_options[0] || "standard"}}).`
        : ((replyInput ? replyInput.value : appState.right.userStage1Reply).trim() || `Use recommended corporate defaults (${{sk.ui_options[0] || "standard"}}).`);

      const requestedModel = document.getElementById("gemini-model-select").value;
      const depthMode = document.getElementById("depth-mode-select").value;

      if (activeAbortController) activeAbortController.abort("STAGE2_RUN");
      activeAbortController = new AbortController();

      const ragPlanGuidance = depthMode === "plan"
        ? "\\n\\n[OUTPUT FORMAT: Deliver the complete, deeply detailed Stage-2 Governed Execution Plan incorporating my confirmed Stage-1 answers above—including exact slide action-title storyboard / tab architecture, flowcharts/infographics or live Excel formulas, color/template rules, self-review audit checks, and closing design justification.]"
        : "";

      const sysPrompt = `${{INDEX.common_orchestrator_prompt}}\\n\\nACTIVE_ROUTE: STAGE_2_BUILD\\nMATCHED_SKILL: ${{sk.skill_id}}\\n\\n## CONFIRMED ACTUARY STAGE-1 ANSWERS\\n${{userReply}}\\n\\n${{sk.stage2_markdown}}`;
      const usrPrompt = appState.query + ragPlanGuidance;

      appState.phase = "running";
      appState.selectedSvgNode = "stage2";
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
        const res = await callGeminiWithFailover({{
          apiKey,
          requestedModel: lastWorkingModel || requestedModel,
          systemInstruction: sysPrompt,
          userPrompt: usrPrompt,
          maxOutputTokens: depthMode === "plan" ? 3000 : 4096,
          parentSignal: activeAbortController.signal
        }});
        appState.right = {{ ...appState.right, status: "done", model: res.modelUsed, ...res, awaitingStage2: false }};
        appState.phase = "complete";
      }} catch (err) {{
        if (err.userStopped) {{
          appState.right = {{ ...appState.right, status: "stopped", error: "Stopped by user." }};
        }} else {{
          appState.right = {{ ...appState.right, status: "error", error: err.message }};
          appState.phase = "error";
        }}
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

    function renderStarterStrip() {{
      const strip = document.getElementById("starter-strip");
      const chips = STARTER_PRESETS.map((p, idx) => {{
        const cls = idx === appState.activePresetIdx ? "active" : "";
        return `<button class="starter-chip ${{cls}}" onclick="fillPreset(${{idx}})">${{esc(p.label)}}</button>`;
      }}).join("");
      strip.innerHTML = `<span class="starter-label">Fill Sample Query:</span>${{chips}}`;
    }}

    function renderLeftRail() {{
      const scoresEl = document.getElementById("score-bars");
      const r = appState.routing;

      if (!r) {{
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
          <div style="color:var(--ink-500);">Click <strong>Run Live Gemini Comparison</strong> to score all 7 skills and measure live Gemini token usage.</div>
        `;
        document.getElementById("recent-logs").innerHTML = `<div style="font-size:12px;color:var(--ink-400);">No runs executed in this session yet.</div>`;
        return;
      }}

      scoresEl.innerHTML = r.scores.map(s => {{
        const pct = Math.max(2, Math.round(s.confidence * 100));
        const isWin = s.skill_id === r.routed_skill_id;
        const fillCls = isWin ? (r.is_qa ? "qa-winner" : "winner") : "";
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
          </div>
        `;
      }}).join("");

      const fullLib = INDEX.full_library_stuffing_tokens;
      const ragIn = appState.right.inTok || (INDEX.common_orchestrator_tokens + r.skill.tokens.stage1);
      const savePct = (100 * (1 - ragIn / (fullLib + estimateTokens(appState.query)))).toFixed(1);

      document.getElementById("telemetry-panel").innerHTML = `
        <div style="font-weight:700; color:var(--ink-900);">Live Gemini Telemetry</div>
        <div class="telemetry-row"><span>Matched Skill:</span><strong class="mono">${{esc(trunc(r.routed_skill_id, 20))}}</strong></div>
        <div class="telemetry-row"><span>Active Model:</span><span class="mono">${{esc(appState.right.model || "…")}}</span></div>
        <div class="telemetry-row"><span>Raw Gemini In/Out:</span><span class="mono">${{appState.left.inTok || "…"}} / ${{appState.left.outTok || "…"}} tok</span></div>
        <div class="telemetry-row"><span>Skill-RAG In/Out:</span><strong class="mono">${{appState.right.inTok || "…"}} / ${{appState.right.outTok || "…"}} tok</strong></div>
        <div class="telemetry-row" style="padding-top:4px; border-top:1px solid hsl(174,42%,80%);">
          <span>Saved vs. All 7 Skills:</span>
          <strong class="mono" style="color:var(--pass-ink);">${{savePct}}% saved</strong>
        </div>
      `;

      document.getElementById("recent-logs").innerHTML = appState.logs.slice(0, 4).map(l => `
        <div style="padding:6px 8px;border-radius:6px;background:var(--bg-subtle);border:1px solid var(--border-light);font-size:11.5px;display:flex;justify-content:space-between;gap:6px;">
          <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${{esc(trunc(l.query, 24))}}</span>
          <span class="mono" style="color:var(--brand-primary);white-space:nowrap;">${{l.rag_latency_ms}}ms</span>
        </div>
      `).join("");
    }}

    function renderCardBody(side, isRight) {{
      if (side.status === "blank") {{
        return `
          <div class="blank-placeholder">
            <div class="blank-title">${{isRight ? "With Actuarial Skill-RAG — Blank Until Live Run" : "Without Skill-RAG — Blank Until Live Run"}}</div>
            <div style="max-width: 340px; font-size: 12.5px;">
              ${{isRight
                ? "Nothing is pre-populated here. When you click <strong>Run Live Gemini Comparison</strong>, the local router selects the top actuarial skill and calls Gemini live with the governed prompt."
                : "Nothing is pre-populated here. When you click <strong>Run Live Gemini Comparison</strong>, your raw query is sent directly to the exact same Gemini model with zero RAG augmentation."}}
            </div>
          </div>
        `;
      }}

      if (side.status === "loading") {{
        return `
          <div class="loading-box">
            <div class="spinner"></div>
            <div style="font-weight:700;">Calling Gemini Live (<span class="mono">${{esc(side.model)}}</span>)… <span class="live-elapsed mono">0.0s</span></div>
            <div style="font-size:12px; color:var(--ink-500);">
              22s anti-hang timeout &amp; auto-failover active • Click <strong>⏹ Stop Generation</strong> anytime
            </div>
          </div>
        `;
      }}

      if (side.status === "stopped") {{
        return `
          <div class="blank-placeholder" style="border-color:var(--warn-border); background:var(--warn-bg); color:var(--warn-ink);">
            <div class="blank-title" style="color:var(--warn-ink);">⏹ Generation Stopped by User</div>
            <div style="font-size:12.5px;">In-flight Gemini request cancelled cleanly. Ready for your next run.</div>
          </div>
        `;
      }}

      if (side.status === "error") {{
        return `
          <div class="blank-placeholder" style="border-color:var(--risk-border); background:var(--risk-bg); color:var(--risk-ink);">
            <div class="blank-title" style="color:var(--risk-ink);">Gemini API Error</div>
            <div class="mono" style="font-size:12px;">${{esc(side.error)}}</div>
            <button class="btn-small" style="margin-top:8px;" onclick="runLiveComparison()">Retry Live Run ↻</button>
          </div>
        `;
      }}

      let stage2Box = "";
      if (isRight && side.awaitingStage2 && appState.routing) {{
        const opts = appState.routing.skill.ui_options || [];
        stage2Box = `
          <div class="stage2-followup-box">
            <div style="font-size:12.5px; font-weight:700; color:var(--ink-900);">
              Step 2 — Answer Gemini's Stage-1 Intake Questions to Generate Your Governed Output:
            </div>
            <div class="option-chip-row">
              ${{opts.map(o => `<button class="starter-chip" onclick="fillStage1Reply(${{JSON.stringify(o).replace(/"/g, '&quot;')}})">${{esc(trunc(o, 46))}}</button>`).join("")}}
            </div>
            <div style="display:flex; flex-wrap:wrap; gap:8px;">
              <input id="stage1-reply-input" type="text" class="query-input" style="padding:7px 10px; font-size:12.5px; flex:1; min-width:200px;" value="${{esc(side.userStage1Reply)}}" placeholder="Type your answers (e.g., Low text, heavy flowcharts, corporate blue palette)..."/>
              <button class="btn-primary" style="padding:7px 13px; font-size:12.5px;" onclick="runStage2FollowUp(false)">Submit Answers &amp; Build Stage 2 →</button>
              <button class="btn-small" onclick="runStage2FollowUp(true)">Use Defaults →</button>
            </div>
          </div>
        `;
      }}

      const failoverTag = side.failoverNote ? ` • <span style="color:var(--pass-ink);">${{esc(side.failoverNote)}}</span>` : "";

      return `
        <div class="api-meta-strip">
          <span>● LIVE GEMINI (${{esc(side.model)}}) @ ${{esc(side.timestamp)}}${{failoverTag}}</span>
          <span>${{side.latencyMs}} ms • In: ${{side.inTok}} tok | Out: ${{side.outTok}} tok</span>
        </div>
        <div class="llm-output-body">${{renderMarkdown(side.text)}}</div>
        ${{stage2Box}}
        <details class="prompt-details">
          <summary>Inspect Exact Prompt Sent to Gemini (${{side.inTok}} input tokens)</summary>
          <pre class="prompt-pre">${{esc(side.promptSent)}}</pre>
        </details>
      `;
    }}

    function renderWorkbench() {{
      const r = appState.routing;

      document.getElementById("card-without-rag").innerHTML = `
        <div class="method-header">
          <div>
            <div class="panel-kicker">Method 1 — Live Model Output Without RAG</div>
            <h3 class="panel-heading" style="margin-bottom:0;">Unassisted Raw Gemini Response</h3>
          </div>
          <span class="badge ${{appState.left.status === 'done' ? 'badge-warn' : 'badge-neutral'}}">
            ${{appState.left.status === "done" ? "RAW PROMPT ONLY" : "NO SKILL INJECTED"}}
          </span>
        </div>
        ${{renderCardBody(appState.left, false)}}
      `;

      const rightSub = r
        ? `<div class="mono" style="font-size:11px; color:var(--ink-500); margin-top:2px;">Matched: ${{esc(r.routed_skill_id)}} (Conf ${{r.confidence.toFixed(2)}}, Margin +${{r.margin.toFixed(2)}})${{r.manual_locked ? " [Manual Lock]" : ""}}</div>`
        : "";

      document.getElementById("card-with-rag").innerHTML = `
        <div class="method-header">
          <div>
            <div class="panel-kicker">Method 2 — Live Model Output With Skill-RAG</div>
            <h3 class="panel-heading" style="margin-bottom:0;">
              ${{r ? esc(r.skill.title) : "Skill-Augmented Gemini Response"}}
            </h3>
            ${{rightSub}}
          </div>
          <span class="badge ${{appState.right.status === 'done' ? 'badge-pass' : 'badge-neutral'}}">
            ${{r ? (r.triggered_fallback ? "τ < 0.32 → Q&A" : (r.is_qa ? "DIRECT Q&A SKILL" : (appState.right.awaitingStage2 ? "STAGE 1 GATE LIVE" : "STAGE 2 GOVERNED"))) : "AWAITING QUERY"}}
          </span>
        </div>
        ${{renderCardBody(appState.right, true)}}
      `;
    }}

    function renderReactiveSvg() {{
      const r = appState.routing;
      const phase = appState.phase;
      const pill = document.getElementById("svg-route-pill");

      const C_PRIMARY = "#104e8b", C_PRIMARY_BG = "#ebf4ff";
      const C_PASS = "#067647", C_PASS_BG = "#ecfdf3";
      const C_TEAL = "#0b7a75", C_TEAL_BG = "#e6fffa";
      const C_WARN = "#b54708", C_WARN_BG = "#fffaeb";
      const C_MUTED_STROKE = "#cbd5e1", C_MUTED_BG = "#f8fafc", C_MUTED_TEXT = "#94a3b8", C_INK = "#0f233c";

      if (!r || phase === "idle") {{
        pill.textContent = "IDLE — WAITING FOR LIVE QUERY";
        pill.className = "badge badge-neutral";
      }} else if (phase === "running") {{
        pill.textContent = `CALLING GEMINI API LIVE (${{appState.right.model}})…`;
        pill.className = "badge badge-warn";
      }} else {{
        pill.textContent = `LIVE COMPLETE • ${{r.routed_skill_id.toUpperCase()}} (${{appState.right.latencyMs}} ms)`;
        pill.className = "badge badge-pass";
      }}

      const hasRun = !!r;
      const isQA = hasRun && r.is_qa;
      const builderOn = hasRun && !isQA;
      const stage2Done = builderOn && !appState.right.awaitingStage2 && appState.right.status === "done";

      const qStroke = hasRun ? C_PRIMARY : C_MUTED_STROKE;
      const qFill = hasRun ? C_PRIMARY_BG : C_MUTED_BG;
      const s1Stroke = !builderOn ? C_MUTED_STROKE : (stage2Done ? C_PASS : C_WARN);
      const s1Fill = !builderOn ? C_MUTED_BG : (stage2Done ? C_PASS_BG : C_WARN_BG);
      const s2Stroke = stage2Done ? C_PRIMARY : (builderOn && phase === "running" && !appState.right.awaitingStage2 ? C_WARN : C_MUTED_STROKE);
      const s2Fill = stage2Done ? C_PRIMARY_BG : C_MUTED_BG;
      const qaStroke = isQA ? C_TEAL : C_MUTED_STROKE;
      const qaFill = isQA ? C_TEAL_BG : C_MUTED_BG;
      const llmDone = appState.right.status === "done";
      const outStroke = llmDone ? C_PASS : (phase === "running" ? C_WARN : C_MUTED_STROKE);
      const outFill = llmDone ? C_PASS_BG : (phase === "running" ? C_WARN_BG : C_MUTED_BG);
      const ring = (id) => appState.selectedSvgNode === id ? `filter="url(#selGlow)"` : "";

      document.getElementById("reactive-svg-container").innerHTML = `
        <svg viewBox="0 0 1120 285" width="100%" style="min-width: 860px; display:block;">
          <defs>
            <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_PRIMARY}}"/></marker>
            <marker id="arr-pass" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_PASS}}"/></marker>
            <marker id="arr-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_TEAL}}"/></marker>
            <marker id="arr-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_MUTED_STROKE}}"/></marker>
            <filter id="selGlow" x="-8%" y="-8%" width="116%" height="116%">
              <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#104e8b" flood-opacity="0.28"/>
            </filter>
          </defs>

          <rect x="435" y="12" width="435" height="122" rx="10" fill="#f1f5f9" opacity="0.65"/>
          <text x="448" y="29" font-size="10.5" font-weight="700" fill="#475569" letter-spacing="0.05em">UPPER LANE — DELIVERABLE SKILLS (01..06, ANCHOR + DOMINANCE GATE)</text>

          <rect x="435" y="154" width="435" height="114" rx="10" fill="#f0fdfa" opacity="0.65"/>
          <text x="448" y="171" font-size="10.5" font-weight="700" fill="#0f766e" letter-spacing="0.05em">LOWER FAST-PATH — DIRECT ACTUARIAL Q&amp;A (SKILL 07 OR τ &lt; 0.32)</text>

          <line x1="195" y1="140" x2="228" y2="140" stroke="${{hasRun ? C_PRIMARY : C_MUTED_STROKE}}" stroke-width="2.2" marker-end="url(#${{hasRun ? "arr-blue" : "arr-muted"}})"/>
          <path d="M 405 120 C 425 120, 422 80, 448 80" fill="none" stroke="${{builderOn ? C_PRIMARY : C_MUTED_STROKE}}" stroke-width="${{builderOn ? 2.4 : 1.4}}" marker-end="url(#${{builderOn ? "arr-blue" : "arr-muted"}})"/>
          <line x1="636" y1="80" x2="672" y2="80" stroke="${{stage2Done ? C_PASS : C_MUTED_STROKE}}" stroke-width="2" stroke-dasharray="${{builderOn && !stage2Done ? "5,4" : "none"}}" marker-end="url(#${{stage2Done ? "arr-pass" : "arr-muted"}})"/>
          <path d="M 858 80 C 885 80, 882 126, 908 126" fill="none" stroke="${{builderOn ? (llmDone ? C_PASS : C_PRIMARY) : C_MUTED_STROKE}}" stroke-width="2" marker-end="url(#${{builderOn ? (llmDone ? "arr-pass" : "arr-blue") : "arr-muted"}})"/>
          <path d="M 405 160 C 425 160, 425 216, 520 216" fill="none" stroke="${{isQA ? C_TEAL : C_MUTED_STROKE}}" stroke-width="${{isQA ? 2.5 : 1.4}}" marker-end="url(#${{isQA ? "arr-teal" : "arr-muted"}})"/>
          <path d="M 775 216 C 860 216, 875 156, 908 156" fill="none" stroke="${{isQA ? C_TEAL : C_MUTED_STROKE}}" stroke-width="${{isQA ? 2.5 : 1.4}}" marker-end="url(#${{isQA ? "arr-teal" : "arr-muted"}})"/>

          <g class="svg-node" onclick="selectSvgNode('query')" ${{ring("query")}}>
            <rect class="node-box" x="16" y="98" width="179" height="84" rx="10" fill="${{qFill}}" stroke="${{qStroke}}" stroke-width="2"/>
            <text x="28" y="118" font-size="10.5" font-weight="700" fill="${{hasRun ? C_PRIMARY : C_MUTED_TEXT}}">1. LIVE QUERY</text>
            <text x="28" y="138" font-size="11.5" font-weight="600" fill="${{C_INK}}">${{hasRun ? '"' + esc(trunc(appState.query, 24)) + '"' : "Blank (Idle)"}}</text>
            <text x="28" y="157" font-size="10.5" font-family="monospace" fill="#475569">${{hasRun ? estimateTokens(appState.query) + " query tok" : "Enter query above"}}</text>
          </g>

          <g class="svg-node" onclick="selectSvgNode('router')" ${{ring("router")}}>
            <rect class="node-box" x="232" y="92" width="173" height="96" rx="10" fill="#ffffff" stroke="${{hasRun ? C_PRIMARY : C_MUTED_STROKE}}" stroke-width="2"/>
            <text x="244" y="112" font-size="10.5" font-weight="700" fill="${{hasRun ? C_PRIMARY : C_MUTED_TEXT}}">2. $0 VECTOR ROUTER</text>
            <text x="244" y="132" font-size="11.5" font-weight="700" fill="${{C_INK}}">${{hasRun ? esc(trunc(r.routed_skill_id, 22)) : "Standby"}}</text>
            <text x="244" y="150" font-size="10.5" font-family="monospace" fill="#334155">${{hasRun ? `Conf: ${{r.confidence.toFixed(2)}} (+${{r.margin.toFixed(2)}})` : "Anchor + Dominance"}}</text>
            <text x="244" y="170" font-size="10.5" font-weight="700" fill="${{!hasRun ? C_MUTED_TEXT : (isQA ? C_TEAL : C_PASS)}}">
              ${{!hasRun ? "Waiting…" : (r.triggered_fallback ? "τ < 0.32 → Q&A" : (isQA ? "Skill 07 Q&A" : "Matched Builder ✓"))}}
            </text>
          </g>

          <g class="svg-node" opacity="${{builderOn ? 1 : 0.45}}" onclick="selectSvgNode('stage1')" ${{ring("stage1")}}>
            <rect class="node-box" x="452" y="38" width="184" height="82" rx="10" fill="${{s1Fill}}" stroke="${{s1Stroke}}" stroke-width="2"/>
            <text x="464" y="58" font-size="10.5" font-weight="700" fill="${{builderOn ? s1Stroke : C_MUTED_TEXT}}">3A. STAGE 1 GATE</text>
            <text x="464" y="77" font-size="11.5" font-weight="600" fill="${{C_INK}}">${{!builderOn ? "Inactive" : (appState.right.awaitingStage2 ? "Asking User Live…" : "Confirmed ✓")}}</text>
            <text x="464" y="96" font-size="10.5" font-family="monospace" fill="#334155">${{builderOn ? `Stg1: ${{r.skill.tokens.stage1}} tok` : "Clarification Gate"}}</text>
          </g>

          <g class="svg-node" opacity="${{builderOn ? (stage2Done ? 1 : 0.55) : 0.4}}" onclick="selectSvgNode('stage2')" ${{ring("stage2")}}>
            <rect class="node-box" x="676" y="38" width="182" height="82" rx="10" fill="${{s2Fill}}" stroke="${{s2Stroke}}" stroke-width="2"/>
            <text x="688" y="58" font-size="10.5" font-weight="700" fill="${{stage2Done ? C_PRIMARY : C_MUTED_TEXT}}">4A. STAGE 2 BLUEPRINT</text>
            <text x="688" y="77" font-size="11.5" font-weight="600" fill="${{C_INK}}">${{stage2Done ? "Rules Injected ✓" : (builderOn && appState.right.awaitingStage2 ? "Awaiting Your Reply" : "Standby")}}</text>
            <text x="688" y="96" font-size="10.5" font-family="monospace" fill="#334155">${{builderOn ? `Stg2: ${{r.skill.tokens.stage2}} tok` : "Formula &amp; Checks"}}</text>
          </g>

          <g class="svg-node" opacity="${{isQA ? 1 : 0.45}}" onclick="selectSvgNode('qa')" ${{ring("qa")}}>
            <rect class="node-box" x="524" y="180" width="251" height="74" rx="10" fill="${{qaFill}}" stroke="${{qaStroke}}" stroke-width="2"/>
            <text x="536" y="200" font-size="10.5" font-weight="700" fill="${{isQA ? C_TEAL : C_MUTED_TEXT}}">3B. DIRECT ACTUARIAL Q&amp;A BYPASS</text>
            <text x="536" y="219" font-size="11.5" font-weight="600" fill="${{C_INK}}">${{isQA ? "Active Fast-Path ✓" : "Standby"}}</text>
            <text x="536" y="238" font-size="10.5" fill="#334155">Assumptions → KaTeX Math → Caveats</text>
          </g>

          <g class="svg-node" onclick="selectSvgNode('output')" ${{ring("output")}}>
            <rect class="node-box" x="912" y="92" width="192" height="96" rx="10" fill="${{outFill}}" stroke="${{outStroke}}" stroke-width="2.2"/>
            <text x="924" y="112" font-size="10.5" font-weight="700" fill="${{outStroke}}">5. LIVE GEMINI API</text>
            <text x="924" y="132" font-size="11.5" font-weight="700" fill="${{C_INK}}">${{phase === "running" ? "Generating Live…" : (llmDone ? appState.right.model : "Idle (Blank)")}}</text>
            <text x="924" y="150" font-size="10.5" font-family="monospace" fill="#334155">${{llmDone ? `In:${{appState.right.inTok}} Out:${{appState.right.outTok}}` : "22s Timeout + Stop Btn"}}</text>
            <text x="924" y="169" font-size="10.5" font-weight="700" fill="${{llmDone ? C_PASS : C_MUTED_TEXT}}">${{llmDone ? `✓ ${{appState.right.latencyMs}} ms Live` : "KaTeX Math Ready"}}</text>
          </g>
        </svg>
      `;

      const DETAILS = {{
        query: hasRun ? `<strong>Node 1 (Live Query):</strong> Sent simultaneously to Raw Gemini and Skill-RAG Gemini: <em>"${{esc(trunc(appState.query, 70))}}"</em>` : `<strong>Node 1 (Idle):</strong> Waiting for you to enter a query and click <strong>Run Live Gemini Comparison</strong>.`,
        router: hasRun ? `<strong>Node 2 ($0 Anchor + Dominance Router):</strong> Matched <code>${{esc(r.routed_skill_id)}}</code> at <code>${{r.confidence.toFixed(2)}}</code> (margin <code>+${{r.margin.toFixed(2)}}</code>).` : `<strong>Node 2 (Idle):</strong> Computes anchor-boosted asymmetric cosine locally at $0 API cost.`,
        stage1: `<strong>Node 3A (Stage 1 Gate):</strong> Pauses to confirm brand template, text-vs-infographic density, or actuarial scope before building.`,
        stage2: `<strong>Node 4A (Stage 2 Blueprint):</strong> Combines your confirmed Stage-1 answers with strict Stage-2 governance rules.`,
        qa: `<strong>Node 3B (Direct Q&amp;A Bypass):</strong> Renders mathematical equations cleanly with KaTeX + offline fallback.`,
        output: llmDone ? `<strong>Node 5 (Live Gemini Proof):</strong> Executed live on <code>${{esc(appState.right.model)}}</code> — Raw took <code>${{appState.left.latencyMs}} ms</code>; Skill-RAG took <code>${{appState.right.latencyMs}} ms</code>.` : `<strong>Node 5 (Resilient Gemini Client):</strong> Features 22s anti-hang timeout, instant ⏹ Stop button, and KaTeX equation rendering.`
      }};
      document.getElementById("svg-node-inspector").innerHTML = `
        <div>${{DETAILS[appState.selectedSvgNode] || DETAILS.output}}</div>
        <span class="mono" style="font-size:11px; color:var(--ink-500);">Click any node above to inspect</span>
      `;
    }}

    function renderAll() {{
      renderStarterStrip();
      renderLeftRail();
      renderWorkbench();
      renderReactiveSvg();
    }}

    window.addEventListener("DOMContentLoaded", () => {{
      const savedKey = sessionStorage.getItem("gemini_api_key_session");
      if (savedKey) {{
        document.getElementById("gemini-key-input").value = savedKey;
        document.getElementById("key-status-badge").textContent = "Key loaded — syncing models…";
        fetchAvailableModels(savedKey).then(list => {{
          if (list.length) {{
            document.getElementById("key-status-badge").className = "badge badge-pass";
            document.getElementById("key-status-badge").textContent = `Ready ✓ (${{list[0]}})`;
          }}
        }});
      }}
      document.getElementById("gemini-key-input").addEventListener("change", () => {{
        const k = getApiKey();
        if (k) verifyAndSyncModels();
      }});
      document.getElementById("live-query-input").addEventListener("keydown", ev => {{
        if (ev.key === "Enter") {{ ev.preventDefault(); runLiveComparison(); }}
      }});
      renderAll();
    }});
  </script>
</body>
</html>
"""
    OUT_PATH.write_text(html, encoding="utf-8")
    print(f"Built upgraded Live Gemini standalone_studio.html ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    build_standalone()

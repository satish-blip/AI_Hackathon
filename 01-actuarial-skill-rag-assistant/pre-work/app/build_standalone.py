#!/usr/bin/env python3
"""Bundles styles.css + index.html + index/skill_index.json into a 100% self-contained,
zero-CDN standalone_studio.html ready for GitHub Pages and offline browser execution.
"""

from __future__ import annotations

import json
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
CSS_PATH = APP_DIR / "static" / "styles.css"
IDX_PATH = APP_DIR / "index" / "skill_index.json"
OUT_PATH = APP_DIR / "standalone_studio.html"

from rag_engine import UNGOVERNED_RISKS_BY_SKILL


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
        "idf_naive": idx["idf_naive"],
        "ungoverned_risks": UNGOVERNED_RISKS_BY_SKILL,
        "skills": [
            {
                "skill_id": s["skill_id"],
                "title": s["title"],
                "domain": s["domain"],
                "output_artifacts": s["output_artifacts"],
                "stage1_markdown": s["stage1_markdown"],
                "stage2_markdown": s["stage2_markdown"],
                "stage1_questions": s["stage1_questions"],
                "ui_options": s["ui_options"],
                "sample_artifact": s["sample_artifact"],
                "tokens": s["tokens"],
                "pos_vec": s["pos_vec"],
                "neg_vec": s["neg_vec"],
                "naive_vec": s["naive_vec"],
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
  <meta name="description" content="Zero-API-Key Actuarial Skill-Augmented RAG Studio: test live P&C actuarial queries, compare ungoverned vs. two-stage governed RAG, and inspect the live reactive pipeline SVG." />
  <title>Actuarial Skill-RAG Studio — Live Test Bench (Zero-API Mode)</title>
  <style>
{css}
  </style>
</head>
<body>
  <div class="app-shell">

    <!-- Top Masthead -->
    <header class="masthead">
      <div>
        <div class="masthead-kicker">Project 01 • Pre-Work Skill Library &amp; Zero-API Test Studio</div>
        <h1>Actuarial Skill-Augmented RAG Assistant</h1>
        <p class="masthead-sub">
          Type any live P&amp;C actuarial task or domain question below to test 7-skill disambiguation, two-stage token gating, two-method comparison, and the live pipeline map.
        </p>
      </div>
      <div class="masthead-actions">
        <span class="status-chip">7 Skills • $0 Local Vector Index • τ = 0.32</span>
        <a class="btn-secondary-link" href="../docs/Actuarial-Skill-RAG-Pipeline-Architecture.pdf" target="_blank" rel="noopener">
          View Pipeline Architecture PDF ↗
        </a>
      </div>
    </header>

    <!-- Zone 1: Try It Yourself — Live Query Sandbox -->
    <section class="query-sandbox" aria-labelledby="sandbox-heading">
      <div class="sandbox-top">
        <div>
          <span class="sandbox-title" id="sandbox-heading">Try It Yourself — Live Actuarial Query Test</span>
          <span class="sandbox-hint"> — Write your own query or click a starter preset below</span>
        </div>
        <div class="lens-toggle" role="tablist" aria-label="Comparison Mode">
          <button id="lens-prompt" class="lens-btn active" onclick="setLens('prompt')">
            Compare Outputs: Raw Prompt vs. Skill-RAG
          </button>
          <button id="lens-router" class="lens-btn" onclick="setLens('router')">
            Compare Routers: Naive Keyword vs. Block-0 Vector
          </button>
        </div>
      </div>

      <div class="query-input-row">
        <input
          id="live-query-input"
          type="text"
          class="query-input"
          placeholder="e.g., Extract all claims from this carrier PDF loss run, check totals match, and summarize top losses by peril..."
          aria-label="Live actuarial query"
        />
        <button id="btn-run-query" class="btn-primary" onclick="runCustomQuery()">
          Run Live RAG Test →
        </button>
      </div>

      <div class="starter-strip" id="starter-strip">
        <span class="starter-label">Quick Presets:</span>
      </div>
    </section>

    <!-- Zone 2: View B Studio Workspace -->
    <main class="studio-grid">

      <!-- Left Rail: Live Router Scores, Threshold & Token Telemetry -->
      <aside class="panel-card">
        <div class="panel-kicker">Local Vector Disambiguation ($0 API Cost)</div>
        <h2 class="panel-heading">7-Skill Cosine Scores &amp; Q&amp;A Gate</h2>

        <div id="score-bars" class="score-list"></div>

        <div class="threshold-note">
          <strong>Threshold Gate (<span class="mono">τ = 0.32</span>):</strong>
          Vertical amber marker shows the builder floor. Queries below <span class="mono">0.32</span> on Skills 01–06 (or matching Skill 07) route automatically to <strong>Direct Actuarial Q&amp;A</strong>.
        </div>

        <div id="telemetry-panel" class="telemetry-box"></div>

        <div style="margin-top: 16px;">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <span class="panel-kicker">Session Audit Log (queries.jsonl)</span>
            <button class="btn-link-subtle" onclick="exportJsonl()">Export .jsonl ↓</button>
          </div>
          <div id="recent-logs" class="log-list"></div>
        </div>
      </aside>

      <!-- Right Workbench: Side-by-Side Two-Method Output & Two-Stage Gate -->
      <div id="methods-workbench" class="methods-grid"></div>

    </main>

    <!-- Zone 3: Live Reactive Pipeline SVG View -->
    <section class="svg-pipeline-card" id="pipeline-svg-section" aria-labelledby="svg-heading">
      <div class="svg-header">
        <div>
          <div class="panel-kicker">Live Architecture Trace — Updates Dynamically With Above Controls</div>
          <h2 class="panel-heading" id="svg-heading" style="margin-bottom:0;">
            Reactive End-to-End Skill-RAG Pipeline Map
          </h2>
        </div>
        <span id="svg-route-pill" class="badge badge-pass">ACTIVE ROUTE: STAGE_1_INTAKE_QA</span>
      </div>

      <div class="svg-wrapper" id="reactive-svg-container"></div>

      <div class="svg-inspector" id="svg-node-inspector"></div>
    </section>

  </div>

  <script>
    const INDEX = {index_json_str};

    const STARTER_PRESETS = [
      {{ label: "01 • Excel Pricing Model", query: "Build a clean Excel motor fleet pricing sheet with Inputs, Calculations, and Outputs tabs and no PivotTables." }},
      {{ label: "02 • Consulting PPT Deck", query: "Create a low-text infographic PowerPoint presentation for the pricing committee matching our uploaded company PPT." }},
      {{ label: "03 • Governed Web App", query: "Build a single-page interactive web app to fit spliced loss distributions with an audit trail and shared-seed Excel mirror." }},
      {{ label: "04 • Policy Slip → Excel", query: "Read this property catastrophe slip PDF and extract the insurance tower, limits, aggregate deductibles by peril, and exclusions to Excel." }},
      {{ label: "05 • Loss Run Tie-Out", query: "Extract all claims from this carrier PDF loss run, verify Excel totals match the PDF, and summarize largest losses by year and peril." }},
      {{ label: "06 • Rater DAG & Sensitivity", query: "Map rating factors in our motor Excel rater and show how changing one factor at a time affects final premium holding others constant." }},
      {{ label: "07 • BF vs. Chain-Ladder Q&A", query: "When should we prefer Bornhuetter-Ferguson over Chain-Ladder on volatile long-tail casualty lines?" }},
      {{ label: "Edge Case • <0.32 Q&A Fallback", query: "Can you explain moral hazard versus adverse selection in personal lines motor insurance?" }}
    ];

    const STOPWORDS = new Set([
      "a","an","and","are","as","at","be","by","for","from","how","in","into","is","it",
      "my","of","on","or","our","that","the","these","this","to","up","with","all","make","create","build"
    ]);

    function normalizeStem(w) {{
      const sfx = ["ing","tion","ions","ed","es","s"];
      for (const s of sfx) {{
        if (w.length > s.length + 3 && w.endsWith(s)) return w.slice(0, -s.length);
      }}
      return w;
    }}

    function tokenizeFeatures(text, includeBigrams) {{
      const raw = (String(text || "").toLowerCase().match(/[a-z0-9]+/g) || [])
        .filter(w => !STOPWORDS.has(w) && w.length > 1)
        .map(normalizeStem);
      if (!includeBigrams) return raw;
      const bg = [];
      for (let i = 0; i < raw.length - 1; i++) bg.push(raw[i] + "_" + raw[i + 1]);
      return raw.concat(bg);
    }}

    function estimateTokens(text) {{
      const cleaned = String(text || "").replace(/[-=]{{3,}}/g, "---").trim();
      if (!cleaned) return 0;
      return Math.max(Math.round(cleaned.split(/\\s+/).length * 1.33), Math.round(cleaned.length / 4.2));
    }}

    function queryVec(query, includeBigrams, idfMap) {{
      const feats = tokenizeFeatures(query, includeBigrams);
      const tf = {{}};
      feats.forEach(t => {{ tf[t] = (tf[t] || 0) + 1; }});
      const v = {{}};
      Object.keys(tf).forEach(t => {{ v[t] = (1 + Math.log(tf[t])) * (idfMap[t] || 1.4); }});
      return v;
    }}

    function cosineSim(a, b) {{
      let dot = 0, na = 0, nb = 0;
      for (const k in a) {{ na += a[k] * a[k]; if (b[k]) dot += a[k] * b[k]; }}
      for (const k in b) {{ nb += b[k] * b[k]; }}
      return (na === 0 || nb === 0) ? 0 : dot / (Math.sqrt(na) * Math.sqrt(nb));
    }}

    const SKILLS_BY_ID = {{}};
    INDEX.skills.forEach(s => {{ SKILLS_BY_ID[s.skill_id] = s; }});

    let currentLens = "prompt";
    let currentData = null;
    let currentStage = "stage1";
    let currentSelectedOption = null;
    let selectedSvgNode = "router";
    let activeStarterIdx = 4;
    let recentLogs = [];

    function escapeHtml(str) {{
      return String(str || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
    }}

    function truncateText(str, maxLen) {{
      const s = String(str || "").trim();
      return s.length <= maxLen ? s : s.slice(0, maxLen - 1) + "…";
    }}

    function evaluateInBrowser(query, stage, selectedOption, logEvent) {{
      const qClean = (query || "").trim() || STARTER_PRESETS[4].query;
      const qVecB0 = queryVec(qClean, true, INDEX.idf_block0);
      const qVecNaive = queryVec(qClean, false, INDEX.idf_naive);

      const scored = INDEX.skills.map(s => {{
        const posC = cosineSim(qVecB0, s.pos_vec);
        const negC = cosineSim(qVecB0, s.neg_vec);
        const conf = Number(Math.max(0, Math.min(0.98, (posC - 0.30 * negC) * 2.75)).toFixed(3));
        const naiveC = Number(Math.max(0, Math.min(0.95, cosineSim(qVecNaive, s.naive_vec) * 2.1)).toFixed(3));
        return {{ skill_id: s.skill_id, title: s.title, confidence: conf, naive_score: naiveC }};
      }}).sort((a, b) => b.confidence - a.confidence);

      const naiveScored = [...scored].sort((a, b) => b.naive_score - a.naive_score);
      const top = scored[0];
      const runnerUp = scored[1];
      const threshold = INDEX.builder_threshold;
      const qaSid = INDEX.qa_fallback_skill_id;

      let triggeredFallback = false;
      let routedSid = top.skill_id;
      if (routedSid !== qaSid && top.confidence < threshold) {{
        routedSid = qaSid;
        triggeredFallback = true;
      }}

      const isQa = routedSid === qaSid;
      const matchedSkill = SKILLS_BY_ID[routedSid];
      const margin = Number((top.confidence - runnerUp.confidence).toFixed(3));

      let activeRoute = "STAGE_1_INTAKE_QA";
      let effectiveStage = "stage1";
      if (isQa) {{
        activeRoute = "DIRECT_DOMAIN_QA";
        effectiveStage = "qa_direct";
      }} else if (stage === "stage2") {{
        activeRoute = "STAGE_2_BUILD";
        effectiveStage = "stage2";
      }}

      const chosenOpt = selectedOption || matchedSkill.ui_options[0];
      const commonPrompt = INDEX.common_orchestrator_prompt;
      const commonTok = INDEX.common_orchestrator_tokens;
      const s1Tok = matchedSkill.tokens.stage1;
      const s2Tok = matchedSkill.tokens.stage2;
      const fullSkillTok = commonTok + s1Tok + s2Tok;
      const fullLibTok = INDEX.full_library_stuffing_tokens;
      const qTok = estimateTokens(qClean);

      let injectedBlock = "";
      let injectedTok = 0;
      if (effectiveStage === "stage1") {{
        injectedBlock = matchedSkill.stage1_markdown;
        injectedTok = commonTok + s1Tok + qTok;
      }} else if (effectiveStage === "qa_direct") {{
        injectedBlock = matchedSkill.stage2_markdown;
        injectedTok = commonTok + s2Tok + qTok;
      }} else {{
        injectedBlock = `## CONFIRMED ACTUARY STAGE-1 DECISIONS\\n- Selected Direction: ${{chosenOpt}}\\n\\n` + matchedSkill.stage2_markdown;
        injectedTok = commonTok + s2Tok + qTok + estimateTokens(chosenOpt);
      }}

      const assembledPrompt = `${{commonPrompt}}\\n\\nACTIVE_ROUTE: ${{activeRoute}}\\nMATCHED_SKILL: ${{routedSid}} (Confidence: ${{top.confidence.toFixed(2)}})\\n\\n${{injectedBlock}}\\n\\n## ACTUARY LIVE REQUEST\\n${{qClean}}`;

      const saveVsSingle = Number((100 * (1 - (commonTok + s1Tok) / Math.max(1, fullSkillTok))).toFixed(1));
      const saveVsLib = Number((100 * (1 - injectedTok / Math.max(1, fullLibTok + qTok))).toFixed(1));

      if (logEvent) {{
        recentLogs.unshift({{
          timestamp: new Date().toISOString(),
          query: qClean,
          matched_skill: routedSid,
          confidence: top.confidence,
          active_route: activeRoute,
          injected_tokens: injectedTok
        }});
        recentLogs = recentLogs.slice(0, 10);
      }}

      return {{
        query: qClean,
        query_tokens: qTok,
        routing: {{
          routed_skill_id: routedSid,
          routed_title: matchedSkill.title,
          confidence: top.confidence,
          margin_vs_runner_up: margin,
          runner_up_id: runnerUp.skill_id,
          threshold,
          is_qa_route: isQa,
          triggered_fallback: triggeredFallback,
          scores: scored
        }},
        token_telemetry: {{
          common_orchestrator_tokens: commonTok,
          stage1_tokens: s1Tok,
          stage2_tokens: s2Tok,
          active_injected_tokens: injectedTok,
          single_stage_skill_tokens: fullSkillTok + qTok,
          full_library_stuffing_tokens: fullLibTok + qTok,
          turn1_savings_vs_single_stage_pct: saveVsSingle,
          savings_vs_full_library_pct: saveVsLib
        }},
        method_1_baseline: {{
          raw_tokens: qTok,
          ungoverned_risks: INDEX.ungoverned_risks[routedSid] || [],
          naive_keyword_router: {{
            top_skill_id: naiveScored[0].skill_id,
            score: naiveScored[0].naive_score,
            margin: Number((naiveScored[0].naive_score - naiveScored[1].naive_score).toFixed(3)),
            agrees_with_contrastive_rag: naiveScored[0].skill_id === routedSid
          }}
        }},
        method_2_skill_rag: {{
          active_route: activeRoute,
          effective_stage: effectiveStage,
          output_artifacts: matchedSkill.output_artifacts,
          stage1_questions: matchedSkill.stage1_questions,
          ui_options: matchedSkill.ui_options,
          selected_option: chosenOpt,
          assembled_prompt: assembledPrompt,
          sample_artifact: matchedSkill.sample_artifact
        }},
        recent_logs: recentLogs
      }};
    }}

    function setLens(lens) {{
      currentLens = lens;
      document.getElementById("lens-prompt").classList.toggle("active", lens === "prompt");
      document.getElementById("lens-router").classList.toggle("active", lens === "router");
      if (currentData) renderAll();
    }}

    function renderStarterChips() {{
      const strip = document.getElementById("starter-strip");
      const chipsHtml = STARTER_PRESETS.map((p, idx) => {{
        const activeCls = idx === activeStarterIdx ? "active" : "";
        return `<button class="starter-chip ${{activeCls}}" onclick="pickStarter(${{idx}})">${{escapeHtml(p.label)}}</button>`;
      }}).join("");
      strip.innerHTML = `<span class="starter-label">Quick Presets:</span>${{chipsHtml}}`;
    }}

    function pickStarter(idx) {{
      activeStarterIdx = idx;
      const preset = STARTER_PRESETS[idx];
      document.getElementById("live-query-input").value = preset.query;
      currentStage = "stage1";
      currentSelectedOption = null;
      renderStarterChips();
      currentData = evaluateInBrowser(preset.query, "stage1", null, true);
      currentSelectedOption = currentData.method_2_skill_rag.selected_option;
      selectedSvgNode = currentData.routing.is_qa_route ? "qa" : "router";
      renderAll();
    }}

    function runCustomQuery() {{
      const val = document.getElementById("live-query-input").value.trim();
      if (!val) return;
      activeStarterIdx = -1;
      currentStage = "stage1";
      currentSelectedOption = null;
      renderStarterChips();
      currentData = evaluateInBrowser(val, "stage1", null, true);
      currentSelectedOption = currentData.method_2_skill_rag.selected_option;
      selectedSvgNode = currentData.routing.is_qa_route ? "qa" : "router";
      renderAll();
    }}

    function chooseStage1Option(idx) {{
      if (!currentData) return;
      const opts = currentData.method_2_skill_rag.ui_options || [];
      currentSelectedOption = opts[idx] || opts[0];
      currentData = evaluateInBrowser(currentData.query, currentStage, currentSelectedOption, false);
      renderAll();
    }}

    function unlockStage2() {{
      if (!currentData) return;
      currentStage = "stage2";
      selectedSvgNode = "stage2";
      currentData = evaluateInBrowser(currentData.query, "stage2", currentSelectedOption, true);
      renderAll();
    }}

    function resetToStage1() {{
      if (!currentData) return;
      currentStage = "stage1";
      selectedSvgNode = "stage1";
      currentData = evaluateInBrowser(currentData.query, "stage1", currentSelectedOption, false);
      renderAll();
    }}

    async function copyGovernedPrompt() {{
      if (!currentData) return;
      try {{
        await navigator.clipboard.writeText(currentData.method_2_skill_rag.assembled_prompt);
        const btn = document.getElementById("btn-copy-prompt");
        if (btn) {{
          const prev = btn.textContent;
          btn.textContent = "Copied to Clipboard ✓";
          setTimeout(() => {{ btn.textContent = prev; }}, 1800);
        }}
      }} catch (_) {{}}
    }}

    function exportJsonl() {{
      const content = recentLogs.map(x => JSON.stringify(x)).join("\\n") + "\\n";
      const blob = new Blob([content], {{ type: "application/jsonl" }});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "queries.jsonl";
      a.click();
    }}

    function renderLeftRail(d) {{
      const scoresEl = document.getElementById("score-bars");
      const routedId = d.routing.routed_skill_id;
      const useNaive = currentLens === "router";

      scoresEl.innerHTML = d.routing.scores.map(s => {{
        const val = useNaive ? s.naive_score : s.confidence;
        const pct = Math.max(2, Math.min(100, Math.round(val * 100)));
        const isWin = s.skill_id === routedId;
        const fillCls = isWin ? (d.routing.is_qa_route ? "qa-winner" : "winner") : "";
        return `
          <div class="score-row">
            <div class="score-meta">
              <span class="score-name ${{isWin ? "winner" : ""}}" title="${{escapeHtml(s.skill_id)}}">
                ${{isWin ? "▸ " : ""}}${{escapeHtml(s.skill_id)}}
              </span>
              <span>${{val.toFixed(2)}}</span>
            </div>
            <div class="score-track">
              <div class="score-fill ${{fillCls}}" style="width: ${{pct}}%"></div>
              <div class="threshold-marker" title="Builder Threshold τ = 0.32"></div>
            </div>
          </div>
        `;
      }}).join("");

      const t = d.token_telemetry;
      document.getElementById("telemetry-panel").innerHTML = `
        <div style="font-weight:700; color: var(--ink-900); margin-bottom:2px;">Runtime Token Economy</div>
        <div class="telemetry-row"><span>Injected Right Now:</span><strong class="mono">${{t.active_injected_tokens}} tok</strong></div>
        <div class="telemetry-row"><span>Single-Stage Skill Prompt:</span><span class="mono">${{t.single_stage_skill_tokens}} tok</span></div>
        <div class="telemetry-row"><span>Full 7-Skill Library Stuffing:</span><span class="mono">${{t.full_library_stuffing_tokens}} tok</span></div>
        <div class="telemetry-row" style="padding-top:4px; border-top: 1px solid hsl(174, 42%, 80%);">
          <span>Saved vs. Full Library:</span>
          <strong class="mono" style="color: var(--pass-ink);">${{t.savings_vs_full_library_pct}}% saved</strong>
        </div>
      `;

      document.getElementById("recent-logs").innerHTML = (d.recent_logs || []).map(l => `
        <div class="log-item">
          <span style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap;" title="${{escapeHtml(l.query)}}">
            ${{escapeHtml(truncateText(l.query, 32))}}
          </span>
          <span class="mono" style="color:var(--brand-primary); white-space:nowrap;">
            ${{escapeHtml(l.matched_skill.replace(/_modeling|_builder|_analyzer|_extractor|_dependency_graph/g, ""))}} (${{Number(l.confidence).toFixed(2)}})
          </span>
        </div>
      `).join("");
    }}

    function renderWorkbench(d) {{
      const wb = document.getElementById("methods-workbench");
      const m1 = d.method_1_baseline;
      const m2 = d.method_2_skill_rag;
      const r = d.routing;

      let leftCardHtml = "";
      if (currentLens === "prompt") {{
        leftCardHtml = `
          <section class="method-card">
            <div class="method-header">
              <div>
                <div class="panel-kicker">Method 1 — Baseline Without Skill-RAG</div>
                <h3 class="panel-heading" style="margin-bottom:0;">Ungoverned Generic Prompt</h3>
              </div>
              <span class="badge badge-risk">HIGH AUDIT RISK</span>
            </div>
            <div style="font-size:12.5px; color:var(--ink-500);">
              Sending only the raw query (<span class="mono">${{m1.raw_tokens}} tok</span>) with zero domain skill blueprint produces predictable actuarial peer-review failures:
            </div>
            <ul class="risk-list">
              ${{m1.ungoverned_risks.map(item => `<li>${{escapeHtml(item)}}</li>`).join("")}}
            </ul>
            <div style="margin-top:auto; padding:11px; border-radius:8px; background:var(--risk-bg); border:1px solid var(--risk-border); font-size:12px; color:var(--risk-ink);">
              <strong>Alternative Failure (Full-Library Stuffing):</strong> Pasting all 7 skills into every turn burns <span class="mono">${{d.token_telemetry.full_library_stuffing_tokens}} tokens/turn</span> and blurs Excel vs. Policy vs. Loss-Run rules.
            </div>
          </section>
        `;
      }} else {{
        const nr = m1.naive_keyword_router;
        const narrowMargin = nr.margin < 0.12 || !nr.agrees_with_contrastive_rag;
        leftCardHtml = `
          <section class="method-card">
            <div class="method-header">
              <div>
                <div class="panel-kicker">Router Method 1 — Naive Full-Text Overlap</div>
                <h3 class="panel-heading" style="margin-bottom:0;">Unstructured Full-File Indexing</h3>
              </div>
              <span class="badge ${{narrowMargin ? "badge-warn" : "badge-risk"}}">MARGIN: +${{nr.margin.toFixed(2)}}</span>
            </div>
            <div style="font-size:13px; color:var(--ink-700);">
              <strong>Naive Top Pick:</strong> <span class="mono">${{escapeHtml(nr.top_skill_id)}}</span> (score <span class="mono">${{nr.score.toFixed(2)}}</span>)
              ${{!nr.agrees_with_contrastive_rag
                ? `<div style="margin-top:6px; color:var(--risk-ink); font-weight:600;">⚠ Disagrees with Contrastive Block-0 Router (${{escapeHtml(r.routed_skill_id)}})!</div>`
                : `<div style="margin-top:6px; color:var(--ink-500);">Contrastive Block-0 margin is <strong>+${{r.margin_vs_runner_up.toFixed(2)}}</strong> vs. Naive margin <strong>+${{nr.margin.toFixed(2)}}</strong>.</div>`}}
            </div>
            <ul class="risk-list">
              <li>Embedding full 1,000-token governance bodies dilutes intent because 4 skills share terms like <code>Excel</code>, <code>formulas</code>, <code>PASS/FAIL</code>, and <code>checks</code>.</li>
              <li>Has <strong>no negative-trigger contrast</strong> to separate <em>Excel Modeling</em> from <em>Loss Run → Excel</em> or <em>Excel Rater → DAG</em>.</li>
              <li>Lacks the <span class="mono">τ = 0.32</span> Q&amp;A floor—forcing conceptual questions into spreadsheet templates.</li>
            </ul>
          </section>
        `;
      }}

      const opts = m2.ui_options || [];
      const optionsHtml = opts.map((opt, idx) => {{
        const isSel = opt === m2.selected_option;
        return `<button class="option-pill ${{isSel ? "selected" : ""}}" onclick="chooseStage1Option(${{idx}})">
          ${{isSel ? "● " : "○ "}}${{escapeHtml(opt)}}
        </button>`;
      }}).join("");

      const sample = m2.sample_artifact || {{}};
      const sampleDownloadHtml = sample.filename
        ? `<div class="download-bar">
            <div>
              <strong style="color:var(--pass-ink);">Pre-Verified Governed Output:</strong>
              <span style="color:var(--ink-700);"> ${{escapeHtml(sample.label)}}</span>
            </div>
            <a class="btn-secondary-link" href="./sample_outputs/${{encodeURIComponent(sample.filename)}}" target="_blank" rel="noopener">
              ${{sample.filename.endsWith(".html") ? "Open Interactive Output ↗" : "Download Reference .xlsx ↓"}}
            </a>
          </div>`
        : `<div class="download-bar">
            <div>
              <strong style="color:var(--pass-ink);">Governed Output Format:</strong>
              <span style="color:var(--ink-700);"> ${{escapeHtml(sample.label || m2.output_artifacts.join(", "))}}</span>
            </div>
          </div>`;

      const fallbackTag = r.triggered_fallback
        ? `<span class="badge badge-warn">τ &lt; 0.32 FALLBACK → Q&amp;A</span>`
        : `<span class="badge badge-pass">${{escapeHtml(m2.active_route)}}</span>`;

      const rightCardHtml = `
        <section class="method-card governed">
          <div class="method-header">
            <div>
              <div class="panel-kicker">Method 2 — Two-Stage Actuarial Skill-RAG</div>
              <h3 class="panel-heading" style="margin-bottom:0;">${{escapeHtml(r.routed_title)}}</h3>
              <div class="mono" style="font-size:11.5px; color:var(--ink-500); margin-top:2px;">
                Matched: ${{escapeHtml(r.routed_skill_id)}} • Conf: ${{r.confidence.toFixed(2)}} (Margin +${{r.margin_vs_runner_up.toFixed(2)}} over ${{escapeHtml(r.runner_up_id)}})
              </div>
            </div>
            ${{fallbackTag}}
          </div>

          <div class="stage-gate-box">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
              <strong style="font-size:13px;">
                ${{r.is_qa_route
                  ? "Fast-Path Direct Actuarial Q&A (No Upload Gate Required)"
                  : (m2.effective_stage === "stage2"
                      ? "Stage 1 Human Decisions Confirmed ✓"
                      : "Stage 1 — Mandatory Intake & Clarification Gate")}}
              </strong>
              <span class="mono" style="font-size:11.5px; color:var(--ink-500);">
                Turn-1 Save: ${{d.token_telemetry.turn1_savings_vs_single_stage_pct}}%
              </span>
            </div>

            <ul class="question-list">
              ${{m2.stage1_questions.map(q => `<li>${{escapeHtml(q)}}</li>`).join("")}}
            </ul>

            <div class="option-pills">${{optionsHtml}}</div>

            ${{!r.is_qa_route ? `
              <div class="stage-actions">
                ${{m2.effective_stage !== "stage2"
                  ? `<button class="btn-primary" onclick="unlockStage2()">Confirm Selection &amp; Assemble Stage 2 Blueprint →</button>`
                  : `<span class="badge badge-pass">Stage 2 Blueprint Active</span>
                     <button class="btn-link-subtle" onclick="resetToStage1()">← Return to Stage 1 Gate</button>`}}
              </div>
            ` : ""}}
          </div>

          <div>
            <div class="prompt-box-header" style="margin-bottom:6px;">
              <span class="panel-kicker">
                Assembled Prompt (${{d.token_telemetry.active_injected_tokens}} tokens — Ready for Any Internal LLM)
              </span>
              <button id="btn-copy-prompt" class="btn-copy" onclick="copyGovernedPrompt()">Copy Governed Prompt</button>
            </div>
            <pre class="prompt-pre">${{escapeHtml(m2.assembled_prompt)}}</pre>
          </div>

          ${{sampleDownloadHtml}}
        </section>
      `;

      wb.innerHTML = leftCardHtml + rightCardHtml;
    }}

    function selectSvgNode(nodeId) {{
      selectedSvgNode = nodeId;
      if (currentData) renderReactiveSvg(currentData);
    }}

    function renderReactiveSvg(d) {{
      const r = d.routing;
      const m2 = d.method_2_skill_rag;
      const t = d.token_telemetry;
      const isQA = r.is_qa_route;
      const isStage2 = m2.effective_stage === "stage2";

      const pill = document.getElementById("svg-route-pill");
      pill.textContent = `ACTIVE ROUTE: ${{m2.active_route}} (${{t.active_injected_tokens}} TOKENS)`;
      pill.className = isQA ? "badge badge-warn" : "badge badge-pass";

      const C_PRIMARY = "#104e8b", C_PRIMARY_BG = "#ebf4ff";
      const C_PASS = "#067647", C_PASS_BG = "#ecfdf3";
      const C_TEAL = "#0b7a75", C_TEAL_BG = "#e6fffa";
      const C_WARN = "#b54708", C_WARN_BG = "#fffaeb";
      const C_MUTED_STROKE = "#cbd5e1", C_MUTED_BG = "#f8fafc", C_MUTED_TEXT = "#94a3b8", C_INK = "#0f233c";

      const builderActive = !isQA;
      const s1Stroke = !builderActive ? C_MUTED_STROKE : (isStage2 ? C_PASS : C_WARN);
      const s1Fill = !builderActive ? C_MUTED_BG : (isStage2 ? C_PASS_BG : C_WARN_BG);
      const s2Stroke = (builderActive && isStage2) ? C_PRIMARY : C_MUTED_STROKE;
      const s2Fill = (builderActive && isStage2) ? C_PRIMARY_BG : C_MUTED_BG;
      const qaStroke = isQA ? C_TEAL : C_MUTED_STROKE;
      const qaFill = isQA ? C_TEAL_BG : C_MUTED_BG;
      const outActive = isQA || isStage2;
      const outStroke = outActive ? C_PASS : C_PRIMARY;
      const outFill = outActive ? C_PASS_BG : C_PRIMARY_BG;

      const upperEdgeColor = builderActive ? C_PRIMARY : C_MUTED_STROKE;
      const s1ToS2Color = (builderActive && isStage2) ? C_PASS : C_MUTED_STROKE;
      const qaEdgeColor = isQA ? C_TEAL : C_MUTED_STROKE;

      const qSnippet = escapeHtml(truncateText(d.query, 28));
      const skillShort = escapeHtml(truncateText(r.routed_skill_id, 26));
      const gateStatusText = !builderActive ? "Bypassed (Direct Q&A)" : (isStage2 ? "Approved ✓" : "Waiting for User Choice…");
      const s2StatusText = !builderActive ? "Inactive on Q&A Route" : (isStage2 ? `Injected (${{t.stage2_tokens}} tok)` : "Locked Until Stage 1 ✓");
      const qaStatusText = isQA
        ? (r.triggered_fallback ? `Fallback τ<0.32 (${{t.stage2_tokens}} tok)` : `Matched Skill 07 (${{t.stage2_tokens}} tok)`)
        : "Standby (Score ≥ 0.32 on Builder)";
      const outArtifactText = escapeHtml(truncateText((m2.output_artifacts || [".xlsx"]).join(", "), 24));
      const ring = (id) => selectedSvgNode === id ? `filter="url(#selGlow)"` : "";

      document.getElementById("reactive-svg-container").innerHTML = `
        <svg viewBox="0 0 1120 295" width="100%" style="min-width: 860px; display:block;" role="img" aria-label="Live Reactive Skill-RAG Pipeline Diagram">
          <defs>
            <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_PRIMARY}}"/></marker>
            <marker id="arr-pass" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_PASS}}"/></marker>
            <marker id="arr-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_TEAL}}"/></marker>
            <marker id="arr-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${{C_MUTED_STROKE}}"/></marker>
            <filter id="selGlow" x="-8%" y="-8%" width="116%" height="116%">
              <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#104e8b" flood-opacity="0.28"/>
            </filter>
          </defs>

          <rect x="435" y="14" width="435" height="128" rx="10" fill="#f1f5f9" opacity="0.65"/>
          <text x="448" y="31" font-size="10.5" font-weight="700" fill="#475569" letter-spacing="0.05em">UPPER LANE — DELIVERABLE BUILDER SKILLS (01..06, SCORE ≥ 0.32)</text>

          <rect x="435" y="162" width="435" height="115" rx="10" fill="#f0fdfa" opacity="0.65"/>
          <text x="448" y="179" font-size="10.5" font-weight="700" fill="#0f766e" letter-spacing="0.05em">LOWER FAST-PATH — DIRECT ACTUARIAL Q&amp;A (SKILL 07 OR τ &lt; 0.32)</text>

          <line x1="195" y1="145" x2="228" y2="145" stroke="${{C_PRIMARY}}" stroke-width="2.4" marker-end="url(#arr-blue)"/>
          <path d="M 405 125 C 425 125, 422 84, 448 84" fill="none" stroke="${{upperEdgeColor}}" stroke-width="${{builderActive ? 2.5 : 1.5}}" marker-end="url(#${{builderActive ? "arr-blue" : "arr-muted"}})"/>
          <line x1="636" y1="84" x2="672" y2="84" stroke="${{s1ToS2Color}}" stroke-width="${{builderActive && isStage2 ? 2.5 : 1.6}}" stroke-dasharray="${{builderActive && !isStage2 ? "5,4" : "none"}}" marker-end="url(#${{builderActive && isStage2 ? "arr-pass" : "arr-muted"}})"/>
          <path d="M 858 84 C 885 84, 882 130, 908 130" fill="none" stroke="${{builderActive ? (isStage2 ? C_PASS : C_PRIMARY) : C_MUTED_STROKE}}" stroke-width="${{builderActive ? 2.2 : 1.4}}" marker-end="url(#${{builderActive ? (isStage2 ? "arr-pass" : "arr-blue") : "arr-muted"}})"/>
          <path d="M 405 165 C 425 165, 425 224, 520 224" fill="none" stroke="${{qaEdgeColor}}" stroke-width="${{isQA ? 2.6 : 1.5}}" marker-end="url(#${{isQA ? "arr-teal" : "arr-muted"}})"/>
          <path d="M 775 224 C 860 224, 875 162, 908 162" fill="none" stroke="${{qaEdgeColor}}" stroke-width="${{isQA ? 2.6 : 1.5}}" marker-end="url(#${{isQA ? "arr-teal" : "arr-muted"}})"/>

          <g class="svg-node" onclick="selectSvgNode('query')" ${{ring("query")}}>
            <rect class="node-box" x="16" y="102" width="179" height="86" rx="10" fill="${{C_PRIMARY_BG}}" stroke="${{C_PRIMARY}}" stroke-width="2"/>
            <text x="28" y="123" font-size="10.5" font-weight="700" fill="${{C_PRIMARY}}">1. LIVE ACTUARY QUERY</text>
            <text x="28" y="143" font-size="12" font-weight="600" fill="${{C_INK}}">"$${{qSnippet}}"</text>
            <text x="28" y="163" font-size="11" font-family="monospace" fill="#475569">Query Tokens: ${{d.query_tokens}} tok</text>
            <text x="28" y="178" font-size="10.5" fill="#64748b">Click any node to inspect</text>
          </g>

          <g class="svg-node" onclick="selectSvgNode('router')" ${{ring("router")}}>
            <rect class="node-box" x="232" y="95" width="173" height="100" rx="10" fill="#ffffff" stroke="${{C_PRIMARY}}" stroke-width="2.2"/>
            <text x="244" y="116" font-size="10.5" font-weight="700" fill="${{C_PRIMARY}}">2. $0 VECTOR ROUTER</text>
            <text x="244" y="135" font-size="11.5" font-weight="700" fill="${{C_INK}}">${{skillShort}}</text>
            <text x="244" y="153" font-size="11" font-family="monospace" fill="#334155">Conf: ${{r.confidence.toFixed(2)}} (+${{r.margin_vs_runner_up.toFixed(2)}})</text>
            <rect x="244" y="163" width="148" height="22" rx="5" fill="${{isQA ? C_TEAL_BG : C_PASS_BG}}"/>
            <text x="318" y="178" text-anchor="middle" font-size="10.5" font-weight="700" font-family="monospace" fill="${{isQA ? C_TEAL : C_PASS}}">
              ${{r.triggered_fallback ? "τ < 0.32 → Q&A Gate" : (isQA ? "Direct Skill 07 Q&A" : "Score ≥ 0.32 → Builder")}}
            </text>
          </g>

          <g class="svg-node" opacity="${{builderActive ? 1 : 0.42}}" onclick="selectSvgNode('stage1')" ${{ring("stage1")}}>
            <rect class="node-box" x="452" y="42" width="184" height="84" rx="10" fill="${{s1Fill}}" stroke="${{s1Stroke}}" stroke-width="2"/>
            <text x="464" y="62" font-size="10.5" font-weight="700" fill="${{builderActive ? s1Stroke : C_MUTED_TEXT}}">3A. STAGE 1 INTAKE GATE</text>
            <text x="464" y="81" font-size="11.5" font-weight="600" fill="${{C_INK}}">${{gateStatusText}}</text>
            <text x="464" y="99" font-size="11" font-family="monospace" fill="#334155">Common (${{t.common_orchestrator_tokens}}) + Stg1 (${{t.stage1_tokens}})</text>
            <text x="464" y="115" font-size="10.5" font-weight="600" fill="${{C_PASS}}">Saves ${{t.turn1_savings_vs_single_stage_pct}}% on Turn 1</text>
          </g>

          <g class="svg-node" opacity="${{builderActive ? (isStage2 ? 1 : 0.58) : 0.38}}" onclick="selectSvgNode('stage2')" ${{ring("stage2")}}>
            <rect class="node-box" x="676" y="42" width="182" height="84" rx="10" fill="${{s2Fill}}" stroke="${{s2Stroke}}" stroke-width="2"/>
            <text x="688" y="62" font-size="10.5" font-weight="700" fill="${{builderActive && isStage2 ? C_PRIMARY : C_MUTED_TEXT}}">4A. STAGE 2 BLUEPRINT</text>
            <text x="688" y="81" font-size="11.5" font-weight="600" fill="${{C_INK}}">${{s2StatusText}}</text>
            <text x="688" y="99" font-size="10.5" fill="#475569">${{escapeHtml(truncateText(m2.selected_option, 27))}}</text>
            <text x="688" y="115" font-size="10.5" font-family="monospace" fill="#334155">Formula &amp; Audit Rules</text>
          </g>

          <g class="svg-node" opacity="${{isQA ? 1 : 0.42}}" onclick="selectSvgNode('qa')" ${{ring("qa")}}>
            <rect class="node-box" x="524" y="188" width="251" height="76" rx="10" fill="${{qaFill}}" stroke="${{qaStroke}}" stroke-width="2"/>
            <text x="536" y="208" font-size="10.5" font-weight="700" fill="${{isQA ? C_TEAL : C_MUTED_TEXT}}">3B. DIRECT ACTUARIAL Q&amp;A BYPASS</text>
            <text x="536" y="226" font-size="11.5" font-weight="600" fill="${{C_INK}}">${{qaStatusText}}</text>
            <text x="536" y="244" font-size="10.5" fill="#334155">Assumptions → Formula + Intuition → Caveats</text>
            <text x="536" y="258" font-size="10" font-family="monospace" fill="#0f766e">Zero Spreadsheet / File-Upload Friction</text>
          </g>

          <g class="svg-node" onclick="selectSvgNode('output')" ${{ring("output")}}>
            <rect class="node-box" x="912" y="96" width="192" height="98" rx="10" fill="${{outFill}}" stroke="${{outStroke}}" stroke-width="2.2"/>
            <text x="924" y="117" font-size="10.5" font-weight="700" fill="${{outStroke}}">5. GOVERNED OUTPUT &amp; LOG</text>
            <text x="924" y="136" font-size="11.5" font-weight="700" fill="${{C_INK}}">${{outArtifactText}}</text>
            <text x="924" y="154" font-size="11" font-family="monospace" fill="#334155">Active Prompt: ${{t.active_injected_tokens}} tok</text>
            <text x="924" y="171" font-size="10.5" font-weight="700" fill="${{C_PASS}}">Saved ${{t.savings_vs_full_library_pct}}% vs Full Library</text>
            <text x="924" y="186" font-size="10" font-family="monospace" fill="#475569">✓ Logged: queries.jsonl</text>
          </g>
        </svg>
      `;

      const NODE_DETAILS = {{
        query: `<strong>Node 1 (Live Actuary Query):</strong> Captures raw natural-language request (<code>${{d.query_tokens}} tokens</code>) without requiring the actuary to write defensive prompt rules.`,
        router: `<strong>Node 2 ($0 Contrastive Block-0 Router):</strong> Embeds only YAML Block-0 headers + negative triggers. Matched <code>${{escapeHtml(r.routed_skill_id)}}</code> at <code>${{r.confidence.toFixed(2)}}</code> (threshold <code>τ = 0.32</code>).`,
        stage1: `<strong>Node 3A (Stage 1 Intake Gate):</strong> Wraps <code>00_common_orchestrator.md</code> (${{t.common_orchestrator_tokens}} tok) + <code>STAGE 1</code> (${{t.stage1_tokens}} tok) to confirm scope &amp; uploads first—cutting Turn-1 prompt cost by <strong>${{t.turn1_savings_vs_single_stage_pct}}%</strong>.`,
        stage2: `<strong>Node 4A (Stage 2 Execution Blueprint):</strong> Injects confirmed actuary choice (<em>"${{escapeHtml(m2.selected_option)}}"</em>) + <code>STAGE 2</code> (${{t.stage2_tokens}} tok) enforcing dynamic Excel formulas, color coding, and PASS/FAIL reconciliation.`,
        qa: `<strong>Node 3B (Direct Actuarial Domain Q&amp;A):</strong> Activated whenever <code>07_actuarial_domain_qa</code> wins or builder confidence falls below <code>0.32</code>—delivering formulas, mini worked examples, and ASOP/IFRS caveats in one turn.`,
        output: `<strong>Node 5 (Governed Deliverable &amp; Audit Trail):</strong> Outputs copy-ready governed prompt + reference <code>${{escapeHtml((m2.output_artifacts || []).join("/"))}}</code> artifact and appends an immutable trace to <code>queries.jsonl</code>.`
      }};

      document.getElementById("svg-node-inspector").innerHTML = `
        <div>${{NODE_DETAILS[selectedSvgNode] || NODE_DETAILS.router}}</div>
        <span class="mono" style="font-size:11.5px; color:var(--ink-500);">Click any box in the diagram above to inspect</span>
      `;
    }}

    function renderAll() {{
      if (!currentData) return;
      renderLeftRail(currentData);
      renderWorkbench(currentData);
      renderReactiveSvg(currentData);
    }}

    window.addEventListener("DOMContentLoaded", () => {{
      document.getElementById("live-query-input").addEventListener("keydown", (ev) => {{
        if (ev.key === "Enter") {{ ev.preventDefault(); runCustomQuery(); }}
      }});
      renderStarterChips();
      pickStarter(activeStarterIdx);
    }});
  </script>
</body>
</html>
"""
    # Fix accidental double-$ in SVG snippet
    html = html.replace('>"$${qSnippet}"<', '>"${qSnippet}"<')
    OUT_PATH.write_text(html, encoding="utf-8")
    print(f"Built zero-CDN standalone_studio.html ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    build_standalone()

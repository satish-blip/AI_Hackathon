#!/usr/bin/env python3
"""Offline $0 Local Skill Indexer (ingest.py — v2.0).

Parses prompts/00_common_orchestrator.md and skills/01..16_*.md, extracts YAML Block 0
(including when_not_to_use boundaries for the Pre-Flight Skill-Need Router), Stage 1,
Stage 2, selectable Stage-1 intake options, token counts, and contrastive Block-0 vectors.
Persists everything cleanly to app/index/skill_index.json.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List

PREWORK_DIR = Path(__file__).resolve().parent.parent
SKILLS_DIR = PREWORK_DIR / "skills"
COMMON_PROMPT_PATH = PREWORK_DIR / "prompts" / "00_common_orchestrator.md"
INDEX_OUT_PATH = Path(__file__).resolve().parent / "index" / "skill_index.json"
STAGE_DELIMITER = "<!-- STAGE_SPLIT -->"

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how", "in",
    "into", "is", "it", "my", "of", "on", "or", "our", "that", "the", "these",
    "this", "to", "up", "with", "all", "make", "create", "build", "plan",
}

SKILL_UI_OPTIONS: Dict[str, List[str]] = {
    "excel_governance_modeling": [
        "Multi-Tab Flow (Notes -> Inputs -> Calculations -> Summary -> Checks)",
        "Compact Single-Sheet Left-to-Right Pricing Calculator",
        "Include Rate-Change Sensitivity Table + Worked Formula Check",
    ],
    "consulting_ppt_builder": [
        "[2] Balanced Story & Chart (35-55 words/slide, Recommended)",
        "[1] Visual-First Executive Waterfalls & Diagrams (<=25 words/slide)",
        "[3] Detailed Pricing Committee Pack + Segment Impact Tables",
    ],
    "governed_web_app_builder": [
        "Single-Screen Pricing Tool + Shared-Seed Formula Excel Audit Mirror",
        "Spliced Body-Tail Fit + MLE vs Method-of-Moments Dual Check",
        "Include Plain-English (i) Diagnostic Plot Guides & AUDIT_TRAIL.md",
    ],
    "policy_document_analyzer": [
        "[4] Complete Actuarial Slip Review (Schedule, Perils, Tower & Exclusions)",
        "[1] Layer Structure, Peril/Region Deductibles & Tower View Only",
        "[2] Coverages, Perils & Territorial Scope Only",
        "[3] Exclusions, Sub-Limits, Hours Clauses & Pricing Impact Only",
    ],
    "loss_run_extractor": [
        "Accident Year + Paid/Case/ALAE/Recovery Tie-Out + Top-10 Claims (Default)",
        "Policy Year Grouping + Indemnity-Only Experience Summary",
        "Include 250k Large-Loss Excess Capping Formula Column",
    ],
    "excel_rater_dependency_graph": [
        "[5] Complete 4-Part Rater Audit (Factors, Lookups, Flow & Sensitivity)",
        "[4] One-Way (Ceteris Paribus) Final-Premium Sensitivity Focus",
        "[3] End-to-End Rating Flow + Hardcoded Magic-Constant Flags",
    ],
    "actuarial_domain_qa": [
        "Direct P&C Actuarial Answer (Takeaway + Formula + Worked Check + Caveats)",
        "Commercial Lines / Reinsurance Pricing Emphasis",
        "Reserving / Credibility / ASOP & IFRS 17 Emphasis",
    ],
    "loss_reserving_triangle_ibnr": [
        "Paid + Incurred Triangles + 3/5-Yr Vol-Weighted LDFs + CL/BF/Cape Cod IBNR",
        "Trended Ultimate Loss Ratio Projection for Commercial Pricing",
        "Include Actual-vs-Expected (AvE) Emergence & Tail Sensitivity Check",
    ],
    "rate_indication_onlevel_trending": [
        "Loss Ratio Method + Parallelogram CRLF + Classical Credibility (N=1,082)",
        "Extension-of-Exposures On-Leveling + Cat/Non-Cat Split + PLR Indication",
        "Pure Premium Indication Method + Trend & Credibility Complement Walk",
    ],
    "reinsurance_treaty_xol_pricing": [
        "Per-Risk XoL: Leveraged Ground-Up Burn + ILF Exposure + 1@100% Reinstatement",
        "Casualty XoL: Pro-Rata vs Included ALAE + Excess LDFs + Kreps Risk Load",
        "Quota-Share Treaty: Sliding-Scale Commission & Loss Corridor Calculator",
    ],
    "glm_relativity_and_retention_opt": [
        "Freq x Sev Log-Link GLM Relativities + Revenue-Neutral Off-Balance + Double-Lift",
        "Renewal Collar Dislocation Histogram + Logistic Retention Margin Optimization",
        "Credibility-Smoothed Relativity Selection + 95% Wald CI & Monotonicity Checks",
    ],
    "portfolio_monitoring_ave_pack": [
        "Monthly RARC Walk + Centered Mix-Shift Attribution + Cohort AvE Tracker",
        "Lloyd's Renewal Price Index (RPI) Decomposing Exposure, Limit/Ded & Pure Rate",
        "New vs Renewal Adequacy (AP/TP), Hit Ratio & Red/Amber Escalation Alerts",
    ],
    "catastrophe_pml_accumulation": [
        "10,000-Yr YLT Roll-Up: Gross/Ceded/Net OEP, AEP, AAL & 1-in-100/250 PML/TVaR",
        "Standalone Peril vs Diversified All-Perils PML & Reinstatement Erosion",
        "Poisson ELT Analytical OEP Approximation + Non-Modeled Cat Budget Load",
    ],
    "ifrs17_paa_gmm_valuation": [
        "IFRS 17 PAA LRC + Onerous Loss Component + Discounted LIC + Quantile/CoC RA",
        "Solvency II / IFRS 17 Yield-Curve BEL Cashflows + Para 119 Confidence Check",
        "Quarterly Insurance Revenue, Service Expense & IFIE Roll-Forward Schedule",
    ],
    "actuarial_data_reconciliation_qa": [
        "ASOP 23 Policy-to-Claims Relational Join + Day-Count Earned Exposure + GL Tie-Out",
        "Orphan Claim, Coverage-Date Window & Duplicate Transaction Hygiene Audit",
        "Pre-GLM / Pre-Reserving Exception Disposition & Materiality Sign-Off Log",
    ],
    "non_technical_stakeholder_communication": [
        "[2] Bad News / Adverse Change (Headline + Range + Booking Trade-Off + After-Tax Impact)",
        "[1] Results Update (Headline First + <= 3 Key Messages + Plain-English Jargon Table)",
        "[3] Decision Request + 3-5 Anticipated Challenges (3-5 min Spoken Talking Points)",
    ],
}

SAMPLE_ARTIFACT_MAP: Dict[str, Dict[str, str]] = {
    "excel_governance_modeling": {
        "filename": "governed_excel_pricing_demo.xlsx",
        "label": "governed_excel_pricing_demo.xlsx (5 Left-to-Right Formula Tabs)",
    },
    "consulting_ppt_builder": {
        "filename": "",
        "label": "Executive Action-Title & Reconciled Waterfall Storyboard (Zero Python)",
    },
    "governed_web_app_builder": {
        "filename": "governed_excel_pricing_demo.xlsx",
        "label": "AUDIT_TRAIL.md + Dual Estimators + Shared-Seed Excel Mirror (.xlsx)",
    },
    "policy_document_analyzer": {
        "filename": "policy_tower_analysis_demo.xlsx",
        "label": "policy_tower_analysis_demo.xlsx (Schedule, Perils, Tower & Exclusions)",
    },
    "loss_run_extractor": {
        "filename": "loss_run_reconciled_demo.xlsx",
        "label": "loss_run_reconciled_demo.xlsx (Carrier Tie-Out + Ex-CWOP SUMIFS Tabs)",
    },
    "excel_rater_dependency_graph": {
        "filename": "rater_dependency_explorer_demo.html",
        "label": "rater_dependency_explorer_demo.html (Sample Interactive Rater Audit Demo)",
    },
    "actuarial_domain_qa": {
        "filename": "",
        "label": "Single-Turn P&C Actuarial Advisory Answer (Front-Loaded Formulas)",
    },
    "loss_reserving_triangle_ibnr": {
        "filename": "governed_excel_pricing_demo.xlsx",
        "label": "6-Tab AY x Dev Triangle, Vol-Weighted LDF & CL/BF/Cape Cod IBNR Spec",
    },
    "rate_indication_onlevel_trending": {
        "filename": "governed_excel_pricing_demo.xlsx",
        "label": "5-Tab Parallelogram CRLF, Trend, Credibility & PLR Rate Filing Spec",
    },
    "reinsurance_treaty_xol_pricing": {
        "filename": "policy_tower_analysis_demo.xlsx",
        "label": "5-Tab Leveraged XoL Burn + ILF Exposure + Reinstatement ROL Spec",
    },
    "glm_relativity_and_retention_opt": {
        "filename": "",
        "label": "5-Tab GLM Relativity, Exact Off-Balance, Dislocation & Retention Spec",
    },
    "portfolio_monitoring_ave_pack": {
        "filename": "",
        "label": "5-Tab RARC Walk, Centered Mix-Shift Attribution & Cohort AvE Spec",
    },
    "catastrophe_pml_accumulation": {
        "filename": "policy_tower_analysis_demo.xlsx",
        "label": "5-Tab YLT/ELT OEP & AEP Exceedance, 1-in-250 TVaR & Net Cat Spec",
    },
    "ifrs17_paa_gmm_valuation": {
        "filename": "",
        "label": "5-Tab IFRS 17 PAA LRC, Discounted LIC BEL & Quantile/CoC RA Spec",
    },
    "actuarial_data_reconciliation_qa": {
        "filename": "loss_run_reconciled_demo.xlsx",
        "label": "5-Tab ASOP 23 Policy-Claims Join, Pro-Rata Exposure & GL Tie-Out Spec",
    },
    "non_technical_stakeholder_communication": {
        "filename": "",
        "label": "Plain-English Board & Executive Briefing Note / Talking Points",
    },
}


def estimate_bpe_tokens(text: str) -> int:
    cleaned = re.sub(r"[-=]{3,}", "---", text)
    return max(int(round(len(cleaned.split()) * 1.33)), int(round(len(cleaned) / 4.2)))


def parse_simple_yaml(yaml_text: str) -> Dict[str, object]:
    data: Dict[str, object] = {}
    lines = yaml_text.strip().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.strip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([a-zA-Z0-9_]+):\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key, rest = m.group(1), m.group(2).strip()
        if rest == ">":
            folded: List[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or not lines[i].strip()):
                if lines[i].strip():
                    folded.append(lines[i].strip())
                i += 1
            data[key] = " ".join(folded)
        elif rest == "":
            items: List[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or not lines[i].strip()):
                stripped = lines[i].strip()
                if stripped.startswith("- "):
                    items.append(stripped[2:].strip().strip('"').strip("'"))
                i += 1
            data[key] = items
        elif rest.startswith("[") and rest.endswith("]"):
            inner = rest[1:-1].strip()
            data[key] = [x.strip().strip('"').strip("'") for x in inner.split(",") if x.strip()]
            i += 1
        else:
            data[key] = rest.strip('"').strip("'")
            i += 1
    return data


def normalize_stem(word: str) -> str:
    w = word.lower()
    for suffix in ("ing", "tion", "ions", "ed", "es", "s"):
        if len(w) > len(suffix) + 3 and w.endswith(suffix):
            return w[: -len(suffix)]
    return w


def tokenize_features(text: str, include_bigrams: bool = True) -> List[str]:
    raw_words = [
        normalize_stem(w)
        for w in re.findall(r"[a-zA-Z0-9]+", text.lower())
        if w.lower() not in STOPWORDS and len(w) > 1
    ]
    if not include_bigrams:
        return raw_words
    bigrams = [f"{raw_words[j]}_{raw_words[j + 1]}" for j in range(len(raw_words) - 1)]
    return raw_words + bigrams


def extract_stage1_bullets(stage1_text: str) -> List[str]:
    bullets: List[str] = []
    for line in stage1_text.splitlines():
        s = line.strip()
        if re.match(r"^(\d+\.|-)\s+\*\*", s):
            clean = re.sub(r"^(\d+\.|-)\s+", "", s)
            clean = re.sub(r"\*\*(.*?)\*\*", r"\1", clean)
            clean = clean.replace("`", "")
            bullets.append(clean)
    return bullets[:4] or ["Direct Actuarial Q&A: Answers immediately in a single turn without intake gates."]


def build_index() -> Dict[str, object]:
    common_prompt = COMMON_PROMPT_PATH.read_text(encoding="utf-8").strip()
    common_tokens = estimate_bpe_tokens(common_prompt)

    skills_raw = []
    df_block0: Counter[str] = Counter()
    df_naive: Counter[str] = Counter()

    for path in sorted(SKILLS_DIR.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, flags=re.DOTALL)
        if not m:
            continue
        yaml_raw, body = m.group(1), m.group(2)
        meta = parse_simple_yaml(yaml_raw)
        stage1, stage2 = body.split(STAGE_DELIMITER, 1)
        stage1 = stage1.strip()
        stage2 = stage2.strip()

        sid = str(meta["skill_id"])
        pos_text = " ".join(
            [
                str(meta["title"]) * 2,
                str(meta["domain"]),
                str(meta["intent_summary"]) * 2,
                " ".join(meta.get("trigger_queries", [])),  # type: ignore[arg-type]
            ]
        )
        neg_text = " ".join(meta.get("negative_triggers", []))  # type: ignore[arg-type]

        pos_feats = tokenize_features(pos_text, include_bigrams=True)
        neg_feats = tokenize_features(neg_text, include_bigrams=True)
        naive_feats = tokenize_features(body, include_bigrams=False)

        for t in set(pos_feats + neg_feats):
            df_block0[t] += 1
        for t in set(naive_feats):
            df_naive[t] += 1

        s1_tok = estimate_bpe_tokens(stage1)
        s2_tok = estimate_bpe_tokens(stage2)
        hdr_tok = estimate_bpe_tokens(yaml_raw)

        artifacts = meta.get("output_artifacts", [])
        triggers = meta.get("trigger_queries", [])
        embedding_text = (
            f"{meta['title']}. Domain: {meta['domain']}. "
            f"Purpose: {meta['intent_summary']} "
            f"Deliverables: {', '.join(artifacts)}. "
            f"Example requests: {'; '.join(triggers)}"
        )

        skills_raw.append(
            {
                "file": path.name,
                "skill_id": sid,
                "title": str(meta["title"]),
                "domain": str(meta["domain"]),
                "intent_summary": str(meta["intent_summary"]),
                "when_not_to_use": str(meta.get("when_not_to_use", "")),
                "output_artifacts": artifacts,
                "trigger_queries": triggers,
                "negative_triggers": meta.get("negative_triggers", []),
                "embedding_text": embedding_text,
                "stage1_markdown": stage1,
                "stage2_markdown": stage2,
                "stage1_questions": extract_stage1_bullets(stage1),
                "ui_options": SKILL_UI_OPTIONS.get(sid, ["Use Recommended Actuarial Defaults"]),
                "sample_artifact": SAMPLE_ARTIFACT_MAP.get(sid, {"filename": "", "label": ""}),
                "tokens": {
                    "header_index_only": hdr_tok,
                    "stage1": s1_tok,
                    "stage2": s2_tok,
                    "llm_full": s1_tok + s2_tok,
                },
                "_pos_feats": pos_feats,
                "_neg_feats": neg_feats,
                "_naive_feats": naive_feats,
            }
        )

    n = len(skills_raw)
    idf_b0 = {t: round(math.log((1.0 + n) / (1.0 + f)) + 1.0, 5) for t, f in df_block0.items()}
    idf_naive = {t: round(math.log((1.0 + n) / (1.0 + f)) + 1.0, 5) for t, f in df_naive.items()}

    def vec(feats: List[str], idf_map: Dict[str, float]) -> Dict[str, float]:
        tf = Counter(feats)
        return {t: round((1.0 + math.log(c)) * idf_map.get(t, 1.4), 5) for t, c in tf.items()}

    skills_indexed = []
    total_library_llm_tokens = common_tokens
    for item in skills_raw:
        item["pos_vec"] = vec(item.pop("_pos_feats"), idf_b0)
        item["neg_vec"] = vec(item.pop("_neg_feats"), idf_b0)
        item["naive_vec"] = vec(item.pop("_naive_feats"), idf_naive)
        total_library_llm_tokens += item["tokens"]["llm_full"]
        skills_indexed.append(item)

    payload = {
        "schema_version": "2.2",
        "builder_threshold": 0.32,
        "qa_fallback_skill_id": "actuarial_domain_qa",
        "common_orchestrator_prompt": common_prompt,
        "common_orchestrator_tokens": common_tokens,
        "full_library_stuffing_tokens": total_library_llm_tokens,
        "idf_block0": idf_b0,
        "idf_naive": idf_naive,
        "skills": skills_indexed,
    }

    INDEX_OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    INDEX_OUT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Indexed {len(skills_indexed)} v2.2 skills -> {INDEX_OUT_PATH} (Full library = {total_library_llm_tokens} tok)")
    return payload


if __name__ == "__main__":
    build_index()

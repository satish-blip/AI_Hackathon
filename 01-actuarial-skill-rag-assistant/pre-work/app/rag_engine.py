#!/usr/bin/env python3
"""Zero-API-Key Actuarial Skill-RAG Runtime Engine (rag_engine.py).

Evaluates any arbitrary live actuary query against the 7-skill index, enforces the
τ = 0.32 Q&A confidence threshold, logs every query to logs/queries.jsonl, and returns:
  - Method 1: Baseline Ungoverned Raw Prompt + Naive Full-Text Router diagnosis
  - Method 2: Governed Two-Stage Skill-RAG (Common Orchestrator + Stage 1/2 + Copy-Ready Prompt)
  - Reactive SVG state object driving the live visual pipeline diagram in View B
"""

from __future__ import annotations

import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from ingest import INDEX_OUT_PATH, build_index, estimate_bpe_tokens, tokenize_features

LOG_PATH = Path(__file__).resolve().parent / "logs" / "queries.jsonl"

UNGOVERNED_RISKS_BY_SKILL: Dict[str, List[str]] = {
    "excel_governance_modeling": [
        "Hardcodes Python-computed numbers into cells instead of dynamic Excel formulas.",
        "Mixes assumptions and outputs on one sheet without color coding or left-to-right lineage.",
        "Often inserts PivotTables or VBA macros that silently fail to refresh when inputs change.",
        "Omits a centralized 04_Checks tab and formula audit guide for complex layer/lookup logic.",
    ],
    "consulting_ppt_builder": [
        "Produces dense 150-word bullet walls instead of executive flowcharts and KPI callouts.",
        "Ignores corporate slide master, margins, typography, and brand hex colors.",
        "Never asks upfront whether the audience needs Low, Medium, or High text-vs-infographic density.",
        "Uses generic topic headers ('Slide 3: Results') instead of action-oriented governing takeaways.",
    ],
    "governed_web_app_builder": [
        "Silently guesses truncation rules, tail thresholds, and zero-claim handling without asking.",
        "Fits parameters via a single black-box library call with no independent analytical cross-check.",
        "Renders diagnostic plots with zero plain-English (i) reading guides for reviewers.",
        "Provides no shared-seed, formula-driven Excel mirror to audit simulation outputs cell-for-cell.",
    ],
    "policy_document_analyzer": [
        "Dumps unstructured chat paragraphs instead of filterable Excel pricing tables.",
        "Never asks whether the actuary needs Structure, Coverages, Exclusions, or All.",
        "Misses peril x region aggregate deductibles, layer exhaustion checks, and implied ROL formulas.",
        "Risks hallucinating silent coverage terms without page/clause citations or ambiguity flags.",
    ],
    "loss_run_extractor": [
        "Skips PDF-to-Excel control total tie-outs—allowing dropped claim rows to pass unnoticed.",
        "Writes static summary tables or unrefreshed PivotTables instead of 100% SUMIFS/COUNTIFS formulas.",
        "Leaves cryptic carrier peril/status codes untranslated instead of standardized English.",
        "Omits dynamic LARGE/INDEX/MATCH ranking for largest losses across years, perils, and locations.",
    ],
    "excel_rater_dependency_graph": [
        "Describes sheets superficially without tracing cross-sheet VLOOKUP / XLOOKUP / INDEX-MATCH chains.",
        "Treats every rating factor as purely multiplicative—missing Minimum Premium floors & renewal caps.",
        "Fails to flag hardcoded magic constants (e.g., *1.075) or orphan lookup tables buried in formulas.",
        "Cannot isolate one-way (ceteris paribus) final-premium shifts holding all other inputs fixed.",
    ],
    "actuarial_domain_qa": [
        "Without the τ=0.32 Q&A gate, naive Top-1 RAG force-matches an Excel/Policy builder skill!",
        "Wrongly asks the actuary to upload files or configure spreadsheet tabs for a conceptual question.",
        "Answers generically without explicit actuarial formulas, credibility weights, or mini numerical checks.",
        "Fails to state portfolio caveats (e.g., reserve strengthening, tail sample size, censoring).",
    ],
}


import re

SKILL_ANCHOR_PATTERNS: Dict[str, str] = {
    "consulting_ppt_builder": r"\b(ppt|pptx|powerpoint|slide|slides|deck|storyboard|infographic|presentation)\b",
    "loss_run_extractor": r"\b(loss\s+run|loss\s+runs|bordereau|bordereaux|claim\s+totals)\b",
    "policy_document_analyzer": r"\b(policy\s+wording|policy\s+document|slip|slips|binder|insurance\s+tower|exclusions|endorsements|wording)\b",
    "excel_rater_dependency_graph": r"\b(rater|dependency\s+graph|ceteris\s+paribus|factor\s+relations)\b",
    "governed_web_app_builder": r"\b(web\s+app|web\s+application|streamlit|browser\s+tool|single-page\s+web|interactive\s+web)\b",
    "excel_governance_modeling": r"\b(excel\s+model|excel\s+pricing|excel\s+sheet|excel\s+calculator|excel\s+workbook|spreadsheet|no\s+pivottables|no\s+vba)\b",
}


def anchor_boost_for_query(query: str, sid: str) -> float:
    pat = SKILL_ANCHOR_PATTERNS.get(sid)
    if not pat:
        return 0.0
    matches = re.findall(pat, query.lower())
    if not matches:
        return 0.0
    if sid == "excel_governance_modeling":
        for spec in ("loss_run_extractor", "policy_document_analyzer", "excel_rater_dependency_graph"):
            if re.search(SKILL_ANCHOR_PATTERNS[spec], query.lower()):
                return 0.0
    return 0.38 + 0.08 * min(2, len(matches) - 1)


def asymmetric_sim(q_vec: Dict[str, float], doc_vec: Dict[str, float]) -> float:
    dot = sum(v * doc_vec.get(k, 0.0) for k, v in q_vec.items())
    na = math.sqrt(sum(v * v for v in q_vec.values()))
    nb = math.sqrt(sum(v * v for v in doc_vec.values()))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * (nb ** 0.55))


class SkillRAGEngine:
    def __init__(self) -> None:
        if not INDEX_OUT_PATH.exists():
            build_index()
        self.index = json.loads(INDEX_OUT_PATH.read_text(encoding="utf-8"))
        self.skills_by_id = {s["skill_id"]: s for s in self.index["skills"]}

    def _query_vec(self, query: str, include_bigrams: bool, idf_key: str) -> Dict[str, float]:
        feats = tokenize_features(query, include_bigrams=include_bigrams)
        tf = Counter(feats)
        idf_map = self.index[idf_key]
        return {t: (1.0 + math.log(c)) * idf_map.get(t, 1.4) for t, c in tf.items()}

    def evaluate_query(
        self,
        query: str,
        stage: str = "stage1",
        selected_option: Optional[str] = None,
        log_event: bool = True,
    ) -> Dict[str, object]:
        q_clean = (query or "").strip()
        if not q_clean:
            q_clean = "Extract all claims from this carrier PDF loss run and verify Excel totals match."

        q_vec_b0 = self._query_vec(q_clean, include_bigrams=True, idf_key="idf_block0")
        q_vec_naive = self._query_vec(q_clean, include_bigrams=False, idf_key="idf_naive")

        scored = []
        naive_scored = []
        for s in self.index["skills"]:
            sid = s["skill_id"]
            pos_c = asymmetric_sim(q_vec_b0, s["pos_vec"])
            neg_c = asymmetric_sim(q_vec_b0, s["neg_vec"])
            boost = anchor_boost_for_query(q_clean, sid)
            conf = round(max(0.0, min(0.98, (pos_c - 0.30 * neg_c) * 0.72 + boost)), 3)

            naive_c = round(max(0.0, min(0.95, asymmetric_sim(q_vec_naive, s["naive_vec"]) * 0.55)), 3)
            scored.append({"skill_id": sid, "title": s["title"], "confidence": conf, "naive_score": naive_c})
            naive_scored.append((naive_c, sid, s["title"]))

        scored.sort(key=lambda x: x["confidence"], reverse=True)
        naive_scored.sort(reverse=True)

        top = scored[0]
        runner_up = scored[1]
        threshold = float(self.index["builder_threshold"])
        qa_sid = str(self.index["qa_fallback_skill_id"])

        triggered_fallback = False
        routed_sid = str(top["skill_id"])
        top_conf = float(top["confidence"])
        ru_conf = float(runner_up["confidence"])
        dominates = top_conf >= 0.18 and top_conf >= 1.75 * max(0.01, ru_conf)
        if routed_sid != qa_sid and top_conf < threshold and not dominates:
            routed_sid = qa_sid
            triggered_fallback = True

        is_qa = routed_sid == qa_sid
        matched_skill = self.skills_by_id[routed_sid]
        margin = round(float(top["confidence"]) - float(runner_up["confidence"]), 3)

        # Determine active turn route
        if is_qa:
            active_route = "DIRECT_DOMAIN_QA"
            effective_stage = "qa_direct"
        elif stage == "stage2":
            active_route = "STAGE_2_BUILD"
            effective_stage = "stage2"
        else:
            active_route = "STAGE_1_INTAKE_QA"
            effective_stage = "stage1"

        chosen_opt = selected_option or matched_skill["ui_options"][0]
        common_prompt = self.index["common_orchestrator_prompt"]
        common_tok = int(self.index["common_orchestrator_tokens"])
        s1_tok = int(matched_skill["tokens"]["stage1"])
        s2_tok = int(matched_skill["tokens"]["stage2"])
        full_skill_tok = common_tok + s1_tok + s2_tok
        full_lib_tok = int(self.index["full_library_stuffing_tokens"])
        q_tok = estimate_bpe_tokens(q_clean)

        if effective_stage == "stage1":
            injected_skill_block = matched_skill["stage1_markdown"]
            injected_tok = common_tok + s1_tok + q_tok
        elif effective_stage == "qa_direct":
            injected_skill_block = matched_skill["stage2_markdown"]
            injected_tok = common_tok + s2_tok + q_tok
        else:
            injected_skill_block = (
                f"## CONFIRMED ACTUARY STAGE-1 DECISIONS\n- Selected Direction: {chosen_opt}\n\n"
                + matched_skill["stage2_markdown"]
            )
            injected_tok = common_tok + s2_tok + q_tok + estimate_bpe_tokens(chosen_opt)

        assembled_prompt = (
            f"{common_prompt}\n\n"
            f"ACTIVE_ROUTE: {active_route}\n"
            f"MATCHED_SKILL: {routed_sid} (Confidence: {top['confidence']:.2f})\n\n"
            f"{injected_skill_block}\n\n"
            f"## ACTUARY LIVE REQUEST\n{q_clean}"
        )

        save_vs_single = round(100.0 * (1.0 - (common_tok + s1_tok) / max(1, full_skill_tok)), 1)
        save_vs_library = round(100.0 * (1.0 - injected_tok / max(1, full_lib_tok + q_tok)), 1)

        naive_top_score, naive_top_sid, naive_top_title = naive_scored[0]
        naive_second_score = naive_scored[1][0]
        naive_margin = round(naive_top_score - naive_second_score, 3)

        log_entry = {
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "query": q_clean,
            "matched_skill": routed_sid,
            "top_raw_candidate": top["skill_id"],
            "confidence": top["confidence"],
            "fallback_to_qa": triggered_fallback,
            "active_route": active_route,
            "injected_tokens": injected_tok,
            "saved_vs_library_pct": save_vs_library,
        }
        if log_event:
            LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
            with LOG_PATH.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(log_entry) + "\n")

        return {
            "query": q_clean,
            "query_tokens": q_tok,
            "routing": {
                "routed_skill_id": routed_sid,
                "routed_title": matched_skill["title"],
                "domain": matched_skill["domain"],
                "top_candidate_id": top["skill_id"],
                "confidence": top["confidence"],
                "margin_vs_runner_up": margin,
                "runner_up_id": runner_up["skill_id"],
                "threshold": threshold,
                "is_qa_route": is_qa,
                "triggered_fallback": triggered_fallback,
                "scores": scored,
            },
            "token_telemetry": {
                "common_orchestrator_tokens": common_tok,
                "stage1_tokens": s1_tok,
                "stage2_tokens": s2_tok,
                "active_injected_tokens": injected_tok,
                "single_stage_skill_tokens": full_skill_tok + q_tok,
                "full_library_stuffing_tokens": full_lib_tok + q_tok,
                "turn1_savings_vs_single_stage_pct": save_vs_single,
                "savings_vs_full_library_pct": save_vs_library,
            },
            "method_1_baseline": {
                "raw_prompt": q_clean,
                "raw_tokens": q_tok,
                "ungoverned_risks": UNGOVERNED_RISKS_BY_SKILL.get(routed_sid, []),
                "naive_keyword_router": {
                    "top_skill_id": naive_top_sid,
                    "top_title": naive_top_title,
                    "score": naive_top_score,
                    "margin": naive_margin,
                    "agrees_with_contrastive_rag": naive_top_sid == routed_sid,
                },
            },
            "method_2_skill_rag": {
                "active_route": active_route,
                "effective_stage": effective_stage,
                "intent_summary": matched_skill["intent_summary"],
                "output_artifacts": matched_skill["output_artifacts"],
                "stage1_questions": matched_skill["stage1_questions"],
                "ui_options": matched_skill["ui_options"],
                "selected_option": chosen_opt,
                "assembled_prompt": assembled_prompt,
                "sample_artifact": matched_skill["sample_artifact"],
            },
            "log_entry": log_entry,
        }

    def recent_logs(self, limit: int = 8) -> List[Dict[str, object]]:
        if not LOG_PATH.exists():
            return []
        lines = [ln for ln in LOG_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
        out = []
        for ln in reversed(lines[-limit:]):
            try:
                out.append(json.loads(ln))
            except json.JSONDecodeError:
                continue
        return out

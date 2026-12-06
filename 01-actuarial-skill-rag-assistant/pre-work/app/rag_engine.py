#!/usr/bin/env python3
"""Actuarial Skill-RAG Runtime Engine with Pre-Flight Skill-Need Router (rag_engine.py — v2.0).

Evaluates any live pricing/reserving actuary query in two explicit steps:
  Step 1 ($0 Vector + Anchor Shortlist): Scores all 7 skills locally.
  Step 2 (Pre-Flight Skill-Need Router): Decides BEFORE generation whether a skill blueprint
    is actually needed:
      - ENFORCE_SKILL   : User explicitly wants that skill's deliverable built/planned/extracted.
      - REFERENCE_ONLY  : Topic overlaps a builder skill, but user wants to understand, learn,
                          review, or sign off—borrows P&C concepts ONLY & suppresses templates.
      - NO_SKILL_NEEDED : Conceptual/math/market question—answers directly as a P&C Actuary.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from ingest import INDEX_OUT_PATH, build_index, estimate_bpe_tokens, tokenize_features

LOG_PATH = Path(__file__).resolve().parent / "logs" / "queries.jsonl"

UNGOVERNED_RISKS_BY_SKILL: Dict[str, List[str]] = {
    "excel_governance_modeling": [
        "Mixes hardcoded numbers and calculations on one sheet with no left-to-right lineage.",
        "Recommends PivotTables or macros that silently fail to refresh when assumptions change.",
        "Skips standard actuarial color coding and omits a centralized 04_Control_Checks sheet.",
        "Provides no worked numerical spot-check for layer capping or trend formulas.",
    ],
    "consulting_ppt_builder": [
        "Produces wordy bullet-wall slides instead of executive waterfalls and visual storyboards.",
        "Uses vague topic titles ('Slide 3: Impact') instead of complete takeaway Action Titles.",
        "Fails to translate technical model parameters into commercial underwriter/broker takeaways.",
        "Never confirms audience visual-density preference or corporate brand alignment upfront.",
    ],
    "governed_web_app_builder": [
        "Silently assumes censoring, trending, and tail-threshold rules without actuarial sign-off.",
        "Relies on a single black-box fit with no independent Method-of-Moments / analytical check.",
        "Shows Q-Q, Mean Excess, and Hill plots with no plain-English (i) reading guides.",
        "Includes no shared-seed, live-formula Excel mirror to verify simulated outputs.",
    ],
    "policy_document_analyzer": [
        "Summarizes slips in loose paragraphs instead of Excel-ready schedule and tower tables.",
        "Misses peril x region aggregate deductibles, exhaustion points, and implied ROL checks.",
        "Never checks layer attachment continuity for gaps or overlaps across an excess tower.",
        "Risks guessing silent policy terms instead of explicitly flagging unstated clauses.",
    ],
    "loss_run_extractor": [
        "Skips carrier-to-Excel control-total tie-outs, letting dropped claim rows slip through.",
        "Suggests static summary tables or PivotTables instead of 100% live SUMIFS/COUNTIFS formulas.",
        "Leaves cryptic carrier peril/status codes unstandardized.",
        "Omits dynamic LARGE / INDEX / MATCH top-loss ranking and excess-layer capping helpers.",
    ],
    "excel_rater_dependency_graph": [
        "Confuses 'rater' with machine-learning annotators instead of P&C insurance rating workbooks.",
        "Treats every rating factor as purely multiplicative, missing Min Premium floors and renewal collars.",
        "Fails to flag hardcoded magic constants (e.g., *1.075) or unused lookup tables.",
        "Does not isolate one-way (ceteris paribus) premium changes holding all other factors fixed.",
    ],
    "actuarial_domain_qa": [
        "Gives generic textbook definitions without P&C pricing/reserving portfolio context.",
        "Omits standard actuarial notation or skips a quick numerical check to verify intuition.",
        "Misses practical P&C pitfalls (on-leveling, reserve strengthening, thin excess data n < 10).",
    ],
}

SKILL_ANCHOR_PATTERNS: Dict[str, str] = {
    "consulting_ppt_builder": r"\b(ppt|pptx|powerpoint|slide|slides|deck|storyboard|infographic|presentation)\b",
    "loss_run_extractor": r"\b(loss\s+run|loss\s+runs|bordereau|bordereaux|claim\s+totals)\b",
    "policy_document_analyzer": r"\b(policy\s+wording|policy\s+document|slip|slips|binder|insurance\s+tower|exclusions|endorsements|wording)\b",
    "excel_rater_dependency_graph": r"\b(rater|rating\s+model|dependency\s+graph|dependency\s+flow|ceteris\s+paribus|factor\s+relations|territory\s+relativity)\b",
    "governed_web_app_builder": r"\b(web\s+app|web\s+application|web\s+pricing\s+tool|interactive\s+web|interactive\s+tool|streamlit|browser\s+tool|single-page\s+web)\b",
    "excel_governance_modeling": r"\b(excel\s+model|excel\s+pricing|excel\s+sheet|excel\s+template|excel\s+calculator|excel\s+workbook|excel\s+commercial|spreadsheet|no\s+pivottables|no\s+vba)\b",
}

# Advisory / learning / onboarding / governance sign-off patterns -> REFERENCE_ONLY or NO_SKILL_NEEDED
ADVISORY_OR_UNDERSTAND_REGEX = re.compile(
    r"("
    r"\b(understand|understanding|undertsnad\w*|unserstand\w*|learn|learning|onboard\w*|get\s+up\s+to\s+speed|familiariz\w*)\b"
    r"|\bhow\s+(can|should|do|would)\s+(i|we)\s+go\s+about\b"
    r"|\b(what\s+(actuarial\s+)?(governance\s+)?checks\s+should\s+(i|we)\s+require|before\s+signing\s+off|sign[- ]off\s+checklist|release\s+to\s+production)\b"
    r"|\b(how\s+do\s+(i|we)\s+calculate|what\s+is\s+the\s+difference\s+between|when\s+should\s+(i|we)\s+(use|prefer)|how\s+should\s+(i|we)\s+(choose|select|blend|structure\s+b[uü]hlmann)|how\s+do\s+hours\s+clauses|what\s+is\s+the\s+formula|explain\s+(the\s+difference|how|why)|why\s+does\s+chain[- ]ladder)\b"
    r")",
    re.IGNORECASE,
)

# Explicit deliverable build / extraction / storyboard request patterns -> ENFORCE_SKILL
EXPLICIT_DELIVERABLE_REGEX = re.compile(
    r"("
    r"\b(make|create|build|prepare|design|draft|turn\s+.*into)\b.*\b(ppt|pptx|powerpoint|slides|slide\s+deck|deck|presentation|storyboard)\b"
    r"|\b(build|create|set\s+up|make\s+a\s+plan\s+to\s+build|turn\s+.*into|convert\s+.*into)\b.*\b(excel|workbook|spreadsheet|calculator|pricing\s+model|pricing\s+sheet|template)\b"
    r"|\b(build|create|develop|make|plan)\b.*\b(interactive\s+(web|browser|pricing)?\s*(app|application|tool|ui|simulator|dashboard)|web\s+(app|application|pricing\s+tool|tool|calculator)|streamlit)\b"
    r"|\b(extract|pull|tabulate|analyze\s+(this|a|our)|read\s+this|review\s+(this|our)|summarize\s+(coverages|deductibles))\b.*\b(slip|slips|policy|wording|binder|contract|tower)\b"
    r"|\b(extract|pull|convert|reconcile|standardize|summarize\s+historical\s+loss|check\s+if\s+our\s+bordereau)\b.*\b(loss\s+run|loss\s+runs|bordereau|bordereaux|claims)\b"
    r"|\b(map|parse|reverse[- ]engineer|trace|visualize|catalog|show\s+(rating\s+factors|how\s+changing)|audit\s+our\s+excel)\b.*\b(rater|relativity|factor)\b"
    r")",
    re.IGNORECASE,
)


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


def dense_cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """Standard L2-normalized dot product in [-1.0, 1.0] for dense embeddings."""
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    na = math.sqrt(sum(a * a for a in vec_a))
    nb = math.sqrt(sum(b * b for b in vec_b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


def calibrate_semantic_cosine(raw_cos: float, floor: float = 0.35, span: float = 0.55) -> float:
    """Maps raw dense cosine similarity using a fixed empirical floor onto [0.0, 0.98].

    Fixed-floor calibration ensures out-of-distribution queries stay below the tau=0.32
    threshold instead of being artificially stretched to 1.0 by per-query min-max scaling.
    """
    return round(max(0.0, min(0.98, (raw_cos - floor) / span)), 3)


def compute_hybrid_fusion(
    lexical_scores: List[Dict[str, object]],
    semantic_cosines: Optional[Dict[str, float]] = None,
    retrieval_mode: str = "hybrid_rrf",
    rrf_k: int = 60,
    w_lex_rrf: float = 0.45,
    w_sem_rrf: float = 0.55,
) -> List[Dict[str, object]]:
    """Combines Track A (lexical) and Track B (semantic embeddings) using RRF + Score Fusion."""
    has_semantic = bool(semantic_cosines)
    enriched: List[Dict[str, object]] = []
    for row in lexical_scores:
        sid = str(row["skill_id"])
        lex_sc = float(row.get("lexical_score", row.get("confidence", 0.0)))  # type: ignore[arg-type]
        raw_cos = float(semantic_cosines[sid]) if (semantic_cosines and sid in semantic_cosines) else None
        sem_sc = calibrate_semantic_cosine(raw_cos) if raw_cos is not None else None
        enriched.append(
            {
                **row,
                "lexical_score": round(lex_sc, 3),
                "raw_semantic_cosine": round(raw_cos, 4) if raw_cos is not None else None,
                "semantic_score": sem_sc,
                "rrf_score": None,
                "confidence": round(lex_sc, 3),
            }
        )

    if has_semantic:
        lex_ranked = sorted(enriched, key=lambda r: float(r["lexical_score"]), reverse=True)  # type: ignore[arg-type]
        sem_ranked = sorted(
            enriched,
            key=lambda r: float(r["semantic_score"]) if r["semantic_score"] is not None else -1.0,  # type: ignore[arg-type]
            reverse=True,
        )
        rank_lex = {str(r["skill_id"]): idx for idx, r in enumerate(lex_ranked, start=1)}
        rank_sem = {str(r["skill_id"]): idx for idx, r in enumerate(sem_ranked, start=1)}

        for r in enriched:
            sid = str(r["skill_id"])
            lex_sc = float(r["lexical_score"])  # type: ignore[arg-type]
            sem_sc = float(r["semantic_score"]) if r["semantic_score"] is not None else 0.0  # type: ignore[arg-type]
            rrf_raw = (w_lex_rrf / (rrf_k + rank_lex[sid])) + (w_sem_rrf / (rrf_k + rank_sem[sid]))
            rrf_norm = round(min(1.0, rrf_raw * (rrf_k + 1.0)), 3)
            r["rrf_score"] = rrf_norm
            if retrieval_mode == "semantic_only":
                r["confidence"] = round(sem_sc, 3)
            elif retrieval_mode == "hybrid_rrf":
                r["confidence"] = round(max(0.0, min(0.98, 0.40 * lex_sc + 0.40 * sem_sc + 0.20 * rrf_norm)), 3)
            else:
                r["confidence"] = round(lex_sc, 3)

    enriched.sort(
        key=lambda r: (
            float(r["confidence"]),  # type: ignore[arg-type]
            float(r["rrf_score"]) if r["rrf_score"] is not None else 0.0,  # type: ignore[arg-type]
            float(r["lexical_score"]),  # type: ignore[arg-type]
        ),
        reverse=True,
    )
    return enriched


def classify_skill_need_locally(
    query: str,
    scored_skills: List[Dict[str, object]],
    routed_sid: str,
    qa_sid: str = "actuarial_domain_qa",
) -> Tuple[str, str, str]:
    """Deterministic $0 Pre-Flight Skill-Need Router.

    Returns (decision, target_skill_id, human_reason) where decision is one of:
      - 'ENFORCE_SKILL'
      - 'REFERENCE_ONLY'
      - 'NO_SKILL_NEEDED'
    """
    q = (query or "").strip()
    builder_candidates = [s for s in scored_skills if s["skill_id"] != qa_sid]
    top_builder = builder_candidates[0]
    top_b_sid = str(top_builder["skill_id"])
    top_b_conf = float(top_builder["confidence"])  # type: ignore[arg-type]

    has_advisory = bool(ADVISORY_OR_UNDERSTAND_REGEX.search(q))
    has_deliverable = bool(EXPLICIT_DELIVERABLE_REGEX.search(q))
    has_builder_anchor = anchor_boost_for_query(q, top_b_sid) > 0.0

    # 1. Advisory / onboarding / sign-off question touching a specific builder domain (e.g. 'rater', 'rating model', 'slip') -> REFERENCE_ONLY
    if has_advisory and not has_deliverable and (has_builder_anchor or top_b_conf >= 0.26):
        return (
            "REFERENCE_ONLY",
            top_b_sid,
            f"Question asks how to understand, review, or govern ({top_b_sid}) rather than build an output file — using P&C domain concepts only and suppressing HTML/Excel/PPT templates.",
        )

    # 2. Pure Q&A or low builder relevance without deliverable ask -> NO_SKILL_NEEDED
    if routed_sid == qa_sid and not has_deliverable:
        return (
            "NO_SKILL_NEEDED",
            qa_sid,
            "Conceptual or methodological P&C actuarial question — answered directly without forcing any deliverable skill template.",
        )

    # 3. Weak topic match with no explicit build/extract request -> NO_SKILL_NEEDED
    if not has_deliverable and top_b_conf < 0.42:
        return (
            "NO_SKILL_NEEDED",
            qa_sid,
            "No specific Excel, PPT, web tool, policy slip, or loss run deliverable requested — answering directly as a P&C Actuary.",
        )

    # 4. Clear deliverable build / storyboard / extraction intent -> ENFORCE_SKILL
    return (
        "ENFORCE_SKILL",
        routed_sid,
        f"Question explicitly requests the governed deliverable covered by {routed_sid}.",
    )


def build_rag_prompts(
    common_prompt: str,
    skills_by_id: Dict[str, Dict[str, object]],
    query: str,
    router_decision: str,
    target_skill_id: str,
    flow_mode: str = "direct_compare",
    selected_option: Optional[str] = None,
) -> Tuple[str, str, str]:
    """Builds (active_route_label, system_instruction, user_prompt) for the Pre-Flight Router decision."""
    qa_skill = skills_by_id["actuarial_domain_qa"]
    sk = skills_by_id.get(target_skill_id, qa_skill)

    if router_decision == "NO_SKILL_NEEDED":
        active_route = "NO_SKILL_NEEDED (DIRECT_DOMAIN_QA)"
        sys_prompt = (
            f"{common_prompt}\n\n"
            f"ROUTER_DECISION: NO_SKILL_NEEDED\n"
            f"ACTIVE_ROUTE: DIRECT_DOMAIN_QA\n\n"
            f"{qa_skill['stage2_markdown']}"
        )
        return active_route, sys_prompt, query

    if router_decision == "REFERENCE_ONLY":
        active_route = f"REFERENCE_ONLY ({sk['skill_id']})"
        sys_prompt = (
            f"{common_prompt}\n\n"
            f"ROUTER_DECISION: REFERENCE_ONLY\n"
            f"REFERENCE_DOMAIN_SKILL: {sk['skill_id']} ({sk['title']})\n\n"
            f"## STRICT REFERENCE-ONLY INSTRUCTIONS (PREVENT TEMPLATE HIJACKING)\n"
            f"1. Answer the actuary's EXACT question directly, practically, and thoroughly in plain P&C actuarial language.\n"
            f"2. Do NOT pause for Stage-1 intake questions and do NOT ask the user to upload files.\n"
            f"3. STRICTLY FORBIDDEN: Do NOT propose building an HTML web app, PowerPoint deck, or multi-tab Excel generator unless the user explicitly asked for one. Use the domain concepts below purely as P&C actuarial subject-matter expertise (e.g., exposure bases, base rates, lookup relativities, ILFs/deductibles, expense loadings, min-premium/collar kinks, reconciliation parity, and hardcoded constant checks).\n\n"
            f"### Domain Reference Context ({sk['title']})\n"
            f"{sk['stage2_markdown']}"
        )
        return active_route, sys_prompt, query

    # ENFORCE_SKILL
    if flow_mode == "two_turn":
        active_route = "ENFORCE_SKILL -> STAGE_1_INTAKE_QA"
        sys_prompt = (
            f"{common_prompt}\n\n"
            f"ROUTER_DECISION: ENFORCE_SKILL\n"
            f"ACTIVE_ROUTE: STAGE_1_INTAKE_QA\n"
            f"MATCHED_SKILL: {sk['skill_id']}\n\n"
            f"{sk['stage1_markdown']}"
        )
        return active_route, sys_prompt, query

    chosen = selected_option or (sk["ui_options"][0] if sk.get("ui_options") else "Recommended P&C Actuarial Defaults")  # type: ignore[index]
    active_route = "ENFORCE_SKILL -> STAGE_2_BUILD"
    sys_prompt = (
        f"{common_prompt}\n\n"
        f"ROUTER_DECISION: ENFORCE_SKILL\n"
        f"ACTIVE_ROUTE: STAGE_2_BUILD (1-Turn Governed Blueprint Mode: Start with a compact 3-4 bullet 'Key Actuarial Scoping Choices Flagged for Sign-Off' box summarizing Stage-1 items with sensible defaults [{chosen}], then immediately deliver the complete, detailed Stage-2 Actuarial Plan/Storyboard/Tables/Formulas/Checks in plain actuarial language—NO Python or HTML code.)\n"
        f"MATCHED_SKILL: {sk['skill_id']}\n\n"
        f"{sk['stage1_markdown']}\n\n"
        f"{sk['stage2_markdown']}"
    )
    return active_route, sys_prompt, query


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
        stage: str = "stage2",
        selected_option: Optional[str] = None,
        log_event: bool = True,
        retrieval_mode: str = "lexical_only",
        semantic_cosines: Optional[Dict[str, float]] = None,
    ) -> Dict[str, object]:
        q_clean = (query or "").strip()
        if not q_clean:
            q_clean = "Extract all claims from a carrier PDF loss run and reconcile the paid and incurred totals in Excel."

        q_vec_b0 = self._query_vec(q_clean, include_bigrams=True, idf_key="idf_block0")
        q_vec_naive = self._query_vec(q_clean, include_bigrams=False, idf_key="idf_naive")

        lexical_rows = []
        naive_scored = []
        for s in self.index["skills"]:
            sid = s["skill_id"]
            pos_c = asymmetric_sim(q_vec_b0, s["pos_vec"])
            neg_c = asymmetric_sim(q_vec_b0, s["neg_vec"])
            boost = anchor_boost_for_query(q_clean, sid)
            lex_conf = round(max(0.0, min(0.98, (pos_c - 0.30 * neg_c) * 0.72 + boost)), 3)

            naive_c = round(max(0.0, min(0.95, asymmetric_sim(q_vec_naive, s["naive_vec"]) * 0.55)), 3)
            lexical_rows.append(
                {
                    "skill_id": sid,
                    "title": s["title"],
                    "lexical_score": lex_conf,
                    "confidence": lex_conf,
                    "naive_score": naive_c,
                }
            )
            naive_scored.append((naive_c, sid, s["title"]))

        scored = compute_hybrid_fusion(
            lexical_scores=lexical_rows,
            semantic_cosines=semantic_cosines,
            retrieval_mode=retrieval_mode,
        )
        naive_scored.sort(reverse=True)

        if semantic_cosines and retrieval_mode == "hybrid_rrf":
            fusion_formula = "0.40 * S_lex + 0.40 * S_sem + 0.20 * RRF_norm(k=60, w_lex=0.45, w_sem=0.55)"
        elif semantic_cosines and retrieval_mode == "semantic_only":
            fusion_formula = "calibrate((raw_cos - 0.35) / 0.55)"
        elif retrieval_mode == "llm_full_catalog":
            fusion_formula = "Full-Catalog Pre-Flight LLM Router (all 7 skills passed; lexical telemetry)"
        else:
            fusion_formula = "AsymmetricContrastiveTFIDF(pos - 0.30 * neg) * 0.72 + AnchorBoost"

        top = scored[0]
        runner_up = scored[1]
        threshold = float(self.index["builder_threshold"])
        qa_sid = str(self.index["qa_fallback_skill_id"])

        triggered_fallback = False
        routed_sid = str(top["skill_id"])
        top_conf = float(top["confidence"])  # type: ignore[arg-type]
        ru_conf = float(runner_up["confidence"])  # type: ignore[arg-type]
        dominates = top_conf >= 0.18 and top_conf >= 1.75 * max(0.01, ru_conf)
        if routed_sid != qa_sid and top_conf < threshold and not dominates:
            routed_sid = qa_sid
            triggered_fallback = True

        # Step 2: Pre-Flight Skill-Need Router Decision
        router_decision, router_skill_id, router_reason = classify_skill_need_locally(
            q_clean, scored, routed_sid, qa_sid=qa_sid
        )

        matched_skill = self.skills_by_id[router_skill_id]
        margin = round(top_conf - ru_conf, 3)
        is_qa = router_decision == "NO_SKILL_NEEDED"

        flow_mode = "two_turn" if (stage == "stage1" and router_decision == "ENFORCE_SKILL") else "direct_compare"
        active_route, sys_prompt, usr_prompt = build_rag_prompts(
            common_prompt=self.index["common_orchestrator_prompt"],
            skills_by_id=self.skills_by_id,
            query=q_clean,
            router_decision=router_decision,
            target_skill_id=router_skill_id,
            flow_mode=flow_mode,
            selected_option=selected_option,
        )

        assembled_prompt = f"{sys_prompt}\n\n## ACTUARY LIVE REQUEST\n{usr_prompt}"
        injected_tok = estimate_bpe_tokens(assembled_prompt)
        common_tok = int(self.index["common_orchestrator_tokens"])
        s1_tok = int(matched_skill["tokens"]["stage1"])
        s2_tok = int(matched_skill["tokens"]["stage2"])
        full_skill_tok = common_tok + s1_tok + s2_tok
        full_lib_tok = int(self.index["full_library_stuffing_tokens"])
        q_tok = estimate_bpe_tokens(q_clean)

        save_vs_single = round(100.0 * (1.0 - (common_tok + s1_tok) / max(1, full_skill_tok)), 1)
        save_vs_library = round(100.0 * (1.0 - injected_tok / max(1, full_lib_tok + q_tok)), 1)

        naive_top_score, naive_top_sid, naive_top_title = naive_scored[0]
        naive_second_score = naive_scored[1][0]
        naive_margin = round(naive_top_score - naive_second_score, 3)

        log_entry = {
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "query": q_clean,
            "retrieval_mode": retrieval_mode,
            "router_decision": router_decision,
            "matched_skill": router_skill_id,
            "top_raw_candidate": top["skill_id"],
            "confidence": top["confidence"],
            "active_route": active_route,
            "injected_tokens": injected_tok,
            "saved_vs_library_pct": save_vs_library,
        }
        if log_event:
            LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
            with LOG_PATH.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(log_entry) + "\n")

        chosen_opt = selected_option or matched_skill["ui_options"][0]
        effective_stage = (
            "qa_direct"
            if router_decision in ("NO_SKILL_NEEDED", "REFERENCE_ONLY")
            else ("stage1" if flow_mode == "two_turn" else "stage2")
        )

        return {
            "query": q_clean,
            "query_tokens": q_tok,
            "routing": {
                "retrieval_mode": retrieval_mode,
                "fusion_formula": fusion_formula,
                "router_decision": router_decision,
                "router_reason": router_reason,
                "routed_skill_id": router_skill_id,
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
                "ungoverned_risks": UNGOVERNED_RISKS_BY_SKILL.get(router_skill_id, []),
                "naive_keyword_router": {
                    "top_skill_id": naive_top_sid,
                    "top_title": naive_top_title,
                    "score": naive_top_score,
                    "margin": naive_margin,
                    "agrees_with_contrastive_rag": naive_top_sid == router_skill_id,
                },
            },
            "method_2_skill_rag": {
                "router_decision": router_decision,
                "router_reason": router_reason,
                "active_route": active_route,
                "effective_stage": effective_stage,
                "intent_summary": matched_skill["intent_summary"],
                "output_artifacts": matched_skill["output_artifacts"],
                "stage1_questions": matched_skill["stage1_questions"],
                "ui_options": matched_skill["ui_options"],
                "selected_option": chosen_opt,
                "system_instruction": sys_prompt,
                "user_prompt": usr_prompt,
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

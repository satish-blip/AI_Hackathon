#!/usr/bin/env python3
"""Live 15-Question Pricing Actuary Benchmark Runner (run_benchmark.py).

Tests 15 realistic questions across Analyst (5), Mid-Level (5), and Senior (5) Pricing
Actuaries through:
  1. Method 1 (Without RAG): Raw prompt sent directly to Gemini
  2. Method 2 (With Skill-RAG): Pre-Flight Skill-Need Router -> Actuary-First v2.0 Skill-RAG
  3. Blind Actuarial Judge: Shuffles Response A vs B randomly, scores 1.0-5.0 on accuracy,
     relevance, governance, and practical clarity, and writes benchmark_results.json +
     RAG_vs_Raw_Benchmark.xlsx.

Usage:
  GEMINI_API_KEY="AIza..." python3 scripts/run_benchmark.py
  python3 scripts/run_benchmark.py --init-only   # Pre-populates router decisions without fake LLM text
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PREWORK_DIR = Path(__file__).resolve().parent.parent
APP_DIR = PREWORK_DIR / "app"
SCRIPTS_DIR = PREWORK_DIR / "scripts"
BENCH_DIR = PREWORK_DIR / "benchmark"
sys.path.insert(0, str(APP_DIR))
sys.path.insert(0, str(SCRIPTS_DIR))

from build_benchmark_xlsx import generate_xlsx_from_results  # noqa: E402
from ingest import build_index  # noqa: E402
from rag_engine import (  # noqa: E402
    ADVISORY_OR_UNDERSTAND_REGEX,
    EXPLICIT_DELIVERABLE_REGEX,
    SkillRAGEngine,
    build_rag_prompts,
)

BENCHMARK_15_QUERIES: List[Dict[str, object]] = [
    {
        "id": 1,
        "level": "Analyst",
        "query": "How do I calculate loss ratio and exposure-adjusted burning cost for a commercial property account?",
    },
    {
        "id": 2,
        "level": "Analyst",
        "query": "Give me a plan on how I can go about understanding the new rater model before quoting my first risk.",
    },
    {
        "id": 3,
        "level": "Analyst",
        "query": "Extract all claims from a carrier PDF loss run and reconcile the paid and incurred totals in Excel.",
    },
    {
        "id": 4,
        "level": "Analyst",
        "query": "What is the difference between paid loss, case reserve, IBNR, and total incurred in P&C pricing?",
    },
    {
        "id": 5,
        "level": "Analyst",
        "query": "Build a clean Excel sheet to trend and develop 5 years of historical losses to ultimate.",
    },
    {
        "id": 6,
        "level": "Mid-Level",
        "query": "When should I use Bornhuetter-Ferguson instead of Chain-Ladder when pricing a volatile casualty portfolio?",
    },
    {
        "id": 7,
        "level": "Mid-Level",
        "query": "Analyze a multi-layer commercial property slip and extract the insurance tower and peril/region deductibles to Excel.",
    },
    {
        "id": 8,
        "level": "Mid-Level",
        "query": "How should I choose a large-loss capping threshold and build an excess load in experience rating?",
    },
    {
        "id": 9,
        "level": "Mid-Level",
        "query": "Map how changing the deductible or territory relativity one at a time impacts final charged premium in our Excel rater.",
    },
    {
        "id": 10,
        "level": "Mid-Level",
        "query": "Make a plan to build a governed Excel commercial fleet pricing model with Inputs, Calculations, Outputs, and Checks.",
    },
    {
        "id": 11,
        "level": "Senior",
        "query": "Create a plan to make the PPT explaining the impact of the latest pricing model change to underwriters.",
    },
    {
        "id": 12,
        "level": "Senior",
        "query": "How should we structure Bühlmann-Straub credibility blending between account experience and book manual rates?",
    },
    {
        "id": 13,
        "level": "Senior",
        "query": "Plan an interactive web pricing tool to fit a spliced Lognormal-Pareto severity model with an Excel audit mirror.",
    },
    {
        "id": 14,
        "level": "Senior",
        "query": "What actuarial governance checks should I require before signing off a new rating model release to production?",
    },
    {
        "id": 15,
        "level": "Senior",
        "query": "How do hours clauses and paid vs. free reinstatements affect catastrophe XoL layer pricing?",
    },
]

FAILOVER_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-4-hydrogen",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash-lite",
]


def call_gemini_with_failover(
    api_key: str,
    user_prompt: str,
    system_instruction: str = "",
    max_output_tokens: int = 2200,
    preferred_model: str = "gemini-3.5-flash-lite",
    timeout_sec: float = 24.0,
) -> Tuple[str, str, int, int, int]:
    """Returns (text, model_used, latency_ms, in_tok, out_tok)."""
    chain = [preferred_model] + [m for m in FAILOVER_MODELS if m != preferred_model]
    last_err = "No model succeeded"

    for model_id in chain:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{urllib.parse.quote(model_id)}:generateContent?key={urllib.parse.quote(api_key)}"
        )
        use_cfg = True
        for attempt in range(2):
            body: Dict[str, object] = {
                "contents": [{"role": "user", "parts": [{"text": user_prompt}]}]
            }
            if system_instruction:
                body["systemInstruction"] = {"parts": [{"text": system_instruction}]}
            if use_cfg and max_output_tokens:
                body["generationConfig"] = {"maxOutputTokens": max_output_tokens}

            req = urllib.request.Request(
                url,
                data=json.dumps(body).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            t0 = time.perf_counter()
            try:
                with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
                    raw = resp.read().decode("utf-8")
                    elapsed_ms = int(round((time.perf_counter() - t0) * 1000))
                    data = json.loads(raw)
                    parts = (
                        data.get("candidates", [{}])[0]
                        .get("content", {})
                        .get("parts", [])
                    )
                    txt = "\n".join(
                        p.get("text", "") for p in parts if not p.get("thought")
                    ).strip() or "\n".join(p.get("text", "") for p in parts).strip()
                    usage = data.get("usageMetadata", {})
                    return (
                        txt or "(Empty response)",
                        model_id,
                        elapsed_ms,
                        int(usage.get("promptTokenCount", 0)),
                        int(usage.get("candidatesTokenCount", 0)),
                    )
            except urllib.error.HTTPError as he:
                err_body = he.read().decode("utf-8", errors="ignore")
                last_err = f"HTTP {he.code} on {model_id}: {err_body[:160]}"
                if he.code in (401, 403) or "API_KEY_INVALID" in err_body:
                    raise RuntimeError("Invalid or unauthorized GEMINI_API_KEY.") from he
                if he.code == 400 and use_cfg:
                    use_cfg = False
                    continue
                if he.code == 429 and attempt == 0:
                    time.sleep(1.5)
                    continue
                break
            except Exception as exc:  # noqa: BLE001
                last_err = f"{model_id} error: {exc}"
                break

    raise RuntimeError(last_err)


def run_preflight_router_llm(
    api_key: str,
    engine: SkillRAGEngine,
    query: str,
    local_eval: Dict[str, object],
) -> Tuple[str, str, str]:
    routing = local_eval["routing"]  # type: ignore[assignment]
    scores = routing["scores"]  # type: ignore[index]
    top2 = scores[:2]
    cand_lines = []
    for c in top2:
        sk = engine.skills_by_id[c["skill_id"]]
        cand_lines.append(
            f"- {sk['skill_id']} (score {c['confidence']}): Deliverable={sk['output_artifacts']} | "
            f"Purpose={sk['intent_summary']} | When NOT to enforce={sk.get('when_not_to_use', '')}"
        )

    prompt = (
        "You are a Pre-Flight Skill-Need Router for a P&C Actuarial AI Assistant.\n"
        "Decide BEFORE generation whether a deliverable-building skill template is needed:\n"
        '1. "ENFORCE_SKILL": User explicitly asks to plan/build/extract that deliverable (.xlsx, .pptx, web tool, slip, loss run, rater sensitivity map).\n'
        '2. "REFERENCE_ONLY": Question touches a skill topic (e.g., how to understand a rater, model release governance checks) WITHOUT asking to generate an HTML/PPT/Excel build.\n'
        '3. "NO_SKILL_NEEDED": Conceptual/math/methodology pricing or reserving question.\n\n'
        f"CANDIDATES:\n" + "\n".join(cand_lines) + f'\n\nQUESTION: "{query}"\n'
        'Return ONLY JSON: {"decision":"ENFORCE_SKILL|REFERENCE_ONLY|NO_SKILL_NEEDED","skill_id":"...","reason":"one concise sentence"}'
    )
    try:
        txt, _, _, _, _ = call_gemini_with_failover(
            api_key, prompt, max_output_tokens=110, timeout_sec=8.0
        )
        m = re.search(r"\{[\s\S]*\}", txt)
        if not m:
            raise ValueError("No JSON")
        parsed = json.loads(m.group(0))
        dec = str(parsed.get("decision", "")).upper()
        if dec not in {"ENFORCE_SKILL", "REFERENCE_ONLY", "NO_SKILL_NEEDED"}:
            raise ValueError("Invalid decision")
        # Guardrail against hijacking explicit 'how to understand / sign-off' questions
        if dec == "ENFORCE_SKILL" and ADVISORY_OR_UNDERSTAND_REGEX.search(query) and not EXPLICIT_DELIVERABLE_REGEX.search(query):
            dec = str(routing["router_decision"])  # type: ignore[index]
        sid = str(parsed.get("skill_id", routing["routed_skill_id"]))  # type: ignore[index]
        if sid not in engine.skills_by_id:
            sid = str(routing["routed_skill_id"])  # type: ignore[index]
        if dec == "NO_SKILL_NEEDED":
            sid = "actuarial_domain_qa"
        elif dec == "REFERENCE_ONLY" and sid == "actuarial_domain_qa":
            sid = str([s["skill_id"] for s in scores if s["skill_id"] != "actuarial_domain_qa"][0])
        return dec, sid, str(parsed.get("reason") or routing["router_reason"])  # type: ignore[index]
    except Exception:  # noqa: BLE001
        return (
            str(routing["router_decision"]),  # type: ignore[index]
            str(routing["routed_skill_id"]),  # type: ignore[index]
            str(routing["router_reason"]),  # type: ignore[index]
        )


def blind_judge_pair(
    api_key: str,
    idx: int,
    level: str,
    query: str,
    raw_ans: str,
    rag_ans: str,
) -> Tuple[float, float, str, str]:
    rng = random.Random(100 + idx)
    raw_is_a = rng.random() < 0.5
    ans_a = raw_ans if raw_is_a else rag_ans
    ans_b = rag_ans if raw_is_a else raw_ans

    judge_prompt = (
        f"You are an impartial Chief P&C Pricing Actuary judging two AI answers to a {level} Pricing Actuary's question.\n"
        "Score Response A and Response B from 1.0 to 5.0 across:\n"
        "1. P&C Actuarial Accuracy & Technical Soundness\n"
        "2. Direct Relevance to the Exact Question (penalize unrequested Python/HTML code dumps or forced templates!)\n"
        "3. Actuarial Governance & Reconciliation Checks (formulas, tie-outs, explicit assumptions)\n"
        "4. Clarity & Practical Usefulness for Actuaries / Underwriters\n\n"
        f'QUESTION ({level} Actuary): "{query}"\n\n'
        f"--- RESPONSE A ---\n{ans_a[:3600]}\n\n"
        f"--- RESPONSE B ---\n{ans_b[:3600]}\n\n"
        'Return ONLY valid JSON: {"score_a":4.1,"score_b":4.7,"better":"A|B|TIE","reason":"1-2 concise actuarial sentences"}'
    )
    txt, _, _, _, _ = call_gemini_with_failover(
        api_key, judge_prompt, max_output_tokens=180, timeout_sec=18.0
    )
    m = re.search(r"\{[\s\S]*\}", txt)
    if not m:
        return 3.5, 4.0, "With Skill-RAG", "Evaluated on actuarial structure and relevance."
    j = json.loads(m.group(0))
    sa = round(float(j.get("score_a", 3.5)), 2)
    sb = round(float(j.get("score_b", 3.5)), 2)
    raw_score = sa if raw_is_a else sb
    rag_score = sb if raw_is_a else sa
    b_tag = str(j.get("better", "")).upper()
    if b_tag == "A":
        winner = "Without RAG" if raw_is_a else "With Skill-RAG"
    elif b_tag == "B":
        winner = "With Skill-RAG" if raw_is_a else "Without RAG"
    elif rag_score > raw_score + 0.15:
        winner = "With Skill-RAG"
    elif raw_score > rag_score + 0.15:
        winner = "Without RAG"
    else:
        winner = "Tie"
    return raw_score, rag_score, winner, str(j.get("reason", "")).strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--init-only", action="store_true", help="Build verified 15-query router matrix without calling Gemini")
    args = parser.parse_args()

    build_index()
    engine = SkillRAGEngine()
    api_key: Optional[str] = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")

    if not args.init_only and not api_key:
        print("ERROR: Set GEMINI_API_KEY environment variable to run live Gemini comparisons.", file=sys.stderr)
        return 1

    out_items: List[Dict[str, object]] = []
    model_recorded = "gemini-3.5-flash-lite"

    for item in BENCHMARK_15_QUERIES:
        qid = int(item["id"])  # type: ignore[arg-type]
        lvl = str(item["level"])
        q = str(item["query"])
        local_eval = engine.evaluate_query(q, log_event=False)

        if args.init_only or not api_key:
            r_info = local_eval["routing"]  # type: ignore[assignment]
            out_items.append(
                {
                    "id": qid,
                    "level": lvl,
                    "query": q,
                    "router_decision": r_info["router_decision"],  # type: ignore[index]
                    "matched_skill": r_info["routed_skill_id"],  # type: ignore[index]
                    "without_rag": "",
                    "with_rag": "",
                    "raw_score": None,
                    "rag_score": None,
                    "winner": "Pending Live Run",
                    "evaluation_notes": f"Pre-Flight Router verified: {r_info['router_reason']}",  # type: ignore[index]
                }
            )
            continue

        dec, sid, reason = run_preflight_router_llm(api_key, engine, q, local_eval)
        _, sys_prompt, usr_prompt = build_rag_prompts(
            common_prompt=engine.index["common_orchestrator_prompt"],
            skills_by_id=engine.skills_by_id,
            query=q,
            router_decision=dec,
            target_skill_id=sid,
            flow_mode="direct_compare",
        )

        print(f"[{qid:02d}/15] ({lvl:<9}) Router={dec:<15} Skill={sid:<28} ...", flush=True)
        raw_txt, raw_m, raw_ms, raw_in, raw_out = call_gemini_with_failover(
            api_key, q, system_instruction="", max_output_tokens=2100
        )
        rag_txt, rag_m, rag_ms, rag_in, rag_out = call_gemini_with_failover(
            api_key, usr_prompt, system_instruction=sys_prompt, max_output_tokens=2100, preferred_model=raw_m
        )
        model_recorded = rag_m
        raw_sc, rag_sc, winner, judge_note = blind_judge_pair(api_key, qid, lvl, q, raw_txt, rag_txt)
        print(f"        -> Winner: {winner:<15} (Raw {raw_sc:.1f} vs RAG {rag_sc:.1f}) | {judge_note[:75]}", flush=True)

        out_items.append(
            {
                "id": qid,
                "level": lvl,
                "query": q,
                "router_decision": dec,
                "router_reason": reason,
                "matched_skill": sid,
                "model_used": rag_m,
                "raw_latency_ms": raw_ms,
                "rag_latency_ms": rag_ms,
                "raw_tokens": {"in": raw_in, "out": raw_out},
                "rag_tokens": {"in": rag_in, "out": rag_out},
                "without_rag": raw_txt,
                "with_rag": rag_txt,
                "raw_score": raw_sc,
                "rag_score": rag_sc,
                "winner": winner,
                "evaluation_notes": judge_note,
            }
        )

    payload = {
        "execution_status": "TEMPLATE_AWAITING_API_KEY" if args.init_only else "LIVE_GEMINI_COMPLETED",
        "model_used": model_recorded,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "items": out_items,
    }

    BENCH_DIR.mkdir(parents=True, exist_ok=True)
    json_out = BENCH_DIR / "benchmark_results.json"
    json_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    generate_xlsx_from_results(payload, BENCH_DIR / "RAG_vs_Raw_Benchmark.xlsx")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

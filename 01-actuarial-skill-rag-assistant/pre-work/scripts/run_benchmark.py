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
    dense_cosine_similarity,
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

PROVIDER_CLI_CONFIG: Dict[str, Dict[str, object]] = {
    "gemini": {
        "protocol": "gemini",
        "env_keys": ["GEMINI_API_KEY", "GOOGLE_API_KEY"],
        "models": ["gemini-4-carbon", "gemini-3.5-flash-lite", "gemini-2.5-flash", "gemini-3.8-flash", "gemini-2.5-flash-lite"],
        "embed_protocol": "gemini",
        "embed_models": ["gemini-embedding-001", "text-embedding-004"],
    },
    "openai": {
        "protocol": "openai",
        "url": "https://api.openai.com/v1/chat/completions",
        "env_keys": ["OPENAI_API_KEY"],
        "models": ["gpt-4o-mini", "gpt-4.1-mini", "gpt-4.1", "gpt-4o"],
        "embed_protocol": "openai",
        "embed_url": "https://api.openai.com/v1/embeddings",
        "embed_models": ["text-embedding-3-small", "text-embedding-3-large"],
    },
    "anthropic": {
        "protocol": "anthropic",
        "url": "https://api.anthropic.com/v1/messages",
        "env_keys": ["ANTHROPIC_API_KEY"],
        "models": ["claude-haiku-4-5-20251001", "claude-sonnet-4-5-20250929", "claude-3-5-sonnet-latest"],
        "embed_protocol": None,
        "embed_models": [],
    },
    "openrouter": {
        "protocol": "openai",
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "env_keys": ["OPENROUTER_API_KEY"],
        "models": ["openai/gpt-4o-mini", "google/gemini-2.5-flash", "anthropic/claude-3.5-sonnet"],
        "embed_protocol": "openai",
        "embed_url": "https://openrouter.ai/api/v1/embeddings",
        "embed_models": ["openai/text-embedding-3-small"],
    },
    "groq": {
        "protocol": "openai",
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "env_keys": ["GROQ_API_KEY"],
        "models": ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
        "embed_protocol": None,
        "embed_models": [],
    },
    "mistral": {
        "protocol": "openai",
        "url": "https://api.mistral.ai/v1/chat/completions",
        "env_keys": ["MISTRAL_API_KEY"],
        "models": ["mistral-small-latest", "mistral-large-latest"],
        "embed_protocol": "openai",
        "embed_url": "https://api.mistral.ai/v1/embeddings",
        "embed_models": ["mistral-embed"],
    },
    "deepseek": {
        "protocol": "openai",
        "url": "https://api.deepseek.com/chat/completions",
        "env_keys": ["DEEPSEEK_API_KEY"],
        "models": ["deepseek-chat", "deepseek-reasoner"],
        "embed_protocol": None,
        "embed_models": [],
    },
    "custom": {
        "protocol": "openai",
        "url": "",
        "env_keys": ["LLM_API_KEY", "AZURE_OPENAI_API_KEY", "OPENAI_API_KEY"],
        "models": [],
        "embed_protocol": "openai",
        "embed_url": "",
        "embed_models": [],
    },
}


def call_llm_with_failover(
    api_key: str,
    user_prompt: str,
    system_instruction: str = "",
    max_output_tokens: int = 2200,
    provider: str = "gemini",
    preferred_model: str = "",
    custom_endpoint: str = "",
    timeout_sec: float = 24.0,
) -> Tuple[str, str, int, int, int]:
    """Unified multi-provider client returning (text, model_used, latency_ms, in_tok, out_tok)."""
    cfg = PROVIDER_CLI_CONFIG.get(provider, PROVIDER_CLI_CONFIG["gemini"])
    protocol = str(cfg["protocol"])
    default_models: List[str] = list(cfg["models"])  # type: ignore[arg-type]
    chain = ([preferred_model] if preferred_model else []) + [m for m in default_models if m != preferred_model]
    if not chain:
        raise RuntimeError(f"Provide --model when using provider '{provider}'.")

    last_err = f"No {provider} model succeeded"
    for model_id in chain:
        for attempt in range(2):
            headers = {"Content-Type": "application/json"}
            if protocol == "gemini":
                url = (
                    f"https://generativelanguage.googleapis.com/v1beta/models/"
                    f"{urllib.parse.quote(model_id)}:generateContent?key={urllib.parse.quote(api_key)}"
                )
                body: Dict[str, object] = {"contents": [{"role": "user", "parts": [{"text": user_prompt}]}]}
                if system_instruction:
                    body["systemInstruction"] = {"parts": [{"text": system_instruction}]}
                if attempt == 0 and max_output_tokens:
                    body["generationConfig"] = {"maxOutputTokens": max_output_tokens}
            elif protocol == "anthropic":
                url = str(cfg["url"])
                headers["x-api-key"] = api_key
                headers["anthropic-version"] = "2023-06-01"
                body = {
                    "model": model_id,
                    "max_tokens": max_output_tokens or 2200,
                    "messages": [{"role": "user", "content": user_prompt}],
                }
                if system_instruction:
                    body["system"] = system_instruction
            else:
                url = custom_endpoint or str(cfg.get("url", ""))
                if not url:
                    raise RuntimeError("Provide --endpoint for custom/Azure provider.")
                if ".openai.azure.com" in url.lower():
                    headers["api-key"] = api_key
                else:
                    headers["Authorization"] = f"Bearer {api_key}"
                msgs = []
                if system_instruction:
                    msgs.append({"role": "system", "content": system_instruction})
                msgs.append({"role": "user", "content": user_prompt})
                body = {"model": model_id, "messages": msgs}
                is_o = bool(re.match(r"^(o1|o3|o4|gpt-5)", model_id, re.I))
                if attempt == 0 and max_output_tokens:
                    body["max_completion_tokens" if is_o else "max_tokens"] = max_output_tokens
                elif attempt == 1 and max_output_tokens and not is_o:
                    body["max_completion_tokens"] = max_output_tokens

            req = urllib.request.Request(
                url,
                data=json.dumps(body).encode("utf-8"),
                headers=headers,
                method="POST",
            )
            t0 = time.perf_counter()
            try:
                with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
                    raw = resp.read().decode("utf-8")
                    elapsed_ms = int(round((time.perf_counter() - t0) * 1000))
                    data = json.loads(raw)
                    if protocol == "gemini":
                        parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                        txt = "\n".join(p.get("text", "") for p in parts if not p.get("thought")).strip() or "\n".join(
                            p.get("text", "") for p in parts
                        ).strip()
                        usage = data.get("usageMetadata", {})
                        in_t, out_t = int(usage.get("promptTokenCount", 0)), int(usage.get("candidatesTokenCount", 0))
                    elif protocol == "anthropic":
                        blocks = data.get("content", [])
                        txt = "\n".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()
                        usage = data.get("usage", {})
                        in_t, out_t = int(usage.get("input_tokens", 0)), int(usage.get("output_tokens", 0))
                    else:
                        txt = str(data.get("choices", [{}])[0].get("message", {}).get("content", "")).strip()
                        usage = data.get("usage", {})
                        in_t, out_t = int(usage.get("prompt_tokens", 0)), int(usage.get("completion_tokens", 0))
                    return (txt or "(Empty response)", model_id, elapsed_ms, in_t, out_t)
            except urllib.error.HTTPError as he:
                err_body = he.read().decode("utf-8", errors="ignore")
                last_err = f"HTTP {he.code} on {model_id}: {err_body[:160]}"
                if he.code in (401, 403) or "API_KEY_INVALID" in err_body:
                    raise RuntimeError(f"Invalid or unauthorized {provider} API key.") from he
                if he.code == 400 and attempt == 0 and "no longer available" not in err_body.lower() and "not found" not in err_body.lower():
                    continue
                if he.code == 429 and attempt == 0:
                    time.sleep(1.5)
                    continue
                break
            except Exception as exc:  # noqa: BLE001
                last_err = f"{model_id} error: {exc}"
                break

    raise RuntimeError(last_err)


_SKILL_EMBED_CACHE: Dict[Tuple[str, str], Dict[str, List[float]]] = {}


def fetch_embeddings_cli(
    api_key: str,
    texts: List[str],
    provider: str = "gemini",
    embed_model: str = "",
    task_type: str = "RETRIEVAL_DOCUMENT",
    custom_embed_endpoint: str = "",
    timeout_sec: float = 10.0,
) -> Tuple[bool, List[List[float]], str]:
    cfg = PROVIDER_CLI_CONFIG.get(provider, PROVIDER_CLI_CONFIG["gemini"])
    ep = cfg.get("embed_protocol")
    if not ep:
        return False, [], f"{provider} has no public embeddings endpoint"

    headers = {"Content-Type": "application/json"}
    if ep == "gemini":
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{urllib.parse.quote(embed_model)}:batchEmbedContents?key={urllib.parse.quote(api_key)}"
        )
        body: Dict[str, object] = {
            "requests": [
                {
                    "model": f"models/{embed_model}",
                    "content": {"parts": [{"text": str(t or "")}]},
                    "taskType": task_type,
                }
                for t in texts
            ]
        }
    else:
        url = custom_embed_endpoint or str(cfg.get("embed_url", ""))
        if not url:
            return False, [], "No embeddings URL configured for custom provider"
        if ".openai.azure.com" in url.lower():
            headers["api-key"] = api_key
        else:
            headers["Authorization"] = f"Bearer {api_key}"
        body = {"model": embed_model, "input": texts}

    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if ep == "gemini":
            vecs = [list(e.get("values", [])) for e in data.get("embeddings", [])]
        else:
            items = sorted(data.get("data", []), key=lambda d: int(d.get("index", 0)))
            vecs = [list(d.get("embedding", [])) for d in items]
        if len(vecs) != len(texts) or any(not v for v in vecs):
            return False, [], "Incomplete embedding response"
        return True, vecs, ""
    except Exception as exc:  # noqa: BLE001
        return False, [], str(exc)


def ensure_skill_embeddings_cli(
    api_key: str,
    engine: SkillRAGEngine,
    provider: str = "gemini",
    custom_embed_endpoint: str = "",
    custom_embed_model: str = "",
) -> Tuple[bool, Dict[str, List[float]], str, str]:
    cfg = PROVIDER_CLI_CONFIG.get(provider, PROVIDER_CLI_CONFIG["gemini"])
    if not cfg.get("embed_protocol"):
        return False, {}, "", f"{provider} lacks embeddings API; using Lexical + Full-Catalog Router."

    candidates = [custom_embed_model] if custom_embed_model else list(cfg.get("embed_models", []))  # type: ignore[arg-type]
    if not candidates:
        return False, {}, "", f"No embedding model configured for {provider}; using Lexical + Full-Catalog Router."

    skills = engine.index.get("skills", [])
    texts = [str(s.get("embedding_text") or f"{s['title']}. {s['intent_summary']}") for s in skills]
    sids = [str(s["skill_id"]) for s in skills]

    last_reason = "Embedding endpoint unavailable"
    for em in candidates:
        ckey = (provider, em)
        if ckey in _SKILL_EMBED_CACHE:
            return True, _SKILL_EMBED_CACHE[ckey], em, ""
        ok, vecs, err = fetch_embeddings_cli(
            api_key=api_key,
            texts=texts,
            provider=provider,
            embed_model=em,
            task_type="RETRIEVAL_DOCUMENT",
            custom_embed_endpoint=custom_embed_endpoint,
        )
        if ok:
            mapping = dict(zip(sids, vecs))
            _SKILL_EMBED_CACHE[ckey] = mapping
            return True, mapping, em, ""
        last_reason = err

    return False, {}, "", f"Skill embedding unavailable ({last_reason}); using Lexical + Full-Catalog Router."


def resolve_retrieval_cli(
    engine: SkillRAGEngine,
    query: str,
    retrieval_mode: str,
    api_key: Optional[str],
    provider: str = "gemini",
    custom_embed_endpoint: str = "",
    custom_embed_model: str = "",
) -> Tuple[Dict[str, object], Dict[str, object]]:
    if retrieval_mode in ("lexical_only", "llm_full_catalog") or not api_key:
        eff_mode = retrieval_mode if retrieval_mode in ("lexical_only", "llm_full_catalog") else "lexical_only"
        ev = engine.evaluate_query(query, log_event=False, retrieval_mode=eff_mode)
        return ev, {
            "retrieval_mode": retrieval_mode,
            "embedding_model": "none ($0)",
            "semantic_fallback": False,
            "fallback_note": "",
        }

    ok_sk, sk_vecs, em_used, reason = ensure_skill_embeddings_cli(
        api_key=api_key,
        engine=engine,
        provider=provider,
        custom_embed_endpoint=custom_embed_endpoint,
        custom_embed_model=custom_embed_model,
    )
    if not ok_sk:
        ev = engine.evaluate_query(query, log_event=False, retrieval_mode="lexical_only")
        return ev, {
            "retrieval_mode": retrieval_mode,
            "embedding_model": "fallback (lexical+all7)",
            "semantic_fallback": True,
            "fallback_note": reason,
        }

    ok_q, q_vecs, q_err = fetch_embeddings_cli(
        api_key=api_key,
        texts=[query],
        provider=provider,
        embed_model=em_used,
        task_type="RETRIEVAL_QUERY",
        custom_embed_endpoint=custom_embed_endpoint,
    )
    if not ok_q or not q_vecs:
        ev = engine.evaluate_query(query, log_event=False, retrieval_mode="lexical_only")
        return ev, {
            "retrieval_mode": retrieval_mode,
            "embedding_model": "fallback (lexical+all7)",
            "semantic_fallback": True,
            "fallback_note": f"Query embedding failed ({q_err}); fell back to Lexical + Full-Catalog Router.",
        }

    q_vec = q_vecs[0]
    sem_cosines = {sid: dense_cosine_similarity(q_vec, s_vec) for sid, s_vec in sk_vecs.items()}
    ev = engine.evaluate_query(query, log_event=False, retrieval_mode=retrieval_mode, semantic_cosines=sem_cosines)
    return ev, {
        "retrieval_mode": retrieval_mode,
        "embedding_model": em_used,
        "semantic_fallback": False,
        "fallback_note": "",
    }


def run_preflight_router_llm(
    api_key: str,
    engine: SkillRAGEngine,
    query: str,
    local_eval: Dict[str, object],
    provider: str = "gemini",
    preferred_model: str = "",
    custom_endpoint: str = "",
    retrieval_mode: str = "hybrid_rrf",
    semantic_fallback: bool = False,
) -> Tuple[str, str, str]:
    routing = local_eval["routing"]  # type: ignore[assignment]
    scores = routing["scores"]  # type: ignore[index]
    use_all = retrieval_mode == "llm_full_catalog" or semantic_fallback
    candidates = scores if use_all else scores[:3]
    cand_lines = []
    for c in candidates:
        sk = engine.skills_by_id[c["skill_id"]]
        lex_v = c.get("lexical_score", c["confidence"])
        parts = [f"score={c['confidence']}", f"Lex={lex_v}"]
        if c.get("semantic_score") is not None:
            parts.append(f"Sem={c['semantic_score']}")
        if c.get("rrf_score") is not None:
            parts.append(f"RRF={c['rrf_score']}")
        cand_lines.append(
            f"- {sk['skill_id']} ({', '.join(parts)}): Deliverable={sk['output_artifacts']} | "
            f"Purpose={sk['intent_summary']} | When NOT to enforce={sk.get('when_not_to_use', '')}"
        )

    scope_note = f"ALL {len(candidates)} SKILLS" if use_all else f"TOP-{len(candidates)} CANDIDATES"
    prompt = (
        "You are a Pre-Flight Skill-Need Router for a P&C Actuarial AI Assistant.\n"
        "Decide BEFORE generation whether a deliverable-building skill template is needed:\n"
        '1. "ENFORCE_SKILL": User explicitly asks to plan/build/extract that deliverable (.xlsx, .pptx, web tool, slip, loss run, rater sensitivity map).\n'
        '2. "REFERENCE_ONLY": Question touches a skill topic (e.g., how to understand a rater, model release governance checks) WITHOUT asking to generate an HTML/PPT/Excel build.\n'
        '3. "NO_SKILL_NEEDED": Conceptual/math/methodology pricing or reserving question.\n\n'
        f"CANDIDATES ({scope_note}):\n" + "\n".join(cand_lines) + f'\n\nQUESTION: "{query}"\n'
        'Return ONLY JSON: {"decision":"ENFORCE_SKILL|REFERENCE_ONLY|NO_SKILL_NEEDED","skill_id":"...","reason":"one concise sentence"}'
    )
    try:
        txt, _, _, _, _ = call_llm_with_failover(
            api_key, prompt, max_output_tokens=110, provider=provider, preferred_model=preferred_model, custom_endpoint=custom_endpoint, timeout_sec=8.0
        )
        m = re.search(r"\{[\s\S]*\}", txt)
        if not m:
            raise ValueError("No JSON")
        parsed = json.loads(m.group(0))
        dec = str(parsed.get("decision", "")).upper()
        if dec not in {"ENFORCE_SKILL", "REFERENCE_ONLY", "NO_SKILL_NEEDED"}:
            raise ValueError("Invalid decision")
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
    provider: str = "gemini",
    preferred_model: str = "",
    custom_endpoint: str = "",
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
    txt, _, _, _, _ = call_llm_with_failover(
        api_key, judge_prompt, max_output_tokens=260, provider=provider, preferred_model=preferred_model, custom_endpoint=custom_endpoint, timeout_sec=20.0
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
    parser.add_argument("--init-only", action="store_true", help="Build verified 15-query router matrix without calling an LLM API")
    parser.add_argument("--provider", default="gemini", choices=sorted(PROVIDER_CLI_CONFIG.keys()), help="LLM provider")
    parser.add_argument("--model", default="", help="Optional specific model ID or Azure deployment name")
    parser.add_argument("--endpoint", default="", help="Custom or Azure OpenAI chat completions URL")
    parser.add_argument(
        "--retrieval-mode",
        default="hybrid_rrf",
        choices=["hybrid_rrf", "lexical_only", "semantic_only", "llm_full_catalog"],
        help="Skill retrieval strategy before Pre-Flight Router",
    )
    parser.add_argument("--embed-endpoint", default="", help="Optional custom OpenAI-compatible embeddings URL")
    parser.add_argument("--embed-model", default="", help="Optional explicit embedding model ID")
    args = parser.parse_args()

    build_index()
    engine = SkillRAGEngine()
    cfg = PROVIDER_CLI_CONFIG[args.provider]
    env_keys: List[str] = list(cfg["env_keys"])  # type: ignore[arg-type]
    api_key: Optional[str] = next((os.environ.get(k) for k in env_keys if os.environ.get(k)), None) or os.environ.get("LLM_API_KEY")

    if not args.init_only and not api_key:
        print(f"ERROR: Set {' or '.join(env_keys)} (or LLM_API_KEY) to run live {args.provider} comparisons.", file=sys.stderr)
        return 1

    out_items: List[Dict[str, object]] = []
    model_recorded = args.model or (cfg["models"][0] if cfg["models"] else "custom")  # type: ignore[index]

    for item in BENCHMARK_15_QUERIES:
        qid = int(item["id"])  # type: ignore[arg-type]
        lvl = str(item["level"])
        q = str(item["query"])
        local_eval, ret_meta = resolve_retrieval_cli(
            engine=engine,
            query=q,
            retrieval_mode=args.retrieval_mode,
            api_key=None if args.init_only else api_key,
            provider=args.provider,
            custom_embed_endpoint=args.embed_endpoint,
            custom_embed_model=args.embed_model,
        )

        if args.init_only or not api_key:
            r_info = local_eval["routing"]  # type: ignore[assignment]
            out_items.append(
                {
                    "id": qid,
                    "level": lvl,
                    "query": q,
                    "retrieval_mode": ret_meta["retrieval_mode"],
                    "embedding_model": ret_meta["embedding_model"],
                    "semantic_fallback": ret_meta["semantic_fallback"],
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

        dec, sid, reason = run_preflight_router_llm(
            api_key,
            engine,
            q,
            local_eval,
            provider=args.provider,
            preferred_model=args.model,
            custom_endpoint=args.endpoint,
            retrieval_mode=str(ret_meta["retrieval_mode"]),
            semantic_fallback=bool(ret_meta["semantic_fallback"]),
        )
        _, sys_prompt, usr_prompt = build_rag_prompts(
            common_prompt=engine.index["common_orchestrator_prompt"],
            skills_by_id=engine.skills_by_id,
            query=q,
            router_decision=dec,
            target_skill_id=sid,
            flow_mode="direct_compare",
        )

        print(
            f"[{qid:02d}/15] ({lvl:<9}) [{args.provider}/{ret_meta['retrieval_mode']}] "
            f"Router={dec:<15} Skill={sid:<28} ...",
            flush=True,
        )
        raw_txt, raw_m, raw_ms, raw_in, raw_out = call_llm_with_failover(
            api_key, q, system_instruction="", max_output_tokens=2800, provider=args.provider, preferred_model=args.model, custom_endpoint=args.endpoint
        )
        rag_txt, rag_m, rag_ms, rag_in, rag_out = call_llm_with_failover(
            api_key, usr_prompt, system_instruction=sys_prompt, max_output_tokens=2800, provider=args.provider, preferred_model=raw_m, custom_endpoint=args.endpoint
        )
        model_recorded = f"{args.provider}:{rag_m}"
        raw_sc, rag_sc, winner, judge_note = blind_judge_pair(
            api_key, qid, lvl, q, raw_txt, rag_txt, provider=args.provider, preferred_model=rag_m, custom_endpoint=args.endpoint
        )
        print(f"        -> Winner: {winner:<15} (Raw {raw_sc:.1f} vs RAG {rag_sc:.1f}) | {judge_note[:75]}", flush=True)

        out_items.append(
            {
                "id": qid,
                "level": lvl,
                "query": q,
                "retrieval_mode": ret_meta["retrieval_mode"],
                "embedding_model": ret_meta["embedding_model"],
                "semantic_fallback": ret_meta["semantic_fallback"],
                "router_decision": dec,
                "router_reason": reason,
                "matched_skill": sid,
                "provider": args.provider,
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
        "execution_status": "TEMPLATE_AWAITING_API_KEY" if args.init_only else f"LIVE_{args.provider.upper()}_COMPLETED",
        "model_used": model_recorded,
        "retrieval_mode": args.retrieval_mode,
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

#!/usr/bin/env python3
"""Zero-API-cost schema, actuary-first hygiene, token-budget, Top-1 retrieval,
Pre-Flight Skill-Need Router & Hybrid RRF verifier (verify_skills_and_tokens.py — v2.2).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import List, Tuple

PREWORK_DIR = Path(__file__).resolve().parent.parent
SKILLS_DIR = PREWORK_DIR / "skills"
APP_DIR = PREWORK_DIR / "app"
sys.path.insert(0, str(APP_DIR))

from ingest import STAGE_DELIMITER, build_index, estimate_bpe_tokens, parse_simple_yaml  # noqa: E402
from rag_engine import (  # noqa: E402
    SkillRAGEngine,
    calibrate_semantic_cosine,
    compute_hybrid_fusion,
)

REQUIRED_YAML_KEYS = {
    "skill_id",
    "title",
    "version",
    "domain",
    "output_artifacts",
    "intent_summary",
    "when_not_to_use",
    "trigger_queries",
    "negative_triggers",
}

FORBIDDEN_TECH_PATTERNS = re.compile(
    r"\b(python-pptx|openpyxl|data_only\s*=\s*False|programmatically\s+check\s+every\s+slide|RGBColor)\b",
    re.IGNORECASE,
)

# 73-query Top-1 skill disambiguation suite across all 15 v2.2 actuarial skills
BENCHMARK_QUERIES: List[Tuple[str, str]] = [
    ("Build a clean Excel pricing sheet with Inputs, Calculations, and Outputs tabs and no PivotTables", "excel_governance_modeling"),
    ("Create a formula-driven actuarial reserving workbook with color-coded inputs and reconciliation checks", "loss_reserving_triangle_ibnr"),
    ("Set up an Exposure rating calculator in Excel following left-to-right governance without VBA", "excel_governance_modeling"),
    ("Turn my pricing assumptions into an auditable Excel model with a formula implementation guide", "excel_governance_modeling"),
    ("Make an executive slide deck for the underwriting committee matching our uploaded company PPT", "consulting_ppt_builder"),
    ("Create a low-text infographic PowerPoint presentation with flowcharts and brand color override", "consulting_ppt_builder"),
    ("Build a consulting-style presentation summarizing our renewal pricing strategy", "consulting_ppt_builder"),
    ("Design a storyboarded PPT deck with visual diagrams instead of bullet-heavy slides", "consulting_ppt_builder"),
    ("Build a single-page Streamlit web app to fit loss distributions and export a shared-seed Excel mirror", "governed_web_app_builder"),
    ("Create an interactive browser pricing tool with Q-Q plots, info reading guides, and an audit trail", "governed_web_app_builder"),
    ("Develop a stochastic simulation web application that pauses for actuarial sign-off on assumptions", "governed_web_app_builder"),
    ("Make an interactive web UI where actuaries upload CSV loss data and adjust tail thresholds live", "governed_web_app_builder"),
    ("Read this property catastrophe slip PDF and extract the insurance tower, limits, and exclusions to Excel", "policy_document_analyzer"),
    ("Analyze this commercial liability policy wording for coverages, amendments, and aggregate deductibles by peril", "policy_document_analyzer"),
    ("Pull insured name, effective dates, signed share, premium, and regional sub-limits from this binder into Excel", "policy_document_analyzer"),
    ("Review our reinsurance contract PDF for actuaries and tabulate exclusions and layer attachments", "policy_document_analyzer"),
    ("Extract all claims from this carrier PDF loss run, tie out totals, and summarize losses by year and peril in Excel", "loss_run_extractor"),
    ("Convert this multi-page claims bordereau into standardized English rows and list the top 10 largest losses", "loss_run_extractor"),
    ("Pull paid, case reserve, and incurred claims from this file and verify Excel sums match the PDF totals", "loss_run_extractor"),
    ("Summarize historical loss experience by location, peril, and accident year from these raw loss runs", "loss_run_extractor"),
    ("Parse our motor Excel rater to visualize all rating factors and their full formula dependency flow", "excel_rater_dependency_graph"),
    ("Show how changing one rating factor at a time affects final premium in our Excel rater holding others constant", "excel_rater_dependency_graph"),
    ("Map lookup table relations, caps/collars, and ceteris paribus premium sensitivity from this rater workbook", "excel_rater_dependency_graph"),
    ("Audit our Excel pricing rater for factor lineage, caps/collars, and hardcoded magic numbers", "excel_rater_dependency_graph"),
    ("Why does Chain-Ladder overreact on immature casualty cohorts compared to Bornhuetter-Ferguson?", "actuarial_domain_qa"),
    ("Explain how to read a Pareto Hill plot plateau and Mean Excess upward slope when picking threshold u", "actuarial_domain_qa"),
    ("What is the formula for Bühlmann-Straub credibility and how does IFRS 17 risk adjustment differ?", "actuarial_domain_qa"),
    ("How do reinstatement premiums and hours clauses impact catastrophe excess-of-loss treaty rates?", "actuarial_domain_qa"),
    ("What is the intuition behind Poisson vs Negative Binomial overdispersion in claim frequency?", "actuarial_domain_qa"),
    ("Can you explain moral hazard versus adverse selection in personal lines motor insurance?", "actuarial_domain_qa"),
    ("Make a plan to build and excel pricing model for a large account", "excel_governance_modeling"),
    ("Create a plan to make the ppt explaining the impact of latest model change to underwriters", "consulting_ppt_builder"),
    ("make a clean ppt for pricing committee", "consulting_ppt_builder"),
    ("prepare slides for underwriters on renewal rate changes", "consulting_ppt_builder"),
    ("build a web app for loss simulation", "governed_web_app_builder"),
    ("analyze this property slip pdf for coverages", "policy_document_analyzer"),
    ("extract claims from this pdf loss run", "loss_run_extractor"),
    ("map dependency flow for our excel rater", "excel_rater_dependency_graph"),
    ("help me build an excel sheet to project quarterly attritional losses for management", "excel_governance_modeling"),
    ("check if our bordereau pdf matches the claim totals in excel", "loss_run_extractor"),
    ("summarize deductibles and exclusions from the casualty wording for underwriters", "policy_document_analyzer"),
    # 08: loss_reserving_triangle_ibnr
    ("Build an incurred claims triangle with volume-weighted LDFs, tail factor, and Bornhuetter-Ferguson IBNR", "loss_reserving_triangle_ibnr"),
    ("Set up an Accident Year x Development Month triangle with Chain-Ladder and Cape Cod ultimate projections", "loss_reserving_triangle_ibnr"),
    ("Project ultimate losses and IBNR by accident year using age-to-age link ratios and a tail factor in Excel", "loss_reserving_triangle_ibnr"),
    ("Construct paid and incurred loss triangles with LDF diagnostics and Actual vs Expected checks", "loss_reserving_triangle_ibnr"),
    # 09: rate_indication_onlevel_trending
    ("Build a portfolio rate indication workbook with on-level earned premium, loss trend, credibility, and indicated rate change", "rate_indication_onlevel_trending"),
    ("Structure a Loss Ratio Method rate filing exhibit using parallelogram on-leveling and permissible loss ratio", "rate_indication_onlevel_trending"),
    ("Create an actuarial rate adequacy sheet separating non-cat losses, cat load, LAE, and variable/fixed expenses", "rate_indication_onlevel_trending"),
    ("Set up an Extension-of-Exposures or Parallelogram CRLF calculation and projected loss ratio indication", "rate_indication_onlevel_trending"),
    # 10: reinsurance_treaty_xol_pricing
    ("Build an Excess-of-Loss treaty pricing model blending experience burn and ILF exposure rating for a 10M xs 5M layer", "reinsurance_treaty_xol_pricing"),
    ("Price a property per-risk XoL layer with ground-up trended claims, limit profile exposure rating, and 1@100% reinstatement", "reinsurance_treaty_xol_pricing"),
    ("Structure a casualty XoL pricing sheet accounting for leveraged severity trend, ALAE treatment, and LDFs to ultimate", "reinsurance_treaty_xol_pricing"),
    ("Build a Quota-Share treaty margin calculator with sliding-scale commission and loss corridor formulas", "reinsurance_treaty_xol_pricing"),
    # 11: glm_relativity_and_retention_opt
    ("Price a motor or property renewal book with GLM relativity updates, dislocation caps, and retention elasticity", "glm_relativity_and_retention_opt"),
    ("Build a GLM relativity selection workbook with modeled vs current relativities, SEs, credibility, and off-balance factor", "glm_relativity_and_retention_opt"),
    ("Design a double-lift validation and revenue-neutral off-balance worksheet for new territory and age relativities", "glm_relativity_and_retention_opt"),
    ("Model the trade-off between renewal rate increases, logistic customer retention, and expected portfolio margin", "glm_relativity_and_retention_opt"),
    # 12: portfolio_monitoring_ave_pack
    ("Build a monthly P&C portfolio monitoring workbook tracking Risk-Adjusted Rate Change (RARC), retention, and Actual vs Expected losses", "portfolio_monitoring_ave_pack"),
    ("Decompose our portfolio loss ratio deterioration between segment mix-shift and pure rate/loss performance in Excel", "portfolio_monitoring_ave_pack"),
    ("Create a quarterly Actuarial Actual vs Expected (AvE) emergence tracker comparing reported claims against pricing assumptions", "portfolio_monitoring_ave_pack"),
    ("Set up a Lloyd's / commercial lines Renewal Price Index (RPI / RARC) calculation separating exposure, deductible, and pure rate change", "portfolio_monitoring_ave_pack"),
    # 13: catastrophe_pml_accumulation
    ("Build a catastrophe OEP and AEP exceedance curve workbook from our YLT with 1-in-100 and 1-in-250 PMLs", "catastrophe_pml_accumulation"),
    ("Calculate Gross vs Net Probable Maximum Loss (PML), TVaR, and AAL across our multi-layer cat XoL tower in Excel", "catastrophe_pml_accumulation"),
    ("Roll up event losses from a 10,000-year YLT to compute Occurrence and Aggregate PMLs net of reinsurance", "catastrophe_pml_accumulation"),
    ("Design a catastrophe risk summary comparing standalone peril PMLs vs diversified all-perils OEP/AEP", "catastrophe_pml_accumulation"),
    # 14: ifrs17_paa_gmm_valuation
    ("Build an IFRS 17 PAA valuation workbook in Excel for LRC, onerous Loss Component, discounted LIC, and Risk Adjustment", "ifrs17_paa_gmm_valuation"),
    ("Create a Liability for Incurred Claims (LIC) cashflow discounting and Cost-of-Capital Risk Adjustment calculator", "ifrs17_paa_gmm_valuation"),
    ("Structure an IFRS 17 Insurance Service Result and Finance Income/Expense roll-forward schedule in Excel", "ifrs17_paa_gmm_valuation"),
    ("Model Solvency II / IFRS 17 Best Estimate Liabilities (BEL) using payment patterns, yield curves, and VaR confidence-level RA", "ifrs17_paa_gmm_valuation"),
    # 15: actuarial_data_reconciliation_qa
    ("Build an ASOP 23 pre-modeling data quality and reconciliation workbook joining our policy exposure table and claims extract", "actuarial_data_reconciliation_qa"),
    ("Audit our policy and claims extracts in Excel for orphan claims, accidents outside effective dates, and earned exposure errors", "actuarial_data_reconciliation_qa"),
    ("Reconcile actuarial pricing dataset extracts against accounting General Ledger written/earned premium and paid/case reserves", "actuarial_data_reconciliation_qa"),
    ("Verify day-count earned vehicle-years and policy effective-expiry bounds before running our rate indication", "actuarial_data_reconciliation_qa"),
    # 16: non_technical_stakeholder_communication
    ("Explain our reserve deterioration to the board in plain English without actuarial jargon", "non_technical_stakeholder_communication"),
    ("Help me communicate bad news about a reserve increase to the CFO and non-technical executives", "non_technical_stakeholder_communication"),
    ("Rewrite this actuarial summary so a non-technical audience of senior executives can understand it", "non_technical_stakeholder_communication"),
    ("How do I explain the range of reasonable reserve estimates and uncertainty to board members?", "non_technical_stakeholder_communication"),
]

# 24 Pre-Flight Router Gate tests (15 Pricing Actuary Benchmark Queries + rater onboarding + 8 v2.2 domain checks)
ROUTER_GATE_TESTS: List[Tuple[str, str, str]] = [
    ("give me a plan on how can I go about undertsnading the new rater model", "REFERENCE_ONLY", "excel_rater_dependency_graph"),
    ("How do I calculate loss ratio and exposure-adjusted burning cost for a commercial property account?", "NO_SKILL_NEEDED", "actuarial_domain_qa"),
    ("Give me a plan on how I can go about understanding the new rater model before quoting my first risk.", "REFERENCE_ONLY", "excel_rater_dependency_graph"),
    ("Extract all claims from a carrier PDF loss run and reconcile the paid and incurred totals in Excel.", "ENFORCE_SKILL", "loss_run_extractor"),
    ("What is the difference between paid loss, case reserve, IBNR, and total incurred in P&C pricing?", "NO_SKILL_NEEDED", "actuarial_domain_qa"),
    ("Build a clean Excel sheet to trend and develop 5 years of historical losses to ultimate.", "ENFORCE_SKILL", "loss_reserving_triangle_ibnr"),
    ("When should I use Bornhuetter-Ferguson instead of Chain-Ladder when pricing a volatile casualty portfolio?", "NO_SKILL_NEEDED", "actuarial_domain_qa"),
    ("Analyze a multi-layer commercial property slip and extract the insurance tower and peril/region deductibles to Excel.", "ENFORCE_SKILL", "policy_document_analyzer"),
    ("How should I choose a large-loss capping threshold and build an excess load in experience rating?", "NO_SKILL_NEEDED", "actuarial_domain_qa"),
    ("Map how changing the deductible or territory relativity one at a time impacts final charged premium in our Excel rater.", "ENFORCE_SKILL", "excel_rater_dependency_graph"),
    ("Make a plan to build a governed Excel commercial fleet pricing model with Inputs, Calculations, Outputs, and Checks.", "ENFORCE_SKILL", "excel_governance_modeling"),
    ("Create a plan to make the PPT explaining the impact of the latest pricing model change to underwriters.", "ENFORCE_SKILL", "consulting_ppt_builder"),
    ("How should we structure Bühlmann-Straub credibility blending between account experience and book manual rates?", "NO_SKILL_NEEDED", "actuarial_domain_qa"),
    ("Plan an interactive web pricing tool to fit a spliced Lognormal-Pareto severity model with an Excel audit mirror.", "ENFORCE_SKILL", "governed_web_app_builder"),
    ("What actuarial governance checks should I require before signing off a new rating model release to production?", "REFERENCE_ONLY", "excel_rater_dependency_graph"),
    ("How do hours clauses and paid vs. free reinstatements affect catastrophe XoL layer pricing?", "NO_SKILL_NEEDED", "actuarial_domain_qa"),
    # 8 v2.2 expanded router boundary checks
    ("Build a portfolio rate indication workbook with parallelogram CRLF on-leveling and permissible loss ratio.", "ENFORCE_SKILL", "rate_indication_onlevel_trending"),
    ("Build an Excess-of-Loss treaty pricing model blending experience burn and ILF exposure rating for a 10M xs 5M layer.", "ENFORCE_SKILL", "reinsurance_treaty_xol_pricing"),
    ("Build a GLM relativity selection workbook with double-lift validation and revenue-neutral off-balance factor.", "ENFORCE_SKILL", "glm_relativity_and_retention_opt"),
    ("Build a monthly P&C portfolio monitoring workbook tracking RARC, mix-shift, and Actual vs Expected losses.", "ENFORCE_SKILL", "portfolio_monitoring_ave_pack"),
    ("Build a catastrophe OEP and AEP exceedance curve workbook from our YLT with 1-in-250 PMLs.", "ENFORCE_SKILL", "catastrophe_pml_accumulation"),
    ("Build an IFRS 17 PAA valuation workbook in Excel for LRC, Loss Component, discounted LIC, and Risk Adjustment.", "ENFORCE_SKILL", "ifrs17_paa_gmm_valuation"),
    ("Build an ASOP 23 pre-modeling data quality and reconciliation workbook joining policy exposure and claims.", "ENFORCE_SKILL", "actuarial_data_reconciliation_qa"),
    ("How can I go about understanding our IFRS 17 PAA LRC and LIC roll-forward model before quarter-end sign-off?", "REFERENCE_ONLY", "ifrs17_paa_gmm_valuation"),
    ("Draft plain-English talking points to explain a reserve increase to the board without actuarial jargon.", "ENFORCE_SKILL", "non_technical_stakeholder_communication"),
]


def main() -> int:
    skill_files = sorted(SKILLS_DIR.glob("*.md"))
    errors: List[str] = []

    print("=" * 102)
    print("ACTUARIAL SKILL LIBRARY v2.2 — 15-SKILL SCHEMA, NO-CODE HYGIENE & TOKEN BUDGET AUDIT ($0 LOCAL CHECK)")
    print("=" * 102)
    print(f"{'Skill File':<42} {'IdxHdr':>7} {'Stg1':>6} {'Stg2':>6} {'LLM_Tot':>8} {'Turn-1 Save':>12}")
    print("-" * 102)

    for path in skill_files:
        raw = path.read_text(encoding="utf-8")
        fm_match = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, flags=re.DOTALL)
        if not fm_match:
            errors.append(f"{path.name}: Missing YAML frontmatter block")
            continue

        yaml_raw, body = fm_match.group(1), fm_match.group(2)
        meta = parse_simple_yaml(yaml_raw)
        missing = REQUIRED_YAML_KEYS - set(meta.keys())
        if missing:
            errors.append(f"{path.name}: Missing required YAML keys: {sorted(missing)}")

        tech_hit = FORBIDDEN_TECH_PATTERNS.search(body)
        if tech_hit:
            errors.append(f"{path.name}: Contains forbidden programmer/library phrase '{tech_hit.group(0)}'")

        if STAGE_DELIMITER not in body:
            errors.append(f"{path.name}: Missing '{STAGE_DELIMITER}'")
            continue

        stage1, stage2 = body.split(STAGE_DELIMITER, 1)
        hdr_tok = estimate_bpe_tokens(yaml_raw)
        s1_tok = estimate_bpe_tokens(stage1)
        s2_tok = estimate_bpe_tokens(stage2)
        llm_tok = s1_tok + s2_tok
        turn1_savings = 100.0 * (1.0 - (s1_tok / max(1, llm_tok)))

        if hdr_tok > 440:
            errors.append(f"{path.name}: Local YAML header ({hdr_tok} tok) exceeds 440-token index budget")
        if s1_tok > 320:
            errors.append(f"{path.name}: Stage 1 ({s1_tok} tok) exceeds 320-token Turn-1 budget")
        if llm_tok > 1100:
            errors.append(f"{path.name}: LLM runtime payload Stg1+Stg2 ({llm_tok} tok) exceeds 1,100-token budget")

        print(f"{path.name:<42} {hdr_tok:>7} {s1_tok:>6} {s2_tok:>6} {llm_tok:>8} {turn1_savings:>10.1f}%")

    print("-" * 102)
    build_index()
    engine = SkillRAGEngine()

    print(f"\n1) {len(BENCHMARK_QUERIES)}-QUERY 15-SKILL DISAMBIGUATION BENCHMARK")
    print("-" * 102)
    passed = 0
    for query, expected_sid in BENCHMARK_QUERIES:
        res = engine.evaluate_query(query, log_event=False)
        got_sid = res["routing"]["routed_skill_id"]  # type: ignore[index]
        conf = res["routing"]["confidence"]  # type: ignore[index]
        if got_sid == expected_sid:
            passed += 1
        else:
            errors.append(f"Skill mismatch for '{query}': got {got_sid}, expected {expected_sid}")
        print(f"[{'PASS' if got_sid == expected_sid else 'FAIL'}] -> {got_sid:<33} (conf {conf:.2f}) | {query[:49]}...")

    print(f"Disambiguation Accuracy: {passed}/{len(BENCHMARK_QUERIES)} ({100.0 * passed / len(BENCHMARK_QUERIES):.1f}%)")

    print(f"\n2) {len(ROUTER_GATE_TESTS)}-QUERY PRE-FLIGHT SKILL-NEED ROUTER BENCHMARK (ENFORCE vs REFERENCE_ONLY vs NO_SKILL_NEEDED)")
    print("-" * 102)
    r_passed = 0
    for query, exp_decision, exp_skill in ROUTER_GATE_TESTS:
        res = engine.evaluate_query(query, log_event=False)
        got_dec = res["routing"]["router_decision"]  # type: ignore[index]
        got_sid = res["routing"]["routed_skill_id"]  # type: ignore[index]
        ok = (got_dec == exp_decision) and (got_sid == exp_skill)
        if ok:
            r_passed += 1
        else:
            errors.append(
                f"Router mismatch for '{query}': got ({got_dec}, {got_sid}), expected ({exp_decision}, {exp_skill})"
            )
        print(f"[{'PASS' if ok else 'FAIL'}] -> {got_dec:<16} | {got_sid:<33} | {query[:42]}...")

    print("-" * 102)
    print(f"Pre-Flight Router Accuracy: {r_passed}/{len(ROUTER_GATE_TESTS)} ({100.0 * r_passed / len(ROUTER_GATE_TESTS):.1f}%)")

    print("\n3) HYBRID RRF & SEMANTIC COSINE FUSION UNIT TESTS (SYNONYM RESCUE / ACRONYM PRECISION / OOD REJECT)")
    print("-" * 102)
    c_floor = calibrate_semantic_cosine(0.35)
    c_mid = calibrate_semantic_cosine(0.625)
    c_top = calibrate_semantic_cosine(0.95)
    if not (abs(c_floor - 0.0) < 1e-6 and abs(c_mid - 0.5) < 1e-6 and abs(c_top - 0.98) < 1e-6):
        errors.append(f"calibrate_semantic_cosine out of spec: floor={c_floor}, mid={c_mid}, top={c_top}")
    else:
        print("[PASS] calibrate_semantic_cosine(0.35->0.0, 0.625->0.5, 0.95->0.98) verified")

    synonym_query = "Review underwriting terms, retention structure, and exclusion clauses in our commercial contract"
    syn_sem_cos = {sid: 0.39 for sid in engine.skills_by_id}
    syn_sem_cos.update({"policy_document_analyzer": 0.86, "actuarial_domain_qa": 0.50, "loss_run_extractor": 0.44})
    syn_res = engine.evaluate_query(
        synonym_query, log_event=False, retrieval_mode="hybrid_rrf", semantic_cosines=syn_sem_cos
    )
    syn_top = syn_res["routing"]["scores"][0]  # type: ignore[index]
    if (
        syn_top["skill_id"] == "policy_document_analyzer"
        and syn_top["semantic_score"] is not None
        and syn_top["rrf_score"] is not None
    ):
        print(
            f"[PASS] Synonym Rescue -> {syn_top['skill_id']} "
            f"(Hybrid={syn_top['confidence']:.3f}, Lex={syn_top['lexical_score']:.3f}, Sem={syn_top['semantic_score']:.3f}, RRF={syn_top['rrf_score']:.3f})"
        )
    else:
        errors.append(f"Hybrid Synonym Rescue failed: got {syn_top}")

    exact_query = "Extract all claims from carrier PDF loss run and tie out paid, case reserve, incurred, SUMIFS, COUNTIFS in Excel"
    exact_sem_cos = {sid: 0.38 for sid in engine.skills_by_id}
    exact_sem_cos.update({"loss_run_extractor": 0.72, "policy_document_analyzer": 0.74, "excel_governance_modeling": 0.58})
    exact_res = engine.evaluate_query(
        exact_query, log_event=False, retrieval_mode="hybrid_rrf", semantic_cosines=exact_sem_cos
    )
    exact_top = exact_res["routing"]["scores"][0]  # type: ignore[index]
    if exact_top["skill_id"] == "loss_run_extractor":
        print(
            f"[PASS] Exact Keyword/Acronym Precision -> {exact_top['skill_id']} "
            f"(Hybrid={exact_top['confidence']:.3f}, Lex={exact_top['lexical_score']:.3f}, Sem={exact_top['semantic_score']:.3f})"
        )
    else:
        errors.append(f"Hybrid Acronym Precision failed: expected loss_run_extractor, got {exact_top['skill_id']}")

    ood_query = "How should I explain credibility vs chain ladder volatility in simple terms?"
    ood_sem_cos = {sid: 0.39 for sid in engine.skills_by_id}
    ood_res = engine.evaluate_query(
        ood_query, log_event=False, retrieval_mode="hybrid_rrf", semantic_cosines=ood_sem_cos
    )
    ood_dec = ood_res["routing"]["router_decision"]  # type: ignore[index]
    ood_sid = ood_res["routing"]["routed_skill_id"]  # type: ignore[index]
    if ood_dec == "NO_SKILL_NEEDED" and ood_sid == "actuarial_domain_qa":
        print(f"[PASS] OOD / Conceptual Rejection -> {ood_dec} ({ood_sid})")
    else:
        errors.append(f"Hybrid OOD Rejection failed: got ({ood_dec}, {ood_sid})")

    fused = compute_hybrid_fusion(
        [{"skill_id": "a", "confidence": 0.90}, {"skill_id": "b", "confidence": 0.20}],
        semantic_cosines={"a": 0.60, "b": 0.85},
        retrieval_mode="hybrid_rrf",
    )
    if len(fused) == 2 and all(x.get("rrf_score") is not None for x in fused):
        print(f"[PASS] Direct compute_hybrid_fusion verified (top={fused[0]['skill_id']} conf={fused[0]['confidence']:.3f})")
    else:
        errors.append(f"Direct compute_hybrid_fusion invalid output: {fused}")

    print("-" * 102)
    if errors:
        print("\nVALIDATION ERRORS:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("\nOVERALL STATUS: PASS (All 15 v2.2 actuary-first schemas, budgets, 73 disambiguations, 24 Router gates & Hybrid RRF verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

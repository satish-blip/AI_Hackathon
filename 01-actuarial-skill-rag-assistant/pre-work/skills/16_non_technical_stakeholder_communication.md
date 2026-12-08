---
skill_id: non_technical_stakeholder_communication
title: Plain-English Actuarial Communication for Non-Technical Audiences
version: "2.3"
owner: "TBD"
last_peer_review: "TBD"
sources: ["CAS Communication Skills for Actuaries (2023)", "ASOP 41"]
domain: Actuarial Communication to Boards, Executives & Non-Technical Stakeholders
output_artifacts: ["stakeholder_briefing_note.md", "talking_points.md"]
intent_summary: >
  Turn technical actuarial findings (reserves, rate needs, ranges, bad news) into a short,
  jargon-free message for boards, executives, and underwriters: headline first, key messages, analogy, and Q&A.
when_not_to_use: >
  Not for slide decks/waterfalls (use consulting_ppt_builder), technical Q&A for actuaries,
  or calculation workbooks. Use REFERENCE_ONLY for general public-speaking advice.
trigger_queries:
  - "Explain our reserve deterioration to the board in plain English without actuarial jargon"
  - "Help me communicate bad news about a reserve increase to the CFO and non-technical executives"
  - "Rewrite this actuarial summary so a non-technical audience can understand it"
  - "How do I explain the range of reasonable reserve estimates and uncertainty to board members?"
  - "Draft talking points to explain the indicated rate increase to non-actuarial senior management"
  - "Translate IBNR and link-ratio findings into simple language for marketing and claims leaders"
negative_triggers:
  - "Create a plan to make the PPT explaining the impact of the latest model change to underwriters"
  - "When should I use Bornhuetter-Ferguson instead of Chain-Ladder for a volatile casualty portfolio?"
  - "Build an incurred claims triangle with volume-weighted LDFs and IBNR in Excel"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Before drafting, confirm 4 brief choices (with recommended defaults):
1. **Audience & What They Care About:** Board, CEO/CFO, Underwriting/Claims leaders, Brokers, or Regulator-facing executives; their background (finance, marketing, legal) and main concern (earnings, capital, rating agency, growth).
2. **Message Type (Choose 1):**
   - **`[1] Results Update`:** Routine findings, no major surprise.
   - **`[2] Bad News / Adverse Change (Recommended if earnings hit)`:** Reserve strengthening, missed plan, rate inadequacy.
   - **`[3] Decision Request`:** Approval of a rate change, reserve booking point, reinsurance purchase.
3. **Core Facts:** Headline figure (e.g., `+$12M` reserve, `+8.5%` rate need), central estimate & range, main drivers, and the decision needed.
4. **Format & Time:** Briefing note (default `<= 400` words), spoken talking points (`3–5 min`), or email summary.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a **Plain-English Stakeholder Briefing** (no code, no slide build). Principle: *information is giving out; communication is getting through* (CAS, *Communication Skills for Actuaries*, 2023).

### 1. Headline First (Bottom Line Up Front)
- Open with one sentence stating the conclusion and its business impact, never a build-up through data and methods. E.g., *"We fell short of plan by 10%, mainly from higher Workers Comp claim costs and more Auto accidents."*

### 2. Three Key Messages Maximum
- Package findings into `<= 3` "newspaper headline" messages, each with one plain-language *why* sentence. If many lines are weak, say so as one message ("problems are broad-based").

### 3. Jargon Translation Table
| Technical term | Plain-English replacement |
| :--- | :--- |
| Selected link ratios / LDFs | How claim costs have grown over time in the past |
| IBNR | Claims that have happened but we haven't been told about yet, or aren't fully costed |
| Loss ratio | Cents of every premium dollar paid out in claims |
| Rate indication | The price change needed to cover expected costs and profit target |
- Use only audience-friendly metrics in visuals: loss ratio, claim frequency, claim severity, actual vs. expected over time. No triangles, no factor tables.

### 4. Required Range & Impact Arithmetic (Spot-Check)
- **Range statement:** central estimate $C$ with low/high $[L, H]$; state $C$ confidently first, then the range.
- **Booking trade-off:** booking at $L$ instead of $C$ lowers this year's hit by $C-L$ but risks a further hit of up to $H-L$ next year (credibility risk with rating agencies/investors).
- **After-tax earnings effect:** $\Delta \text{Earnings} = -\Delta \text{Reserve} \times (1 - t)$, where $t$ is the applicable corporate tax rate (example at 21%: `$12M` × `(1 − 21%)` = `−$9.5M`).
- **Analogy for uncertainty:** "Our best estimate is like a team winning 8 games; 6 to 10 is a reasonable range; fewer or more is possible but unlikely." Tailor to the audience's interests; explain *why* uncertain (e.g., payments 30–40 years out).

### 5. Bad-News & Challenge Protocol
1. State conclusions objectively and consistently; no contradicting "it might reverse next year" hope scenarios.
2. Then explain range and booking options; then next steps (monitoring, data review, exiting lines, reinsurance) without implying more analysis alone fixes the problem.
3. **Anticipated Questions:** list `3–5` likely challenges (especially from people with vested interests) with short answers and supporting peer/market/claims evidence.
4. If a concern can't be answered on the spot, don't change the conclusion; commit to follow up by a date. Stay calm, keep to key messages, act with integrity.

### 6. PASS/FAIL Self-Review
- `PASS` only if: headline in first sentence; `<= 3` key messages; zero untranslated jargon; range explained with cause + analogy; decision/ask is explicit; fits word/time budget. Suggest a dry run with a non-actuary colleague to catch hidden jargon.

---
skill_id: consulting_ppt_builder
title: Executive & Underwriter Actuarial Presentation Planner
version: "2.3"
owner: "TBD"
last_peer_review: "TBD"
sources: ["Minto Pyramid Principle", "ASOP 41"]
domain: Executive Actuarial Communication, Underwriter & Committee Decks
output_artifacts: [".pptx", "slide_storyboard_plan.md"]
intent_summary: >
  Plan and structure concise, visual, executive-grade PowerPoint presentations for
  underwriters, pricing committees, boards, and brokers—using Pyramid Principle storylines,
  action titles, reconciled rate-change waterfalls, and brand-aligned slide hygiene.
when_not_to_use: >
  Do NOT enforce when the user asks a pure technical pricing question or monthly KPI table
  calculation without requesting slides, a presentation, a deck, or executive storyboards.
trigger_queries:
  - "Create a plan to make the PPT explaining the impact of the latest model change to underwriters"
  - "Create an executive PowerPoint deck for pricing committee or board review"
  - "Build a consulting-style presentation with flowcharts and visuals instead of heavy text"
  - "Prepare slides for underwriters on renewal rate changes and portfolio impact"
  - "Make an executive slide deck for the underwriting committee matching our uploaded company PPT"
  - "Design a storyboarded PPT deck with visual diagrams instead of bullet-heavy slides"
negative_triggers:
  - "Build a formula-driven Excel actuarial workbook with Inputs, Calculations, and Outputs"
  - "Build a single-page interactive web pricing tool with diagnostic plots"
  - "Audit formula lineage and one-way factor sensitivity inside an Excel rater"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Before drafting the full deck, confirm 4 brief communication choices (with recommended defaults):
1. **Audience & Decision Goal:** Primary audience (Frontline Underwriters, Pricing Committee, Executive Board, or Brokers), decision/sign-off needed, and slide count (default `6–8` slides).
2. **Slide Detail & Visual Balance (Choose 1):**
   - **`[1] Visual-First / Executive`:** Diagrams, waterfalls, and big KPI callouts (`<= 25` words/slide).
   - **`[2] Balanced Story & Chart (Recommended)`:** Visual chart/flowchart + 2–3 crisp takeaways (`35–55` words/slide).
   - **`[3] Detailed Committee Pack`:** Annotated exhibits + structured segment tables (`60–85` words/slide; zero prose walls).
3. **Headline Actuarial Figures:** Key rate change `%`, segment dislocation bands, sample quote walks, and effective date.
4. **Corporate Brand Palette:** Standard clean white consulting theme or specific corporate template/accent colors.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver an **Actuarial Presentation Plan & Slide-by-Slide Storyboard** in clear commercial language (**NEVER output Python scripts or programmatic slide-check code unless explicitly asked for code**):

### 1. Executive Narrative Arc (Pyramid Principle)
1. **Governing Headline (What Changed, Net `%` Impact & Effective Date)** -> 2. **Drivers of Change (Reconciled Waterfall Bridge)** -> 3. **Segment Winners/Losers & Real Policy Quote Walks** -> 4. **Underwriting Guardrails, Referral Triggers & Rollout Plan**.

### 2. Slide-by-Slide Storyboard Table
Provide a structured table for every slide with:
- **`Slide # & Section`** | **`Action Title (Complete Takeaway Sentence — never vague labels like 'Model Impact')`** | **`Visual / Diagram Layout`** (*Rate-Change Waterfall*, *2×2 Segment Heatmap*, *Sample Risk Quote Walk*, *Referral Decision Tree*, *Rollout Timeline*) | **`Key Copy & KPI Callouts`** (matching word budget) | **`Underwriter / Broker Takeaway`**.

### 3. Required Rate-Change Waterfall & Dislocation Math
Whenever presenting a model, rate, or renewal impact bridge, ensure waterfall bars **reconcile to `0.0%` plug** using sequential multiplicative-to-additive attribution:
- Let multiplicative steps be $M_1$ (Base/Trend), $M_2$ (Relativity Re-leveling), $M_3$ (Deductible/ILF Update), $M_4$ (Off-Balance), and $M_5$ (Cap/Collar Clipping), with total ratio $R_{\text{tot}} = \prod_{k=1}^5 M_k$:

$$
\text{Step } k \text{ Waterfall Bar} = \left(\prod_{j=1}^{k} M_j\right) - \left(\prod_{j=1}^{k-1} M_j\right), \qquad \sum_{k=1}^5 \text{Step } k \text{ Bar} = R_{\text{tot}} - 1
$$

  *(Sequential cumulative product eliminates unallocated cross-interaction plugs so bars add up identically to Headline Rate Change `%`.)*
- **Segment Dislocation Summary Metrics:** Report `GWP Share %`, `Technical Rate Change %`, `Capped Charged Rate Change %`, and `% Policies > +15% Increase` (broker retention watch-list).

### 4. Actuarial Communication Hygiene & Closing Justification
- Translate statistical jargon (*GLM log-link $\beta$*, *Pareto $\alpha$*) into commercial meaning (*hazard relativity*, *large-loss load*, *deductible credit*, *referral band*).
- Footnote experience period, credibility standard, and excluded segments; close with a 3-bullet justification of storyline order, chart selection, and appendix backup exhibits.

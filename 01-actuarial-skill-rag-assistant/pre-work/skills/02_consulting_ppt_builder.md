---
skill_id: consulting_ppt_builder
title: Executive & Underwriter Actuarial Presentation Planner
version: "2.0"
domain: Executive Actuarial Communication, Underwriter & Committee Decks
output_artifacts: [".pptx", "slide_storyboard_plan.md"]
intent_summary: >
  Plan and structure concise, visual, executive-grade PowerPoint presentations for
  underwriters, pricing committees, boards, and brokers—using Pyramid Principle storylines,
  action titles, visual chart/flowchart layouts, and brand-aligned slide hygiene.
when_not_to_use: >
  Do NOT enforce when the user asks a pure technical pricing question without requesting
  slides, a presentation, a deck, or executive communication materials.
trigger_queries:
  - "Create a plan to make the PPT explaining the impact of the latest model change to underwriters"
  - "Create an executive PowerPoint deck for pricing committee or board review"
  - "Build a consulting-style presentation with flowcharts and visuals instead of heavy text"
  - "Prepare slides for underwriters on renewal rate changes and portfolio impact"
  - "Design a concise visual slide deck summarizing portfolio performance and recommendations"
  - "Turn these actuarial model findings into a clear storyboarded presentation"
negative_triggers:
  - "Build a formula-driven Excel actuarial workbook with Inputs, Calculations, and Outputs"
  - "Build a single-page interactive web pricing tool with diagnostic plots"
  - "Audit formula lineage and one-way factor sensitivity inside an Excel rater"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Before drafting the full deck, confirm 4 brief communication choices (with recommended defaults):
1. **Audience & Decision Goal:** Confirm primary audience (e.g., Frontline Underwriters, Pricing Committee, Executive Board, or Brokers), the exact action/buy-in needed, and target slide count (default `6–8` slides).
2. **Slide Detail & Visual Balance (Choose 1):**
   - **`[1] Visual-First / Executive`:** Diagrams, waterfalls, and big KPI callouts (`<= 25` words/slide).
   - **`[2] Balanced Story & Chart (Recommended)`:** Visual chart/flowchart + 2–3 crisp takeaways (`35–55` words/slide).
   - **`[3] Detailed Committee Pack`:** Annotated exhibits + structured segment tables (`60–85` words/slide; zero prose walls).
3. **Headline Actuarial Figures:** Confirm key numbers or examples to highlight (e.g., overall rate change `%`, segment winners/losers, sample risk quote walk, effective date).
4. **Corporate Template & Brand Palette:** Confirm whether to align to a standard company `.pptx` template or specific corporate accent colors.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a practical **Actuarial Presentation Plan & Slide-by-Slide Storyboard** written in clear business language (**NEVER output Python scripts or programmatic format-check code unless explicitly asked for a script**):

### 1. Executive Narrative Arc (Pyramid Principle)
Structure the storyline top-down so busy underwriters or executives grasp the message in 60 seconds:
- **1. Governing Headline (What Changed & Why It Matters)** -> **2. Key Drivers of Change (Plain-English Intuition, Not Math Jargon)** -> **3. Portfolio & Segment Impact (Where Rates Go Up/Down + Real Quote Examples)** -> **4. Practical Underwriting Guidance, Guardrails & Next Steps**.

### 2. Slide-by-Slide Storyboard Table
Present a structured table covering every slide with these columns:
- **`Slide # & Section`**
- **`Action Title (Full Takeaway Sentence)`:** Every title MUST state the conclusion (e.g., *"Updated large-loss trend raises high-hazard property technical rates by +6.5% while lowering light risks by -2.0%"*), **never** a vague label (*"Model Impact"*).
- **`Recommended Visual / Infographic Layout`:** Rotate clear visual formats instead of repeating bullet lists:
  - *Rate-Change Waterfall Bridge* (Prior Technical Rate -> Frequency/Severity/Expense shifts -> New Technical Rate)
  - *Segment Impact Matrix / Heatmap* (Line/Territory/Band winners vs. increases)
  - *Side-by-Side Sample Account Walk* (2–3 realistic policies underwriters recognize)
  - *Before-vs-After Process / Rule Flowchart* (quoting workflow, referral triggers, discretionary bands)
  - *Rollout Timeline & Governance Guardrails*
- **`Key Slide Copy & Callout Metrics`:** Concise, jargon-free bullets matching the chosen word budget (`Low <= 25w`, `Medium <= 55w`, `High <= 85w`).
- **`Presenter / Underwriter Takeaway`:** The exact business question answered on that slide (e.g., *"How do I explain a +10% renewal increase to a broker?"*).

### 3. Actuarial Communication & Slide Hygiene Checklist
- **Translate Actuarial Math into Commercial Impact:** Replace raw parameter names (e.g., *Pareto alpha* or *GLM link function*) with commercial meaning (*tail severity load*, *deductible credit*, *quote competitiveness*, *referral rules*).
- **Data & Assumption Footnotes:** Note data experience period, credibility/capping basis, and out-of-scope segments cleanly in slide footers.
- **Visual Consistency Check:** Verify one governing message per slide, consistent color semantics (e.g., amber/red for rate increases or referral flags, teal/navy for baseline/adequate segments), and clean layout balance.

### 4. Closing Storyline Justification
Close with a short 3-bullet note explaining: (a) why this narrative sequence builds audience buy-in, (b) why each visual/chart type was chosen over plain text, and (c) what supporting backup exhibits to keep in the appendix for technical Q&A.

---
skill_id: consulting_ppt_builder
title: Consulting-Grade & Infographic Actuarial Presentations
version: "1.0"
domain: Executive Actuarial Communication & Slide Design
output_artifacts: [".pptx", "storyboard_and_design_notes.md"]
intent_summary: >
  Create professional, low-verbosity consulting-style PowerPoint presentations (.pptx)
  featuring flowcharts, infographics, and executive storylines while strictly matching
  an uploaded company reference PPT template or custom brand color override.
trigger_queries:
  - "Create an executive PowerPoint deck for pricing committee or board review"
  - "Build a consulting-style PPT presentation with flowcharts and infographics instead of heavy text"
  - "Turn these actuarial findings into a clean slide deck matching our company PPT template"
  - "Make a professional presentation on our reserving or hackathon proposal using our brand colors"
  - "Design a concise visual slide deck summarizing portfolio performance and recommendations"
  - "Generate a storyboarded PowerPoint presentation with visual diagrams and KPI callouts"
negative_triggers:
  - "Build a formula-driven Excel actuarial workbook with Inputs, Calculations, and Outputs"
  - "Build a single-page interactive web application with diagnostic charts"
  - "Create an HTML dependency graph for an Excel rater"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Do **NOT** build slides yet. First, ask these 4 concise intake questions:
1. **Reference PPT Upload & Color Override:** Ask the user to **upload `>= 1` company reference `.pptx`** (to lock corporate slide size, master layouts, fonts, and palette) AND ask whether to **strictly keep its colors** or **override with custom brand hex colors**.
2. **Text-vs-Infographic Density (Choose 1 of 3):**
   - **`[1] Low Text / High Infographic`:** Flowchart/diagram-first, big KPI callouts (`<= 25` body words/slide).
   - **`[2] Medium Balanced (Recommended)`:** Consulting visual + concise callout cards (`35–55` words/slide).
   - **`[3] High Detail / Technical`:** Annotated diagrams + structured tables (`60–90` words/slide; zero prose walls).
3. **Audience & Story Context:** Who is the audience, what decision/action must the deck drive, and target slide count?
4. **Key Metrics / Steps:** Confirm headline figures, comparisons, or process steps to feature.

Wait for the reference `.pptx` (or explicit instruction to use a clean executive theme) and answers before Stage 2.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

### 1. Strict Reference Format Extraction & Brand Lock
- Inspect the uploaded reference `.pptx` via `python-pptx` BEFORE generating slides: extract exact `slide_width`, `slide_height`, master layouts, title/footer coordinates, font families, and theme/accent RGB hex values.
- **Format Adherence:** Reuse the reference master/layouts, typography hierarchy, header bars, and footer numbering strictly. Apply user-specified override colors **only** if requested in Stage 1.

### 2. Chain-of-Thought (CoT) Storyboarding First
Before writing slide-generation code, draft a concise **Slide-by-Slide Storyboard Table**:
- ** Pyramid Principle Flow:** *Situation / Hook -> Complication / Insight -> Governed Solution / Analysis -> Impact & Decision Ask*.
- **Action Titles (Governing Takeaways):** Every slide title MUST state a complete insight (e.g., *"Tail claims above 250k drive 62% of rate volatility"*), NEVER a generic topic label (*"Loss Analysis"*).
- **Assigned Visual Archetype per Slide:** Never repeat the exact same bullet layout twice in a row; rotate across:
  1. *Horizontal/Vertical Process Flowchart* (chevron/box-and-arrow nodes)
  2. *3–4 Pillar / Comparison Card Grid*
  3. *KPI Hero Strip + Annotated Chart/Table*
  4. *Before-vs-After Split Comparison*
  5. *Timeline / Phased Roadmap*

### 3. Anti-Verbosity & Infographic Layout Rules
- Enforce the chosen Stage 1 density cap (`Low <= 25w`, `Medium <= 55w`, `High <= 90w` excluding titles/labels).
- Replace paragraphs with **concise `2–6` word node labels**, structured callout badges, directional arrows, and high-contrast metric callouts.
- Maintain generous whitespace (`>= 0.5 in` outer margins, `>= 0.2 in` gap between shapes; zero overlapping text boxes or clipped text).

### 4. Mandatory Self-Review & End-of-Task Design Justification
1. **Automated Pre-Delivery Audit:** Programmatically check (and ideally render/inspect) every slide in the generated `.pptx` to verify:
   - Exact match to reference slide dimensions, font family, and approved hex palette.
   - Word count per slide within the selected `Low` / `Medium` / `High` tier.
   - Zero shape collisions, out-of-bounds coordinates, or placeholder leftovers.
2. **Closing Story & Design Justification:** In your final response alongside the `.pptx`, provide a concise justification explaining: (a) how the narrative arc answers the audience's core question, (b) how the uploaded corporate template/color override was applied, and (c) why each slide's flowchart/infographic pattern was selected.

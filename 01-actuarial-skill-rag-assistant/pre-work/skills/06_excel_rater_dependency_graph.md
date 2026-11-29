---
skill_id: excel_rater_dependency_graph
title: Excel Rater Dependency Graph & Ceteris Paribus Sensitivity Mapper
version: "1.0"
domain: Actuarial Rater Reverse-Engineering, Formula Lineage & Sensitivity Visualization
output_artifacts: ["rater_dependency_explorer.html", "rater_lineage_audit.xlsx"]
intent_summary: >
  Reverse-engineer an existing Excel-based actuarial rater (.xlsx) to map rating factors,
  factor relationships, the full end-to-end calculation dependency graph, and one-at-a-time
  (ceteris paribus) marginal impacts of each rating factor on final premium.
trigger_queries:
  - "Map the formula dependency graph across our Excel actuarial rater"
  - "Show rating factors, their relations, and how changing one factor affects final premium"
  - "Visualize base rates, lookup tables, relativities, and premium lineage from this rater spreadsheet"
  - "Audit our Excel pricing rater for factor dependencies, caps/collars, and one-way premium sensitivity"
  - "Build an interactive dependency diagram for our motor or property Excel rater"
  - "Trace how each rating input impacts final charged premium holding all other factors constant"
negative_triggers:
  - "Build a brand-new Excel calculation model from scratch"
  - "Extract policy wordings, exclusions, and limits from a PDF slip"
  - "Extract claim rows from a historical loss run PDF"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Inspect the uploaded Excel rater workbook headers/sheet names (or request the `.xlsx` rater upload) and ask 2–3 concise scoping questions before building the explorer:
1. **Target Premium Cell(s):** Confirm which sheet and output cell(s) represent **Final Charged / Technical Premium** (presenting candidate output cells detected in the workbook if already uploaded).
2. **Category View Focus (Always Present These Options):**
   - **`[1] Factors Inventory`:** Catalog of exposures, base rates, relativities, deductibles/limits, caps/collars, and loadings.
   - **`[2] Factor Relations`:** Lookup lineage (`VLOOKUP`/`XLOOKUP`/`INDEX-MATCH`) between inputs, rating tables, and sub-premiums.
   - **`[3] Full Dependency Graph`:** End-to-end interactive DAG from raw inputs to final premium + audit anomalies.
   - **`[4] One-Way (Ceteris Paribus) Premium Impact`:** How changing one single factor affects final premium with **zero change to any other input**.
   - **`[5] All Four Categories (Recommended Interactive Explorer)`**
3. **Perturbation Range:** Confirm standard sensitivity sweep for numeric inputs (e.g., `-20% to +20%`) and discrete levels for categorical table lookups.

Wait for confirmation before Stage 2.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Parse the rater `.xlsx` safely via Python (`openpyxl` with `data_only=False` for formulas + `data_only=True` / deterministic formula evaluator—**never execute VBA macros**) and generate a **self-contained interactive HTML explorer** (plus an optional `.xlsx` lineage register):

### 1. Four Mandatory Interactive Views in the HTML Explorer
1. **Tab 1 — `Factors` (Structured Rating Factor Inventory):**
   - Classify every upstream input & parameter node by actuarial role: `Exposure Base`, `Base Rate`, `Multiplicative Relativity`, `Deductible / Limit Factor`, `Additive Fee / Loading`, `Cap / Collar / Min Premium`.
   - Show sheet/cell address, named range, baseline value, data type, and allowed domain.
2. **Tab 2 — `Factor Relations` (Table & Step Lineage):**
   - Map exactly how each input connects to rating lookup tables (`VLOOKUP`, `XLOOKUP`, `INDEX/MATCH`, `IF` tiers) and intermediate rating steps (*Base Premium -> Technical Premium -> Capped Renewal Premium -> Final Charged Premium*).
3. **Tab 3 — `Full Graph` (End-to-End Interactive DAG):**
   - Interactive zoom/filter/click node-link diagram color-coded by node role (`Input`, `Rating Table`, `Intermediate Calc`, `Cap/Rule`, `Final Premium`).
   - Clicking any node highlights its **complete upstream ancestors** and **downstream path to Final Premium**, showing the exact Excel formula and evaluated baseline value.
   - **Rater Governance Audit Badges:** Flag (a) hardcoded "magic numbers" embedded inside formulas, (b) orphan/unused rating tables, and (c) circular references or volatile functions (`INDIRECT`, `OFFSET`).
4. **Tab 4 — `Ceteris Paribus Premium Impact` (One-at-a-Time Marginal Sensitivity):**
   - Hold **every other input strictly constant at baseline** while sweeping **one factor `X_i` at a time** across its numeric range or discrete lookup levels:
     $$\Delta \text{Premium}(x_i) = f(x_i, \mathbf{x}_{-i}^{\text{base}}) - f(x_i^{\text{base}}, \mathbf{x}_{-i}^{\text{base}})$$
   - Render a **Tornado / Elasticity Ranking** plus per-factor response curves clearly classifying behavior:
     - *Pure Multiplicative Pass-Through* (10% factor shift -> exact 10% premium shift)
     - *Dampened / Additive Shift* (diluted by fixed fees or additive expenses)
     - *Kinked / Clipped Regime* (flatlined by Minimum Premium, Rate-Change Cap/Collar, or Deductible/Limit boundary).

### 2. Self-Review & Parity Verification
- Verify that the formula evaluator's baseline Final Premium matches the Excel workbook's cached baseline value (`ABS(Diff) < 1e-6`), and surface a top-right `ⓘ` reading guide on each visual tab explaining how actuaries interpret the graph and *ceteris paribus* kinks.

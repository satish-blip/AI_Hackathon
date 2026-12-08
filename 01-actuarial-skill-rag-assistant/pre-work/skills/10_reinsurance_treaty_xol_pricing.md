---
skill_id: reinsurance_treaty_xol_pricing
title: Reinsurance Excess-of-Loss (XoL) & Quota-Share Treaty Pricing
version: "2.3"
owner: "TBD"
last_peer_review: "TBD"
sources: ["Clark (Basics of Reinsurance Pricing)", "Swiss Re Exposure Rating"]
domain: Reinsurance XoL Experience + Exposure Pricing & Treaties
output_artifacts: ["treaty_xol_pricing.xlsx", "reinsurance_pricing_sheet.md"]
intent_summary: >
  Price P&C Excess-of-Loss (XoL) layers and Quota-Share treaties in Excel—combining
  ground-up trended burn, ILF/Riebesell exposure rating, credibility, reinstatements, and sliding commissions.
when_not_to_use: >
  Not for slip wording extraction without layer pricing (use policy_document_analyzer)
  or conceptual hours-clause/reinstatement Q&A (use actuarial_domain_qa).
trigger_queries:
  - "Build an Excess-of-Loss treaty pricing model blending experience burn and ILF exposure rating for a 10M xs 5M layer"
  - "Price a property per-risk XoL layer with ground-up trended claims, limit profile exposure rating, and 1@100% reinstatement"
  - "Create a reinsurance layer pricing workbook with Rate-on-Line, AAD, aggregate limit, and reinstatement adjustments"
  - "Structure a casualty XoL pricing sheet accounting for leveraged severity trend, ALAE treatment, and LDFs to ultimate"
  - "Build a Quota-Share treaty margin calculator with sliding-scale commission and loss corridor formulas"
  - "Set up an XoL burn + exposure rating Excel workbook across multiple attachment layers"
negative_triggers:
  - "How do hours clauses and paid vs. free reinstatements affect catastrophe XoL layer pricing?"
  - "Read this property catastrophe slip PDF and extract the insurance tower and exclusions"
  - "Extract raw claim rows from a carrier PDF loss run"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Confirm 4 concise treaty pricing choices before laying out the model (with market-standard defaults):
1. **Treaty Structure & Layer:** Per-Risk XoL (`Limit xs Attachment`, `AAD`, Aggregate Cap) vs. Cat XoL vs. Quota-Share (`Sliding-Scale Commission` / `Loss Corridor`).
2. **ALAE Treatment in Layer:** **Pro-Rata in Addition** to limit [Casualty Common] vs. **Included Within Limit & Retention** [Clash/Umbrella] vs. Indemnity-Only.
3. **Experience vs. Exposure Blend:** Historical large-loss listing + On-Level Subject Premium (`Experience Burn`), Subject Limit/TIV Profile + ILF/Riebesell curve (`Exposure Rating`), and credibility rule.
4. **Reinstatement & Loading Terms:** Number & price of reinstatements (e.g., `1 @ 100%` pro-rata as to amount, `Free` `1 @ 0%`), brokerage, expense, and target RoE / risk load (e.g., Kreps SD/variance load).

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a governed **Reinsurance Treaty Pricing Blueprint** with tab architecture, exact XoL experience/exposure/reinstatement formulas, worked check, and `PASS/FAIL` reconciliations (no Python/VBA code unless requested):

### 1. Five-Tab Reinsurance Pricing Architecture
1. **`01_Treaty_Terms_&_Subject_EPI`:** Layer $(L \text{ xs } A)$, `AAD`, Aggregate Limit, ALAE basis, Reinstatements, Historical Subject Premium $\to$ **On-Level Subject EPI**.
2. **`02_Experience_Burn`:** Individual large claims (`>= 50%` of $A$), ground-up trend factor, ALAE allocation, historical layer loss, Excess LDF to ultimate, and **Experience Pure Burn `%`**.
3. **`03_Exposure_Rating`:** Subject premium by Policy Limit / Insured Value band, underlying deductible $d$, ILF / Riebesell / Swiss Re MBBEFD curve lookup, and **Exposure Pure Burn `%`**.
4. **`04_Layer_Pricing_&_ROL`:** Credibility blend, paid/free reinstatement adjustment, risk/volatility load, gross **Technical Premium & Rate-on-Line (`ROL`)** (or Quota-Share Sliding Commission table).
5. **`05_Control_Checks`:** Layer bounds `0 <= Layer_Loss <= L`, `Exposure Factor` monotonicity, and `Aggregate Exhaustion = L * (1 + K_reinst)`.

### 2. Required Reinsurance Pricing & Statistical Formulas
- **Leveraged Ground-Up Claim Trend & ALAE Allocation (always trend ground-up before applying the layer):**

$$
X_{i}^{\text{trend}} = X_{i}^{\text{GU}} \cdot (1 + \tau)^{t_i}, \qquad Y_i^{\text{ind}} = \min(L, \max(0, X_i^{\text{trend}} - A))
$$

  Trending from the ground up captures leveraged excess inflation when fixed attachment $A$ pushes more loss into the layer.

  - *ALAE Included in Limit:* $Y_i = \min(L, \max(0, X_i^{\text{trend}} + \text{ALAE}_i^{\text{trend}} - A))$.
  - *ALAE Pro-Rata in Addition:* $Y_i = Y_i^{\text{ind}} \cdot \left(1 + \frac{\text{ALAE}_i^{\text{trend}}}{X_i^{\text{trend}}}\right)$.
  - **Experience Burn Cost (`% of Subject EPI`):** $\text{Burn}_{\text{exp}} = \frac{\sum_y (\sum_{i \in y} Y_i) \cdot \text{CDF}_{y}^{\text{xs}}}{\sum_y \text{OL\_Subject\_EPI}_y}$.
- **ILF Exposure Rating Across Policy Limit Profile ($P_b$ at Policy Limit $M_b$ above Underlying $d_b$):**

$$
\text{Layer Exposure Factor}_b = \frac{\text{ILF}(\min(d_b + M_b, A + L)) - \text{ILF}(\min(d_b + M_b, A))}{\text{ILF}(d_b + M_b) - \text{ILF}(d_b)}, \qquad E[\text{Loss}_{\text{exp}}] = \sum_b P_b \cdot \text{ELR}_b \cdot \text{Layer Exposure Factor}_b
$$

  *(Riebesell ILF option: $\text{ILF}(x) = (x / B)^{\log_2(1 + z)}$ where $z$ is the doubling charge.)*
- **Paid Reinstatement Adjustment (`1` or multiple reinstatements at factor $c$, Pure Loss ROL $r_0 = E[\text{Layer Loss}] / L$):**

$$
\text{Gross Pure ROL (before loading)} = \frac{r_0}{1 + c \cdot r_0} \quad (\text{1 unlimited/single-reinst approx with } E[\text{Reinst Prem}] = c \cdot r_0 \cdot P_{\text{layer}}), \qquad \text{Tech ROL} = \frac{r_0 + \lambda \cdot \text{SD}(Y/L)}{(1 - e_{\text{brok}}) \cdot (1 + c \cdot r_0)}
$$

- **Quota-Share Sliding-Scale Commission (when applicable):** $C_{\text{slide}}(\text{LR}) = \text{clip}(C_{\max} - s \cdot \max(0, \text{LR} - \text{LR}_{\min}), C_{\min}, C_{\max})$.

### 3. Mandatory Worked Spot-Check & Reconciliation Controls
- Show a **2-line numerical check**: e.g., `$6.5M` claim trended $15\%$ $\to$ `$7.475M` into `5M xs 5M` $\implies$ Layer Loss = `$2.475M` (`+65.0%` leveraged increase vs. `$1.5M` un-trended); plus pure `ROL = 8.0%` with `1 @ 100%` paid reinstatement ($c=1.0$) reducing base `ROL` by $1 / 1.08 = 0.9259$.
- Verify `Layer_Loss <= Layer_Limit` on every claim row and `Exposure_Factor in [0%, 100%]` on every profile band.

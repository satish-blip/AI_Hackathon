---
skill_id: catastrophe_pml_accumulation
title: Nat Cat OEP/AEP Curve, PML Roll-Up & Net Retention Workbook
version: "2.3"
owner: "TBD"
last_peer_review: "TBD"
sources: ["Grossi & Kunreuther", "ASOP 38"]
domain: P&C Nat Cat ELT/YLT Exceedance Curves & Gross-to-Net PML
output_artifacts: ["cat_pml_rollup.xlsx", "cat_accumulation_summary.md"]
intent_summary: >
  Structure P&C Nat Cat ELT/YLT roll-ups into OEP/AEP exceedance curves, AAL, 1-in-100/250
  VaR and TVaR PMLs, and Gross-to-Net catastrophe reinsurance retention exhibits.
when_not_to_use: >
  Not for reading clauses from a property slip PDF (use policy_document_analyzer) or
  conceptual hours-clause Q&A (use actuarial_domain_qa).
trigger_queries:
  - "Build a catastrophe OEP and AEP exceedance curve workbook from our YLT with 1-in-100 and 1-in-250 PMLs"
  - "Calculate Gross vs Net Probable Maximum Loss (PML), TVaR, and AAL across our multi-layer cat XoL tower in Excel"
  - "Structure a Nat Cat accumulation roll-up table by peril and CRESTA/zone with Poisson ELT / YLT checks"
  - "Create an actuarial cat budget and tail capital allocation sheet using AAL and 1-in-200 TVaR"
  - "Roll up event losses from a 10,000-year YLT to compute Occurrence and Aggregate PMLs net of reinsurance"
  - "Design a catastrophe risk summary comparing standalone peril PMLs vs diversified all-perils OEP/AEP"
negative_triggers:
  - "Read this property catastrophe slip PDF and extract the insurance tower, limits, and exclusions to Excel"
  - "How do hours clauses and paid vs. free reinstatements affect catastrophe XoL layer pricing?"
  - "Extract raw claim rows from a historical carrier PDF loss run"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Confirm 4 concise catastrophe modeling conventions before building the workbook (with market defaults):
1. **Input Loss Table Format:** **Year Loss Table (`YLT`, e.g., `10,000` simulated years)** [Preferred for exact Net-of-Agg/Reinstatement math] vs. **Event Loss Table (`ELT`: Event ID, Rate $\lambda_e$, Mean $\mu_e$, $\sigma_{\text{ind}}$, $\sigma_{\text{corr}}$, Max Exposure)**.
2. **Financial Perspective:** `Ground-Up` vs. **`Gross of Reinsurance (Net of Policy Deductibles/Limits)`** vs. **`Net Pre-Tax (After Fac, Per-Risk, Cat XoL & Reinstatement Premiums)`** [Recommended: Show Gross, Ceded & Net side-by-side].
3. **Return Periods & Metrics:** Standard return periods (`1-in-10`, `25`, `50`, `100`, `200`, `250`, `500` yrs), reporting both **`VaR` (`PML`)** and **`TVaR` (`TCE`)** alongside **`AAL`** and `SD`.
4. **Model Adjustments:** Include secondary uncertainty, demand surge / post-event loss amplification (`PLA`), and non-modeled peril load `%`.

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver a governed **Catastrophe `OEP/AEP` & Gross-to-Net `PML` Workbook Blueprint** with sheet architecture, exact `YLT`/`ELT` exceedance formulas, worked check, and `PASS/FAIL` reconciliations (no Python/R scripts unless requested):

### 1. Five-Tab Catastrophe Accumulation & PML Architecture
1. **`01_Exposure_&_Tower_Inputs`:** TIV by Peril/Zone, Non-Modeled Load `%`, Cat XoL layers $(A_m, L_m, s_m, c_{\text{reinst}, m})$, and simulation count $N_{\text{sim}}$ (e.g., `10,000` yrs).
2. **`02_YLT_Event_to_Net_Engine`:** Event-level Gross Loss $\to$ Per-Occurrence Cat XoL Ceded Recovery (tracking cumulative annual layer erosion & reinstatements) $\to$ Net Event Loss $\to$ Annual `Max` (`OEP`) and Annual `Sum` (`AEP`).
3. **`03_OEP_&_AEP_Return_Table`:** Return-period lookup table (`10` to `500` yrs) showing Gross, Ceded, and Net `OEP`, `AEP`, `TVaR`, and Reinstatement Premium impact.
4. **`04_Peril_Diversification_&_AAL`:** Standalone Peril `PML` vs. All-Perils Diversified `PML`, Diversification Benefit `%`, and Technical Cat Budget (`AAL + Risk Margin`).
5. **`05_Control_Checks`:** Fundamental cat identities (`AEP >= OEP` at every return period, `TVaR >= VaR`, `Gross = Ceded + Net_ExReinstPrem`).

### 2. Required Catastrophe Exceedance, `PML` & `TVaR` Statistical Formulas
- **Annual Occurrence Max (`OEP`) & Annual Aggregate (`AEP`) from $N_{\text{sim}}$-Year `YLT` (Year $y \in \{1..N_{\text{sim}}\}$, Events $k \in y$):**

$$
M_y = \max_{k \in y} L_{y,k} (0 \text{ if zero-event year}), \qquad S_y = \sum_{k \in y} L_{y,k}, \qquad \text{AAL} = \frac{1}{N_{\text{sim}}} \sum_{y=1}^{N_{\text{sim}}} S_y
$$

  *(From an `ELT` with Poisson event rates $\lambda_e$ and means $\mu_e$: $\text{AAL} = \sum_e \lambda_e \mu_e$, and under Poisson assumption $\text{OEP}(x) = 1 - \exp(-\sum_e \lambda_e P(L_e > x))$.)* OEP captures the largest single event each year while AEP sums all events in that year.
- **Return-Period $T$ (`p = 1/T`, Non-Exceedance $q = 1 - 1/T$) Ordered Rank, `VaR` (`PML`) & `TVaR` (`TCE`):**
  Sort annual losses descending $Y_{(1)} \ge Y_{(2)} \ge \dots \ge Y_{(N_{\text{sim}})}$; rank index $r_T = \lfloor N_{\text{sim}} / T \rfloor$ (e.g., for $N_{\text{sim}} = 10{,}000$ and $T = 250$, $r_{250} = 40$-th largest year):

$$
\text{PML}_T (\text{VaR}_{1-1/T}) = Y_{(r_T)}, \qquad \text{TVaR}_T (\text{TCE}_T) = \frac{1}{r_T} \sum_{j=1}^{r_T} Y_{(j)}
$$

  PML is the loss at rank $r_T$ while TVaR averages the worst $r_T$ years to measure tail severity beyond the return period.

- **Diversification Benefit Across Perils $p$ & Net Cat Retention Identity:**

$$
\text{Diversification Benefit}_T = 1 - \frac{\text{PML}_{T}^{\text{All-Perils}}}{\sum_p \text{PML}_{T}^{(p)}}, \qquad L_{y,k}^{\text{net}} = L_{y,k}^{\text{gross}} - \sum_m s_m \cdot \text{LayerRecovery}_m(L_{y,k}^{\text{gross}})
$$

  *(Net event loss is loss-only; report reinstatement premium as a separate cost line: `Net Cost = Net Loss + Reinstatement Premium`.)*

### 3. Mandatory Catastrophe Identity & Reconciliation Checks (`05_Control_Checks`)
- Enforce hard `PASS/FAIL` invariants at **every** return period $T$: (a) `AEP_T >= OEP_T` (annual sum always $\ge$ annual max), (b) `TVaR_T >= PML_T`, (c) `All-Perils TVaR_T <= SUM(Standalone Peril TVaR_T)` (coherent sub-additivity check; show PML diversification benefit as information only since VaR/PML is not guaranteed sub-additive), and (d) `ABS(Gross_AAL - Ceded_AAL - Net_Loss_AAL) < 0.01` (loss-only tie-out matching tab 5 `Gross = Ceded + Net_ExReinstPrem`).

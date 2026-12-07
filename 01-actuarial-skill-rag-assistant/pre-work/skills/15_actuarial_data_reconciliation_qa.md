---
skill_id: actuarial_data_reconciliation_qa
title: Pre-Modeling Policy-to-Claims Exposure & Data Hygiene Auditor
version: "2.2"
domain: P&C Actuarial Data Governance, Policy-Claims Reconciliation & Earned Exposure Checks
output_artifacts: ["data_reconciliation_audit.xlsx", "asop23_data_quality_log.md"]
intent_summary: >
  Design ASOP 23 pre-modeling data quality and reconciliation workbooks joining Policy/Exposure
  tables to Claims extracts—verifying day-count earned exposures, coverage-date bounds,
  orphan claims, duplicate transactions, and General Ledger tie-outs.
when_not_to_use: >
  Do NOT enforce for single-PDF carrier loss run extraction without Policy-to-Claims relational
  joins (use loss_run_extractor) or conceptual pricing questions (use actuarial_domain_qa).
trigger_queries:
  - "Build an ASOP 23 pre-modeling data quality and reconciliation workbook joining our policy exposure table and claims extract"
  - "Audit our policy and claims extracts in Excel for orphan claims, accidents outside effective dates, and earned exposure errors"
  - "Create a relational policy-to-claims tie-out sheet checking pro-rata earned exposure, cancellations, and GL financial totals"
  - "Reconcile actuarial pricing dataset extracts against accounting General Ledger written/earned premium and paid/case reserves"
  - "Design a pre-GLM data hygiene check workbook flagging negative incurred losses, duplicate claim transactions, and zero exposures"
  - "Verify day-count earned vehicle-years and policy effective-expiry bounds before running our rate indication"
negative_triggers:
  - "Extract all claims from a carrier PDF loss run and reconcile paid and incurred totals"
  - "Read a property slip PDF and extract the insurance tower"
  - "Create an executive PowerPoint slide deck for underwriters"
---

## STAGE 1: MANDATORY INTAKE & CLARIFICATION GATE

Confirm 4 concise ASOP 23 data-audit parameters before structuring the reconciliation workbook:
1. **Extract Granularity & Join Keys:** Policy/Exposure grain (`Policy_ID × Term_Eff × Coverage_Location`) joined to Claims (`Claim_ID × Transaction_Date`), plus whether Accounting/General Ledger (`GL`) control totals are available.
2. **Accounting / Evaluation Window:** Calendar/Accident evaluation window $[W_{\text{start}}, W_{\text{end}}]$, data cut-off date, and mid-term endorsement / flat-cancellation earning convention.
3. **Currency & Deductible Netting:** Multi-currency FX conversion rule (transaction-date vs. valuation-date FX) and whether claims are reported ground-up or net of deductible.
4. **Materiality Tolerance:** Threshold for `PASS` vs. `REVIEW` vs. `HARD STOP` against GL / bordereau controls (default: `< 0.1%` PASS, `0.1%–1.0%` Amber Note, `> 1.0%` Hard Block).

<!-- STAGE_SPLIT -->

## STAGE 2: EXECUTION, GOVERNANCE & SELF-REVIEW BLUEPRINT

Deliver an **ASOP 23 Actuarial Data Quality & Policy-to-Claims Reconciliation Blueprint** with sheet architecture, exact Excel/mathematical audit formulas, and materiality sign-off logs (no Python/SQL scripts unless requested):

### 1. Five-Tab ASOP 23 Data Reconciliation Architecture
1. **`01_GL_&_Extract_Control_TieOut`:** Record counts, Written/Earned Premium, Paid Loss, and Ending Case Reserves compared between Actuarial Extracts and Finance `GL` / Statutory Schedule P controls.
2. **`02_Policy_&_Exposure_Audit`:** Effective/Expiry logic, endorsement/cancellation netting, pro-rata **Written & Earned Exposure** verification, and extreme rate-per-exposure outlier flags.
3. **`03_Relational_Policy_Claims_Join`:** `XLOOKUP`/`COUNTIFS` join between Claims and Policies flagging **Orphan Claims** (no matching `Policy_ID`) and **Coverage-Date Breaches** (`Date_of_Loss` outside `[Pol_Eff, Pol_Exp]`).
4. **`04_Claims_Transaction_Hygiene`:** Incremental-to-cumulative claim tie-out, chronological date order (`Eff <= DOL <= Report <= Val`), negative Case/Paid checks, and Salvage/Subrogation sign consistency.
5. **`05_ASOP23_Exception_&_SignOff_Log`:** Summarizes defect counts, `$` exposure/loss impact, actuarial remediation rule (exclude, cap, impute, or escalate to IT), and ASOP 23 reliance disclosure.

### 2. Required Earned Exposure, Relational Join & Hygiene Formulas
- **Exact Day-Count Pro-Rata Earned Exposure & Earned Premium in Window $[W_0, W_1]$:**
  Let policy effective-expiry interval be $[E_{\text{eff}}, E_{\text{exp}})$ with written exposure $X_{\text{writ}}$ and written premium $P_{\text{writ}}$:
  $$f_{\text{earn}}(W_0, W_1) = \frac{\max\!\big(0,\; \min(W_1, E_{\text{exp}}) - \max(W_0, E_{\text{eff}})\big)}{\max(1,\; E_{\text{exp}} - E_{\text{eff}})}, \qquad X_{\text{earn}} = X_{\text{writ}} \cdot f_{\text{earn}}(W_0, W_1)$$
  Excel: `=Written_Exp * MAX(0, MIN(Win_End, Pol_Exp) - MAX(Win_Start, Pol_Eff)) / MAX(1, Pol_Exp - Pol_Eff)`
  *(Verify `0 <= f_earn <= 1` on non-cancelled policies and exact reversal on flat cancellations `X_writ_cancel = -X_writ_orig`.)*
- **Relational Integrity & Date-Sequence Checks (Per Claim $c$ Linked to Policy $p(c)$):**
  - **Orphan Claim Flag:** `=IF(COUNTIF(Policy_Table!Policy_ID, Claim_Policy_ID)=0, "FAIL: ORPHAN_CLAIM", "PASS")`
  - **Coverage-Window Breach Flag (Occurrence Basis):**
    $$\text{Date\_Valid}_c = \mathbb{I}\!\big(E_{\text{eff}, p(c)} \le \text{DOL}_c \le E_{\text{exp}, p(c)}\big) \cdot \mathbb{I}\!\big(\text{DOL}_c \le \text{ReportDate}_c \le \text{ValDate}\big)$$
    *(For Claims-Made policies, replace $E_{\text{eff}} \le \text{DOL}$ with $\text{RetroDate} \le \text{DOL}$ AND $E_{\text{eff}} \le \text{ReportDate} \le \text{Extended\_Reporting\_End}$.)*
- **Transaction-to-Snapshot Reserve Identity & GL Reconciliation Variance:**
  $$\text{Ending Case}_{c, T} = \text{Opening Case}_{c, 0} + \sum_{t=1}^T \Delta \text{Case}_{c,t}, \qquad \text{GL Variance \%} = \frac{\sum \text{Actuarial Extract} - \text{GL Control}}{\text{GL Control}}$$

### 3. Mandatory ASOP 23 Governance Rules
- **Never Silently Drop Defective Rows:** Every excluded or adjusted record MUST remain traceable via an `Audit_Disposition` column so `Raw_Extract_Sum - Excluded_Sum + Adjusted_Delta == Modeling_Ready_Sum` reconciles to `0.00` variance.

# JPAIS Executive Financial Approval Implementation Roadmap v1.0

**Agent ID:** `JPAIS-GAA04`

**Operating Model:** Zero-Additional-Cost-First · Local-First (`127.0.0.1`) · Human-in-Command

**Phasing Horizon:** Phases 1–8

## Phase 1 — Governance Ratification & Threshold Calibration

* **Objective:** Close `GAP-01` through `GAP-09` in the Executive Governance Gap Register.

* **Key Actions:**

  * Ratify `JPAIS Executive Financial Approval Framework v1.0` and `FIN-SOP-005` v1.0.

  * Populate `THRESHOLD-01` through `THRESHOLD-05` in `07_AUTOMATION/config/authority_thresholds.yaml` with leadership-approved IDR limits.

  * Confirm single-Accountable (`A`) signatories for divisions `D01`–`D10`.

* **Exit Gate:** Signed Leadership Ratification Minute; updated YAML config passes `validate_decision_authority.py`.

## Phase 2 — Local-First Infrastructure & Database Hardening

* **Objective:** Deploy `JPAIS-GAA04` on the Dell Precision 7540 workstation and GEEKOM A8 local node at zero cloud cost.

* **Key Actions:**

  * Pin Python virtual environment (`pyyaml`, `jsonschema`, `openpyxl`, `streamlit`, `pytest`).

  * Configure automated daily local backups of `08_DASHBOARD/jpais_financial_approval.db` and `07_AUTOMATION/audit_logs/audit_trail.jsonl`.

* **Exit Gate:** `pytest -v` passes 100% on local host; Streamlit dashboard verified on `127.0.0.1:8501`.

## Phase 3 — Live Request Intake & Registry Onboarding

* **Objective:** Transition from synthetic test records (`SYNTH-BR-2026-001`–`005`) to live FY programme/activity requests.

* **Key Actions:**

  * Archive synthetic demonstration outputs.

  * Register live requests via `register_budget_request.py` against `budget_request.schema.json`.

  * Enforce mandatory cost-evidence attachments in `01_REQUEST_REGISTRY/supporting_documents/`.

* **Exit Gate:** All active requests registered with `COMPLETE` or `COMPLETE WITH OBSERVATIONS` status.

## Phase 4 — Evidence-Based Scoring & Red-Flag Calibration

* **Objective:** Validate rubric weights and red-flag triggers against initial live proposals.

* **Key Actions:**

  * Run `calculate_executive_score.py` and `detect_financial_red_flags.py` across initial live cohort.

  * Calibrate red-flag rules (e.g., recurring cloud lock-in, missing quotes, unverified funding) with Human Finance Reviewer.

* **Exit Gate:** Zero false-negative red flags on high-risk proposals.

## Phase 5 — Scenario Optimisation & Zero-Additional-Cost Review

* **Objective:** Institutionalise 4-scenario Value-for-Money comparison (`Full`, `Reduced`, `Phased`, `Zero-Additional-Cost`).

* **Key Actions:**

  * Require every proposal exceeding `THRESHOLD-01` to include an open-source/internal-reuse alternative evaluated by `compare_budget_scenarios.py`.

* **Exit Gate:** Quantified savings/deferral options documented in every Executive Decision Brief.

## Phase 6 — Human Executive Decision & Sign-Off Workflow

* **Objective:** Operationalise Stage 9–10 Human-in-Command decision recording.

* **Key Actions:**

  * Present Executive Decision Briefs (`DOCX`/`MD`) and Decision Register (`XLSX`) to authorised decision-makers.

  * Record signed decisions, approved amounts, and pre-release conditions into `04_APPROVAL_RECORDS/approved/` or `deferred/`.

* **Exit Gate:** 100% of approved expenditures backed by signed `DR-*` records and explicit rationale.

## Phase 7 — Post-Approval Condition & Variance Monitoring

* **Objective:** Operationalise Stage 11 expenditure control (`GAP-08`, `GAP-09`).

* **Key Actions:**

  * Track Approved vs. Committed vs. Actual expenditure and condition completion via `track_approval_conditions.py`.

  * Surface variance alerts in Dashboard Panel 7.

* **Exit Gate:** Monthly variance reconciliation completed with zero unmonitored commitments.

## Phase 8 — Continuous Audit & Governance Review

* **Objective:** Maintain long-term institutional accountability across the 2026–2036 OPAI horizon.

* **Key Actions:**

  * Conduct quarterly audit-log reviews of `07_AUTOMATION/audit_logs/audit_trail.jsonl`.

  * Update rubric weights, SOPs, and authority thresholds annually via formal change control.

* **Exit Gate:** Quarterly Governance Assurance Memo signed by JPAIS Leadership.
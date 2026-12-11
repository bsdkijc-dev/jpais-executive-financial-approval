# JPAIS Executive Financial Approval Intelligence Engine v1.0 (`JPAIS-GAA04`)

**Status:** `PROPOSED` (Provisional Governance Baseline)  
**Operating Model:** Human-in-Command · Evidence-Based Decision Intelligence · Zero-Additional-Cost-First · Local-First (`127.0.0.1`)

`JPAIS-GAA04` transforms programme and activity budget requests into auditable executive decision packages for the Judicial Policy and AI System (JPAIS). It enforces strict separation between advisory scoring and human authorisation—the engine never approves budgets, authorises expenditure, or fabricates monetary thresholds (`TO BE DETERMINED BY JPAIS LEADERSHIP`).

---

## 1. Directory Structure

```text
JPAIS_EXECUTIVE_FINANCIAL_APPROVAL/
├── README.md
├── 01_REQUEST_REGISTRY/
│   ├── request_records/          # Registered budget request JSONs & synthetic dataset
│   └── supporting_documents/     # Attached quotes, TORs, and cost evidence
├── 02_FINANCIAL_ASSESSMENT/
│   ├── cost_analysis/            # Arithmetic & funding verification outputs
│   ├── scoring/                  # Weighted 0–100 scoring JSONs & Scoring Matrix XLSX
│   └── value_for_money/          # VFM & resource-reuse evaluations
├── 03_DECISION_SUPPORT/
│   ├── executive_briefs/         # Generated Executive Financial Decision Briefs (.md)
│   ├── recommendations/          # Assessment bundle & priority ranking JSON/XLSX
│   └── scenarios/                # 4-Scenario comparisons (Full/Reduced/Phased/Zero-Cost)
├── 04_APPROVAL_RECORDS/
│   ├── approved/                 # Human-signed approved records (populated post-decision)
│   ├── deferred/                 # Deferred records
│   ├── pending/                  # Pending decision records, authority checks & Register XLSX
│   └── rejected/                 # Not-approved records
├── 05_RISK_INTELLIGENCE/
│   ├── red_flags/                # Automated red-flag alerts JSON & Register XLSX
│   └── risk_register/            # Consolidated financial & compliance risk logs
├── 06_MONITORING/
│   ├── budget_tracking/          # Post-approval allocation vs. commitment vs. actuals
│   ├── conditions/               # Pre-release & milestone conditions JSON
│   └── performance/              # Deliverable & variance tracking
├── 07_AUTOMATION/
│   ├── audit_logs/               # Append-only JSONL audit trail
│   ├── config/                   # YAML rubric, red-flag rules, authority & governance config
│   ├── schemas/                  # JSON Schema (budget_request.schema.json)
│   ├── scripts/                  # 14 modular Python CLI scripts + common.py
│   └── tests/                    # Pytest unit & integration suite
├── 08_DASHBOARD/
│   ├── app.py                    # Local-first 7-panel Streamlit dashboard (127.0.0.1)
│   ├── dashboard_data.json       # Pre-aggregated dashboard payload
│   └── jpais_financial_approval.db # SQLite database
└── 09_REPORTS/
    ├── JPAIS_Executive_Financial_Approval_Framework_v1.0.docx
    ├── JPAIS_Executive_Financial_Approval_SOP_FIN-SOP-005_v1.0.docx
    ├── JPAIS_Executive_Financial_Decision_Brief_Template_v1.0.docx
    ├── JPAIS_Executive_Financial_Governance_QA_Report_v1.0.md
    └── JPAIS_Executive_Financial_Approval_Implementation_Roadmap_v1.0.md
```

---

## 2. Quickstart & Reproducible Execution

### Prerequisites
- Python 3.10+
- Standard local-first packages: `pyyaml`, `jsonschema`, `pytest`, `openpyxl`, `streamlit`, `pandas`

### Run the End-to-End Assessment Pipeline
```bash
python3 07_AUTOMATION/scripts/run_executive_financial_assessment.py
```
This executes all 14 pipeline stages across `01_REQUEST_REGISTRY/request_records/synthetic_budget_requests.json`, generating:
- Completeness, strategic alignment, arithmetic verification, weighted scoring, red-flag detection, 4-scenario analysis, and prioritisation outputs.
- Executive Decision Briefs (`03_DECISION_SUPPORT/executive_briefs/`) and blank-human-signoff Decision Records (`04_APPROVAL_RECORDS/pending/`).
- SQLite database (`08_DASHBOARD/jpais_financial_approval.db`), `dashboard_data.json`, and `07_AUTOMATION/audit_logs/audit_trail.jsonl`.

### Run Automated Tests
```bash
pytest -v 07_AUTOMATION/tests/test_financial_engine.py
```

### Launch the Local-First Executive Dashboard
```bash
streamlit run 08_DASHBOARD/app.py --server.address 127.0.0.1 --server.port 8501
```
The dashboard binds exclusively to `127.0.0.1` and renders 7 panels:
1. Executive Portfolio Summary (Requested vs. Assessed vs. Recommended vs. Approved/Committed/Actual)
2. Request Pipeline & Completeness Status
3. Weighted Scoring & Dimension Breakdown
4. Scenario Value-for-Money Comparison
5. Financial Red-Flag & Compliance Monitor
6. Delegation of Authority & Pending Human Sign-Off Queue
7. Conditions & Post-Approval Monitoring Tracker

---

## 3. Core Governance Rules Enforced by Code
1. **No Autonomous Approvals**: `generate_approval_record.py` leaves `decision`, `approved_amount_idr`, `authorised_decision_maker`, `decision_date`, and `signature_or_record` explicitly blank (`PENDING_HUMAN_DECISION`).
2. **Threshold Placeholder Integrity**: `authority_thresholds.yaml` preserves `THRESHOLD-01` through `THRESHOLD-05` as `TO BE DETERMINED BY JPAIS LEADERSHIP` and routes all requests to explicit human review.
3. **Strict Amount Separation**: Every script, database table, and workbook separates `Requested`, `Assessed`, `Recommended`, `Approved`, `Committed`, and `Actual` amounts.

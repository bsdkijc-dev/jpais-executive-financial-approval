---
style: report
title: "JPAIS Executive Financial Approval and Decision Management SOP"
subtitle: "Standard Operating Procedure FIN-SOP-005 v1.0 (PROVISIONAL)"
author: "JPAIS-GAA04 | Finance & Governance Architecture"
date: "December 11, 2026"
cover: true
toc: true
font: "Calibri"
heading_font: "Calibri"
primary: "1B365D"
accent: "2B6CB0"
alt_row: "F4F6F9"
text: "1F2933"
header: "FIN-SOP-005 v1.0 — Executive Financial Approval SOP"
footer: "JPAIS | FIN-SOP-005 v1.0 (PROVISIONAL)"
---

# 1. Purpose

This Standard Operating Procedure (`FIN-SOP-005 v1.0`) defines the mandatory end-to-end process for registering, screening, verifying, evaluating, recommending, approving, and monitoring programme and activity budget requests within the Judicial Policy and AI System (JPAIS).

# 2. Scope

Applies to all ten JPAIS expenditure categories: programme budgets, activity budgets, research and policy development, technology and AI development, data infrastructure, training and capacity building, operational expenditure, partnerships, procurement/professional services, and budget amendments.

# 3. Definitions

- **Requested Amount:** Total funding proposed by the requesting division.
- **Assessed Amount:** Verified in-scope cost calculated by D03 Finance after arithmetic and scope checks.
- **Recommended Amount:** Funding level advised by JPAIS-GAA04 / Finance based on scenario and value-for-money analysis.
- **Approved Amount:** Explicit funding authorised in writing by an authorised human decision-maker.
- **Committed Amount:** Approved funds legally or operationally encumbered for an authorised activity.
- **Actual Expenditure:** Verified cash outflow supported by delivery and acceptance evidence.

# 4. Roles and Responsibilities

- **Requesting Division (D01-D09):** Prepares business case, itemised costs, price evidence, and deliverable targets.
- **D02 Programme & Project Management:** Verifies deliverable feasibility, timeline alignment, and portfolio dependencies.
- **D03 Finance, Budgeting & Resource Management:** Audits arithmetic, unit costs, funding availability, and recurring commitments.
- **D04 Legal, Ethics & Regulatory Compliance:** Reviews contracts, IP, licensing, data protection, and conflicts of interest.
- **D05 Technology & AI Engineering:** Reviews technical feasibility and open-source/local-first alternatives.
- **D10 Monitoring, Evaluation, Risk & Internal Audit:** Provides independent oversight, red-flag escalation, and compliance testing.
- **Institutional Leadership (Level 1):** Exercises sole human authority to approve, condition, defer, or reject requests.

# 5. Required Documents

Every submission requires: (1) Budget Proposal Form, (2) Itemised Cost Breakdown, (3) Strategic Alignment Statement, and (4) Deliverables and Timeline Schedule. Conditional requirements include Verified Price Evidence / 3 Vendor Quotes, Risk & Compliance Self-Assessment, Zero-Cost / Open-Source Alternatives Analysis, and Variance Justification (for amendments).

# 6. Submission Requirements & Initial Screening (Steps 1–2)

| Step | Responsible | Accountable | Inputs | Activity & Gate | Output & Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 6.1 Submission & Registration | Requesting Division | D02 Programme Lead | Budget Proposal Package | Register request, assign IDs (`register_budget_request.py`) | Registered JSON record & audit log |
| 6.2 Initial Screening | D03 Finance | D03 Finance Lead | Registered Package | Completeness check (`check_request_completeness.py`) — **Gate 1** | Completeness status (`COMPLETE` / `INCOMPLETE` / `RETURN`) |

# 7. Financial, Technical, and Risk Verification (Steps 3–5)

| Step | Responsible | Accountable | Inputs | Activity & Gate | Output & Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 7.1 Strategic & Technical Review | D01 / D02 / D05 | D02 Programme Lead | Proposal & Deliverables | Assess alignment & feasibility — **Gates 2 & 3** | Strategic & feasibility assessment JSON |
| 7.2 Financial Verification | D03 Finance | D03 Finance Lead | Line Items & Quotes | Verify arithmetic, funding & VFM scenarios — **Gates 4 & 5** | Financial verification & 4-scenario report |
| 7.3 Risk & Red-Flag Review | D04 / D10 | D10 Oversight Lead | Full Assessment | Run 18 red-flag rules & legal review — **Gate 6** | Red-flag register & risk clearance status |

# 8. Executive Analysis, Recommendation, and Human Approval (Steps 6–8)

| Step | Responsible | Accountable | Inputs | Activity & Gate | Output & Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 8.1 Executive Analysis | JPAIS-GAA04 / D03 | D03 Finance Lead | Scores, Flags, Scenarios | Compute weighted score (0-100) & draft Executive Brief | Executive Decision Brief & Priority Rank |
| 8.2 Authority Verification | D03 Finance | Level 1 Leadership | Brief & DoA Matrix | Verify approving authority (`validate_decision_authority.py`) — **Gate 7** | Authority verification record |
| 8.3 Human Approval | Level 1 Leadership | Level 1 Leadership | Decision Package | Explicit human decision (Approve / Condition / Defer / Reject) — **Gate 8** | Signed Decision Record (`DR-*`) |

# 9. Decision Recording, Conditions, Clearance, and Monitoring (Steps 9–12)

| Step | Responsible | Accountable | Inputs | Activity & Gate | Output & Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 9.1 Decision Recording | D03 Finance | Level 1 Leadership | Signed Decision | Move record from `pending/` to `approved/`/`deferred/`/`rejected/` | Permanent Decision Record & audit log |
| 9.2 Conditions & Clearance | D02 / D03 | D03 Finance Lead | Conditions List | Verify all pre-spend conditions (`track_approval_conditions.py`) — **Gate 9** | `CLEARED FOR EXPENDITURE` certificate |
| 9.3 Post-Approval Monitoring | D02 / D03 / D10 | D10 Oversight Lead | Actuals & Deliverables | Track commitments, variances, and deliverable acceptance | Monthly Dashboard & Variance Report |

# 10. Exception Handling and Escalation

- **Provisional Service Standards (For Leadership Approval):** Screening within 2 business days; full financial/risk assessment within 5 business days; urgent operational requests escalated within 24 hours.
- **Exceptions & Unauthorised Commitments:** Any pre-committed expenditure (`RF-11`) or conflict of interest (`RF-13`) triggers immediate expenditure freeze and mandatory escalation to D10 Internal Audit and Institutional Leadership.

# 11. Audit Evidence and Performance Indicators (KPIs)

All workflow actions generate append-only JSONL audit entries (`07_AUTOMATION/audit_logs/audit_trail.jsonl`). Twelve KPIs govern system performance (targets `TO BE DETERMINED BY JPAIS LEADERSHIP`):

1. Average Budget Review Cycle Time (`Mean(Decision_Date - Submission_Date)`).
2. Percentage of Complete Budget Submissions (`COMPLETE / Total_Submissions × 100`).
3. Percentage of Requests Returned for Revision.
4. Percentage of Requests with Verified Cost Evidence.
5. Percentage of Requests with Complete Risk Assessment.
6. Percentage of Decisions with Documented Rationale.
7. Percentage of Approved Requests Meeting Conditions.
8. Budget Variance Rate (`(Actual - Approved) / Approved × 100`).
9. Percentage of Completed Deliverables.
10. Percentage of Expenditure Supported by Evidence.
11. Percentage of Decisions with Verified Authority.
12. Number of Unauthorised Commitments (Target: 0).

# 12. Revision History

| Version | Date | Author | Description | Approval Status |
| :--- | :--- | :--- | :--- | :--- |
| 1.0 | 2026-12-11 | JPAIS-GAA04 | Initial baseline FIN-SOP-005 release | PROPOSED (Pending Leadership Approval) |

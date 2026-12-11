#!/usr/bin/env python3
"""Core Deliverable G: Populate SQLite database and 7-panel dashboard data JSON."""

from __future__ import annotations

import argparse
import pathlib
import sqlite3
from typing import Any
from common import PROJECT_ROOT, load_json, log_audit_event, save_json

DB_PATH = PROJECT_ROOT / "08_DASHBOARD" / "jpais_financial_approval.db"


def build_dashboard_data(assessments: list[dict[str, Any]], priorities: list[dict[str, Any]]) -> dict[str, Any]:
  DB_PATH.parent.mkdir(parents=True, exist_ok=True)
  conn = sqlite3.connect(str(DB_PATH))
  cur = conn.cursor()
  cur.execute("""
    CREATE TABLE IF NOT EXISTS budget_requests (
      budget_request_id TEXT PRIMARY KEY,
      programme_title TEXT,
      requesting_division TEXT,
      requested_amount_idr REAL,
      assessed_amount_idr REAL,
      approved_amount_idr REAL,
      committed_amount_idr REAL,
      actual_expenditure_idr REAL,
      weighted_score REAL,
      completeness_status TEXT,
      recommendation TEXT,
      human_decision TEXT,
      red_flag_count INTEGER,
      critical_flag_count INTEGER,
      priority_category TEXT
    )
  """)
  cur.execute("DELETE FROM budget_requests")

  prio_map = {p["budget_request_id"]: p for p in priorities}
  total_requested = 0.0
  total_assessed = 0.0
  total_red_flags = 0
  critical_risks = 0

  for item in assessments:
    req = item["request"]
    fin = item["financial"]
    score = item["score"]
    flags = item["red_flags"]
    crit = sum(1 for f in flags if f["severity"] == "CRITICAL")
    req_id = req["budget_request_id"]
    p_cat = prio_map.get(req_id, {}).get("priority_category", "Unranked")

    total_requested += float(req["requested_amount_idr"])
    total_assessed += float(fin["assessed_amount_idr"])
    total_red_flags += len(flags)
    if crit > 0:
      critical_risks += 1

    cur.execute(
        "INSERT INTO budget_requests VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            req_id,
            req["programme_title"],
            req["requesting_division"],
            float(req["requested_amount_idr"]),
            float(fin["assessed_amount_idr"]),
            None,
            0.0,
            0.0,
            float(score["weighted_score"]),
            item["completeness"]["completeness_status"],
            item["recommendation"],
            "PENDING HUMAN DECISION",
            len(flags),
            crit,
            p_cat,
        ),
    )

  conn.commit()
  conn.close()

  dashboard = {
      "panel_1_budget_request_overview": {
          "total_requests": len(assessments),
          "under_review": len(assessments),
          "awaiting_decision": len(assessments),
          "approved": 0,
          "deferred": 0,
          "rejected": 0,
          "returned_for_revision": sum(1 for a in assessments if a["completeness"]["completeness_status"] == "RETURN FOR REVISION"),
      },
      "panel_2_financial_overview": {
          "total_requested_idr": total_requested,
          "total_assessed_idr": total_assessed,
          "total_approved_idr": "NOT VERIFIED / PENDING HUMAN DECISION",
          "total_committed_idr": 0.0,
          "actual_expenditure_idr": 0.0,
          "remaining_approved_allocation": "NOT APPLICABLE",
          "unfunded_requests": sum(1 for a in assessments if a["request"]["funding_source_status"] != "VERIFIED"),
      },
      "panel_3_strategic_priority": {
          "high_priority": sum(1 for p in priorities if p["tier_rank"] <= 2),
          "medium_priority": sum(1 for p in priorities if p["tier_rank"] == 3),
          "low_priority": sum(1 for p in priorities if p["tier_rank"] >= 4),
          "critical_institutional_commitments": sum(1 for a in assessments if a["request"].get("mandatory_commitment")),
      },
      "panel_4_risk_overview": {
          "critical_financial_risks": critical_risks,
          "high_risk_requests": sum(1 for p in priorities if p["risk"] in ("CRITICAL", "HIGH")),
          "unresolved_red_flags": total_red_flags,
          "outstanding_approval_conditions": sum(len(a["conditions"]) for a in assessments),
      },
      "panel_5_executive_decision_queue": [
          {
              "budget_request_id": a["request"]["budget_request_id"],
              "required_decision_maker": a["authority"]["approving_authority"],
              "requested_decision_date": a["request"]["requested_decision_date"],
              "missing_evidence": a["completeness"]["observations"] or a["completeness"]["missing_standard_documents"],
              "recommended_action": a["recommendation"],
          }
          for a in assessments
      ],
      "panel_6_programme_performance": {
          "approved_deliverables": 0,
          "completed_deliverables": 0,
          "delayed_deliverables": 0,
          "budget_utilisation_pct": 0.0,
          "note": "No expenditure approved yet; synthetic baseline only.",
      },
      "panel_7_governance_compliance": {
          "authority_verification": "PROVISIONAL (Thresholds Pending Leadership Approval)",
          "raci_completeness": "PROPOSED (Aligned with JPAIS-GAA02)",
          "financial_documentation_completeness_pct": round(
              sum(1 for a in assessments if a["completeness"]["gate_1_administrative_readiness"] == "PASS") / max(1, len(assessments)) * 100,
              1,
          ),
          "approval_traceability": "100% Audit-Logged (JSONL + SQLite)",
      },
  }
  out_path = PROJECT_ROOT / "08_DASHBOARD" / "dashboard_data.json"
  save_json(out_path, dashboard)
  log_audit_event("generate_financial_dashboard_data.py", "BUILD_DASHBOARD_DATA", "PORTFOLIO", "COMPLETED")
  return dashboard


def main() -> None:
  parser = argparse.ArgumentParser(description="Generate SQLite DB and dashboard JSON.")
  parser.add_argument("--assessment-bundle", default=str(PROJECT_ROOT / "03_DECISION_SUPPORT/recommendations/assessment_bundle.json"))
  parser.add_argument("--priority-file", default=str(PROJECT_ROOT / "03_DECISION_SUPPORT/recommendations/priority_ranking.json"))
  args = parser.parse_args()
  bundle = load_json(pathlib.Path(args.assessment_bundle))
  priorities = load_json(pathlib.Path(args.priority_file))
  dash = build_dashboard_data(bundle, priorities)
  print(f"Dashboard built: {dash['panel_1_budget_request_overview']['total_requests']} requests indexed in SQLite.")


if __name__ == "__main__":
  main()

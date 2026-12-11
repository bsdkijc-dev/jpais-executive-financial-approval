#!/usr/bin/env python3
"""Core Deliverable H: Generate permanent draft Decision Records (never auto-approved)."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from common import PROJECT_ROOT, load_json, log_audit_event, save_json


def generate_approval_record(assessment: dict[str, Any]) -> dict[str, Any]:
  req = assessment["request"]
  fin = assessment["financial"]
  auth = assessment["authority"]
  req_id = req["budget_request_id"]

  record = {
      "decision_record_id": f"DR-{req_id}",
      "budget_request_id": req_id,
      "programme_id": req["programme_id"],
      "activity_id": req["activity_id"],
      "requesting_division": req["requesting_division"],
      "requested_amount_idr": req["requested_amount_idr"],
      "assessed_amount_idr": fin["assessed_amount_idr"],
      "recommended_amount_idr": assessment["recommended_amount_idr"],
      "approved_amount_idr": None,
      "committed_amount_idr": 0.0,
      "actual_expenditure_idr": 0.0,
      "agent_recommendation": assessment["recommendation"],
      "decision": "PENDING HUMAN DECISION",
      "decision_rationale": "",
      "decision_maker": "",
      "authority_reference": f"{auth['threshold_category']} ({auth['authority_threshold_status']})",
      "decision_date": "",
      "conditions": assessment["conditions"],
      "review_requirements": "Post-approval milestone and expenditure verification per FIN-SOP-005.",
      "validity_period": "TO BE SPECIFIED BY DECISION-MAKER",
      "supporting_documents": req.get("submitted_documents", []),
      "version": "1.0",
      "gate_8_human_decision": "PENDING HUMAN DECISION",
      "gate_9_expenditure_clearance": "NOT CLEARED FOR EXPENDITURE",
  }
  out_path = PROJECT_ROOT / "04_APPROVAL_RECORDS" / "pending" / f"DR-{req_id}.json"
  save_json(out_path, record)
  log_audit_event("generate_approval_record.py", "GENERATE_DECISION_RECORD", req_id, "PENDING HUMAN DECISION")
  return record


def main() -> None:
  parser = argparse.ArgumentParser(description="Generate draft decision records.")
  parser.add_argument("--assessment-bundle", default=str(PROJECT_ROOT / "03_DECISION_SUPPORT/recommendations/assessment_bundle.json"))
  args = parser.parse_args()
  for item in load_json(pathlib.Path(args.assessment_bundle)):
    rec = generate_approval_record(item)
    print(f"Created draft record {rec['decision_record_id']} -> {rec['decision']}")


if __name__ == "__main__":
  main()

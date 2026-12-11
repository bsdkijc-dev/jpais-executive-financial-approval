#!/usr/bin/env python3
"""Stage 11 / Gate 9: Track approval conditions and expenditure clearance status."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from common import PROJECT_ROOT, load_json, log_audit_event, save_json


def track_conditions(record: dict[str, Any]) -> dict[str, Any]:
  req_id = record["budget_request_id"]
  cond_items = [
      {"condition_id": f"COND-{req_id}-{i+1:02d}", "description": c, "status": "PENDING"}
      for i, c in enumerate(record.get("conditions", []))
  ]
  human_decided = record.get("decision") not in ("", "PENDING HUMAN DECISION", None)
  all_met = all(c["status"] == "SATISFIED" for c in cond_items)
  cleared = human_decided and all_met and record.get("decision") in ("APPROVED", "APPROVED WITH CONDITIONS", "APPROVED FOR A REDUCED SCOPE")

  tracker = {
      "budget_request_id": req_id,
      "decision_status": record.get("decision"),
      "conditions_total": len(cond_items),
      "conditions_satisfied": sum(1 for c in cond_items if c["status"] == "SATISFIED"),
      "gate_9_expenditure_clearance": "CLEARED FOR EXPENDITURE" if cleared else "NOT CLEARED FOR EXPENDITURE",
      "conditions": cond_items,
  }
  out_path = PROJECT_ROOT / "06_MONITORING" / "conditions" / f"{req_id}_conditions.json"
  save_json(out_path, tracker)
  log_audit_event("track_approval_conditions.py", "TRACK_CONDITIONS", req_id, tracker["gate_9_expenditure_clearance"])
  return tracker


def main() -> None:
  parser = argparse.ArgumentParser(description="Track approval conditions.")
  parser.add_argument("--records-dir", default=str(PROJECT_ROOT / "04_APPROVAL_RECORDS/pending"))
  args = parser.parse_args()
  for p in sorted(pathlib.Path(args.records_dir).glob("DR-*.json")):
    res = track_conditions(load_json(p))
    print(f"{res['budget_request_id']}: {res['gate_9_expenditure_clearance']} ({res['conditions_satisfied']}/{res['conditions_total']} conditions)")


if __name__ == "__main__":
  main()

#!/usr/bin/env python3
"""Gate 7: Validate Decision Authority against JPAIS Delegation of Authority Framework."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from common import PROJECT_ROOT, load_json, load_yaml_config, log_audit_event, save_json


def validate_authority(request: dict[str, Any]) -> dict[str, Any]:
  thresholds_cfg = load_yaml_config("authority_thresholds.yaml")
  t_cat = request.get("threshold_category", "THRESHOLD-02")
  t_info = thresholds_cfg["thresholds"].get(t_cat, thresholds_cfg["thresholds"]["THRESHOLD-02"])

  # Never assume autonomous agent approval; authority must be human
  proposed_holder = t_info["approving_authority"]
  gate_7_status = "REQUIRES HUMAN AUTHORITY CONFIRMATION"

  result = {
      "budget_request_id": request["budget_request_id"],
      "threshold_category": t_cat,
      "expenditure_category": t_info["category"],
      "monetary_ceiling": t_info["monetary_ceiling"],
      "proposed_authority_level": t_info["proposed_authority_level"],
      "required_review_functions": t_info["required_review"],
      "approving_authority": proposed_holder,
      "authority_threshold_status": t_info["status"],
      "gate_7_authority_verification": gate_7_status,
      "gate_8_executive_decision": "PENDING HUMAN DECISION",
  }
  out_path = PROJECT_ROOT / "04_APPROVAL_RECORDS" / "pending" / f"{request['budget_request_id']}_authority.json"
  save_json(out_path, result)
  log_audit_event("validate_decision_authority.py", "VALIDATE_AUTHORITY", request["budget_request_id"], gate_7_status)
  return result


def main() -> None:
  parser = argparse.ArgumentParser(description="Validate decision authority.")
  parser.add_argument(
      "--input",
      default=str(PROJECT_ROOT / "01_REQUEST_REGISTRY/request_records/synthetic_budget_requests.json"),
  )
  args = parser.parse_args()
  for rec in load_json(pathlib.Path(args.input)):
    res = validate_authority(rec)
    print(f"{res['budget_request_id']}: {res['threshold_category']} -> {res['approving_authority']}")


if __name__ == "__main__":
  main()

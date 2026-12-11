#!/usr/bin/env python3
"""Stage 1: Register budget proposals with unique IDs and initial status."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from common import PROJECT_ROOT, load_json, load_yaml_config, log_audit_event, save_json

REQUIRED_FIELDS = (
    "budget_request_id",
    "programme_id",
    "activity_id",
    "requesting_division",
    "submission_date",
    "requested_amount_idr",
    "implementation_start",
    "implementation_end",
    "requested_decision_date",
)


def register_request(request: dict[str, Any]) -> dict[str, Any]:
  cfg = load_yaml_config("governance_config.yaml")
  missing = [f for f in REQUIRED_FIELDS if f not in request or request[f] in (None, "")]
  if missing:
    raise ValueError(f"Missing required registration fields: {missing}")

  div = request["requesting_division"]
  if div not in cfg["divisions"]:
    raise ValueError(f"Unknown requesting division '{div}'.")

  if float(request["requested_amount_idr"]) < 0:
    raise ValueError("Requested amount cannot be negative.")

  registered = {
      **request,
      "division_name": cfg["divisions"][div],
      "registration_status": "UNDER REVIEW",
      "human_approval_status": "PENDING HUMAN DECISION",
      "governance_note": "PROVISIONAL: Registered by JPAIS-GAA04; not approved.",
  }
  out_path = (
      PROJECT_ROOT
      / "01_REQUEST_REGISTRY"
      / "request_records"
      / f"{request['budget_request_id']}_registered.json"
  )
  save_json(out_path, registered)
  log_audit_event(
      "register_budget_request.py",
      "REGISTER_REQUEST",
      request["budget_request_id"],
      "UNDER REVIEW",
      {"requested_amount_idr": request["requested_amount_idr"]},
  )
  return registered


def main() -> None:
  parser = argparse.ArgumentParser(description="Register JPAIS budget requests.")
  parser.add_argument(
      "--input",
      default=str(PROJECT_ROOT / "01_REQUEST_REGISTRY/request_records/synthetic_budget_requests.json"),
  )
  args = parser.parse_args()
  records = load_json(pathlib.Path(args.input))
  for rec in records:
    reg = register_request(rec)
    print(f"Registered {reg['budget_request_id']} -> {reg['registration_status']}")


if __name__ == "__main__":
  main()

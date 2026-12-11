#!/usr/bin/env python3
"""Stage 2 / Gate 1: Administrative completeness review."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from common import PROJECT_ROOT, load_json, load_yaml_config, log_audit_event, save_json


def check_completeness(request: dict[str, Any]) -> dict[str, Any]:
  cfg = load_yaml_config("governance_config.yaml")
  standard_docs = set(cfg["required_documents"]["standard"])
  submitted = set(request.get("submitted_documents", []))
  missing_standard = sorted(standard_docs - submitted)

  observations: list[str] = []
  if "Verified Price Evidence / Vendor Quotes" not in submitted:
    observations.append("Missing Verified Price Evidence / Vendor Quotes.")
  if "Risk & Compliance Self-Assessment" not in submitted:
    observations.append("Missing Risk & Compliance Self-Assessment.")
  if "Zero-Cost / Open-Source Alternatives Analysis" not in submitted:
    observations.append("Missing Zero-Cost / Open-Source Alternatives Analysis.")
  if not request.get("deliverables"):
    observations.append("No measurable deliverables defined.")

  if missing_standard:
    status = "RETURN FOR REVISION" if len(missing_standard) >= 2 else "INCOMPLETE"
    gate_1_pass = False
  elif observations:
    status = "COMPLETE WITH OBSERVATIONS"
    gate_1_pass = True
  else:
    status = "COMPLETE"
    gate_1_pass = True

  result = {
      "budget_request_id": request["budget_request_id"],
      "completeness_status": status,
      "gate_1_administrative_readiness": "PASS" if gate_1_pass else "FAIL",
      "missing_standard_documents": missing_standard,
      "observations": observations,
      "submitted_count": len(submitted),
  }
  out_path = (
      PROJECT_ROOT
      / "02_FINANCIAL_ASSESSMENT"
      / "scoring"
      / f"{request['budget_request_id']}_completeness.json"
  )
  save_json(out_path, result)
  log_audit_event(
      "check_request_completeness.py",
      "COMPLETENESS_CHECK",
      request["budget_request_id"],
      status,
      {"gate_1": result["gate_1_administrative_readiness"]},
  )
  return result


def main() -> None:
  parser = argparse.ArgumentParser(description="Check budget request completeness.")
  parser.add_argument(
      "--input",
      default=str(PROJECT_ROOT / "01_REQUEST_REGISTRY/request_records/synthetic_budget_requests.json"),
  )
  args = parser.parse_args()
  for rec in load_json(pathlib.Path(args.input)):
    res = check_completeness(rec)
    print(f"{res['budget_request_id']}: {res['completeness_status']} (Gate 1: {res['gate_1_administrative_readiness']})")


if __name__ == "__main__":
  main()

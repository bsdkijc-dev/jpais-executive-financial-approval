#!/usr/bin/env python3
"""Stage 5 / Gate 4: Financial verification and arithmetic audit."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from common import PROJECT_ROOT, load_json, log_audit_event, save_json


def evaluate_budget_proposal(request: dict[str, Any]) -> dict[str, Any]:
  items = request.get("line_items", [])
  requested_total = float(request.get("requested_amount_idr", 0))
  computed_total = 0.0
  verified_total = 0.0
  unverified_total = 0.0
  out_of_scope_total = 0.0
  arithmetic_errors: list[str] = []

  for item in items:
    qty = float(item.get("quantity", 0))
    unit_cost = float(item.get("unit_cost_idr", 0))
    line_total = float(item.get("total_cost_idr", 0))
    expected = qty * unit_cost
    if qty > 0 and abs(expected - line_total) > 0.01:
      arithmetic_errors.append(
          f"{item['item_id']}: qty({qty})*unit({unit_cost})={expected} != {line_total}"
      )
    computed_total += line_total
    if item.get("has_price_evidence"):
      verified_total += line_total
    else:
      unverified_total += line_total
    if not item.get("in_scope", True):
      out_of_scope_total += line_total

  total_mismatch = abs(computed_total - requested_total) > 0.01
  if total_mismatch:
    arithmetic_errors.append(
        f"Sum of line items ({computed_total}) != requested_amount_idr ({requested_total})"
    )

  funding_verified = request.get("funding_source_status") == "VERIFIED"
  evidence_ratio = (verified_total / computed_total) if computed_total > 0 else 0.0
  gate_4_pass = (
      not arithmetic_errors
      and funding_verified
      and evidence_ratio >= 0.5
      and out_of_scope_total == 0
  )

  result = {
      "budget_request_id": request["budget_request_id"],
      "requested_amount_idr": requested_total,
      "assessed_amount_idr": computed_total - out_of_scope_total,
      "verified_cost_evidence_idr": verified_total,
      "unverified_cost_idr": unverified_total,
      "out_of_scope_cost_idr": out_of_scope_total,
      "evidence_coverage_pct": round(evidence_ratio * 100, 2),
      "funding_source_status": request.get("funding_source_status", "NOT VERIFIED"),
      "recurring_annual_cost_idr": float(request.get("recurring_annual_cost_idr", 0)),
      "arithmetic_errors": arithmetic_errors,
      "gate_4_financial_integrity": "PASS" if gate_4_pass else "FAIL",
  }
  out_path = (
      PROJECT_ROOT
      / "02_FINANCIAL_ASSESSMENT"
      / "cost_analysis"
      / f"{request['budget_request_id']}_financial.json"
  )
  save_json(out_path, result)
  log_audit_event(
      "evaluate_budget_proposal.py",
      "FINANCIAL_VERIFICATION",
      request["budget_request_id"],
      result["gate_4_financial_integrity"],
      {"assessed_amount_idr": result["assessed_amount_idr"]},
  )
  return result


def main() -> None:
  parser = argparse.ArgumentParser(description="Verify budget arithmetic and cost evidence.")
  parser.add_argument(
      "--input",
      default=str(PROJECT_ROOT / "01_REQUEST_REGISTRY/request_records/synthetic_budget_requests.json"),
  )
  args = parser.parse_args()
  for rec in load_json(pathlib.Path(args.input)):
    res = evaluate_budget_proposal(rec)
    print(f"{res['budget_request_id']}: Assessed={res['assessed_amount_idr']:,.0f} IDR | Evidence={res['evidence_coverage_pct']}% | Gate 4={res['gate_4_financial_integrity']}")


if __name__ == "__main__":
  main()

#!/usr/bin/env python3
"""Core Deliverable E: 4-Scenario Budget Analysis Engine (Full, Reduced, Phased, Zero-Cost)."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from common import PROJECT_ROOT, load_json, log_audit_event, save_json


def compare_scenarios(request: dict[str, Any]) -> dict[str, Any]:
  req_amt = float(request.get("requested_amount_idr", 0))
  in_scope_amt = sum(float(i["total_cost_idr"]) for i in request.get("line_items", []) if i.get("in_scope", True))
  zero_viable = bool(request.get("zero_cost_option_viable", False))

  scenarios = [
      {
          "scenario_id": "Scenario A",
          "name": "Full Implementation",
          "estimated_cost_idr": req_amt,
          "cost_basis": "Requested amount",
          "scope": "Original requested scope and full deliverable set.",
          "benefits": "Full immediate capability delivery.",
          "risks": "Highest financial exposure; full upfront commitment.",
          "sustainability": "Moderate; requires full funding verification.",
      },
      {
          "scenario_id": "Scenario B",
          "name": "Reduced Scope",
          "estimated_cost_idr": round(in_scope_amt * 0.70, 0),
          "cost_basis": "Estimated (70% of verified in-scope items)",
          "scope": "Minimum necessary core deliverables only; non-essential items deferred.",
          "benefits": "Preserves essential outcomes at ~30% lower cost.",
          "risks": "Reduced auxiliary features; requires scope-cut agreement.",
          "sustainability": "High; lower capital draw.",
      },
      {
          "scenario_id": "Scenario C",
          "name": "Phased Implementation",
          "estimated_cost_idr": round(in_scope_amt * 0.50, 0),
          "cost_basis": "Estimated Phase 1 tranche (50% of in-scope items)",
          "scope": "Stage 1 milestone-gated release; Stage 2 conditional on Phase 1 verification.",
          "benefits": "Limits upfront exposure and enforces milestone accountability.",
          "risks": "Longer overall delivery timeline.",
          "sustainability": "High; milestone-gated cash flow.",
      },
      {
          "scenario_id": "Scenario D",
          "name": "Zero-Additional-Cost / Internal-Resource Alternative",
          "estimated_cost_idr": 0.0,
          "cost_basis": "Zero-additional-cost baseline",
          "scope": "Reuse existing Dell Precision 7540 / GEEKOM A8 hardware, open-source stack (Ollama, Qdrant, Neo4j), or defer non-essential spend.",
          "benefits": "Zero cash outflow; strict adherence to zero-cost-first policy.",
          "risks": "Viable only if internal capacity suffices" + (" (Viable for this request)." if zero_viable else " (Partial/limited viability for hardware/external spend)."),
          "sustainability": "Maximum financial sustainability.",
      },
  ]

  result = {
      "budget_request_id": request["budget_request_id"],
      "programme_title": request["programme_title"],
      "scenarios": scenarios,
  }
  out_path = PROJECT_ROOT / "03_DECISION_SUPPORT" / "scenarios" / f"{request['budget_request_id']}_scenarios.json"
  save_json(out_path, result)
  log_audit_event("compare_budget_scenarios.py", "COMPARE_SCENARIOS", request["budget_request_id"], "COMPLETED")
  return result


def main() -> None:
  parser = argparse.ArgumentParser(description="Generate 4-scenario budget analysis.")
  parser.add_argument(
      "--input",
      default=str(PROJECT_ROOT / "01_REQUEST_REGISTRY/request_records/synthetic_budget_requests.json"),
  )
  args = parser.parse_args()
  for rec in load_json(pathlib.Path(args.input)):
    res = compare_scenarios(rec)
    print(f"{res['budget_request_id']}: 4 scenarios generated")


if __name__ == "__main__":
  main()

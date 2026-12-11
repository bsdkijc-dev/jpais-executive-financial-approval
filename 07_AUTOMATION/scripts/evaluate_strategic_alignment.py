#!/usr/bin/env python3
"""Stage 3 / Gate 2: Strategic relevance and necessity assessment."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from common import PROJECT_ROOT, load_json, log_audit_event, save_json


def evaluate_strategic_alignment(request: dict[str, Any]) -> dict[str, Any]:
  scores = request.get("dimension_scores", {})
  align_score = int(scores.get("strategic_alignment", 0))
  necessity_score = int(scores.get("necessity_justification", 0))
  has_objective = bool(str(request.get("strategic_objective", "")).strip())
  has_deliverables = bool(request.get("deliverables"))

  gate_2_pass = align_score >= 3 and necessity_score >= 3 and has_objective and has_deliverables
  strategic_value = "High" if align_score >= 4 else ("Medium" if align_score == 3 else "Low")

  result = {
      "budget_request_id": request["budget_request_id"],
      "strategic_objective": request.get("strategic_objective", ""),
      "strategic_alignment_score": align_score,
      "necessity_score": necessity_score,
      "strategic_value_rating": strategic_value,
      "urgency": request.get("urgency", "Medium"),
      "beneficiaries_count": request.get("beneficiaries_count", 0),
      "mandatory_commitment": bool(request.get("mandatory_commitment", False)),
      "gate_2_strategic_necessity": "PASS" if gate_2_pass else "FAIL",
  }
  out_path = (
      PROJECT_ROOT
      / "02_FINANCIAL_ASSESSMENT"
      / "scoring"
      / f"{request['budget_request_id']}_strategic.json"
  )
  save_json(out_path, result)
  log_audit_event(
      "evaluate_strategic_alignment.py",
      "STRATEGIC_ASSESSMENT",
      request["budget_request_id"],
      result["gate_2_strategic_necessity"],
      {"strategic_value": strategic_value},
  )
  return result


def main() -> None:
  parser = argparse.ArgumentParser(description="Evaluate strategic alignment.")
  parser.add_argument(
      "--input",
      default=str(PROJECT_ROOT / "01_REQUEST_REGISTRY/request_records/synthetic_budget_requests.json"),
  )
  args = parser.parse_args()
  for rec in load_json(pathlib.Path(args.input)):
    res = evaluate_strategic_alignment(rec)
    print(f"{res['budget_request_id']}: Strategic={res['strategic_value_rating']} (Gate 2: {res['gate_2_strategic_necessity']})")


if __name__ == "__main__":
  main()

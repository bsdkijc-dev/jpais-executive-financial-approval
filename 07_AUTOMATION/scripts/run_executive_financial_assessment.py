#!/usr/bin/env python3
"""Master Orchestrator: Runs the complete 11-stage JPAIS-GAA04 Executive Financial Assessment."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from calculate_executive_score import calculate_executive_score
from check_request_completeness import check_completeness
from common import PROJECT_ROOT, load_json, log_audit_event, save_json
from compare_budget_scenarios import compare_scenarios
from detect_financial_red_flags import detect_red_flags
from evaluate_budget_proposal import evaluate_budget_proposal
from evaluate_strategic_alignment import evaluate_strategic_alignment
from generate_approval_record import generate_approval_record
from generate_executive_decision_brief import generate_decision_brief
from generate_financial_dashboard_data import build_dashboard_data
from prioritise_budget_requests import prioritise_requests
from register_budget_request import register_request
from track_approval_conditions import track_conditions
from validate_decision_authority import validate_authority


def determine_recommendation(
    completeness: dict[str, Any],
    strategic: dict[str, Any],
    financial: dict[str, Any],
    score: dict[str, Any],
    red_flags: list[dict[str, Any]],
) -> tuple[str, float, list[str]]:
  critical_flags = [f for f in red_flags if f["severity"] == "CRITICAL"]
  high_flags = [f for f in red_flags if f["severity"] == "HIGH"]
  conditions: list[str] = []

  if completeness["gate_1_administrative_readiness"] == "FAIL":
    return "RETURN FOR REVISION", 0.0, ["Submit all missing standard governance documents."]
  if critical_flags:
    return "DO NOT RECOMMEND", 0.0, [f"Resolve critical red flag: {f['description']}" for f in critical_flags]
  if strategic["gate_2_strategic_necessity"] == "FAIL":
    return "RECOMMEND DEFERRAL", 0.0, ["Re-align proposal with approved JPAIS strategic objectives."]
  if financial["gate_4_financial_integrity"] == "FAIL":
    conditions.append("Provide verified vendor quotes for all unverified line items.")
    conditions.append("Remove out-of-scope items and correct arithmetic.")
    return "RETURN FOR REVISION", financial["assessed_amount_idr"], conditions

  w_score = score["weighted_score"]
  if w_score >= 85 and not high_flags and not completeness["observations"]:
    conditions.append("Maintain milestone-based delivery verification before final payment.")
    return "RECOMMEND APPROVAL", financial["assessed_amount_idr"], conditions
  if w_score >= 70:
    for obs in completeness["observations"]:
      conditions.append(obs)
    for hf in high_flags:
      conditions.append(hf["required_action"])
    if not conditions:
      conditions.append("Verify delivery acceptance criteria prior to expenditure release.")
    return "RECOMMEND APPROVAL WITH CONDITIONS", financial["assessed_amount_idr"], conditions
  return "RECOMMEND REDUCED-SCOPE APPROVAL", round(financial["assessed_amount_idr"] * 0.70, 0), ["Adopt Scenario B (Reduced Scope) or Scenario D (Zero-Cost)."]


def run_pipeline(input_path: pathlib.Path) -> dict[str, Any]:
  requests = load_json(input_path)
  assessments: list[dict[str, Any]] = []

  for req in requests:
    reg = register_request(req)
    comp = check_completeness(reg)
    strat = evaluate_strategic_alignment(reg)
    fin = evaluate_budget_proposal(reg)
    score = calculate_executive_score(reg)
    flags = detect_red_flags(reg, requests)
    scenarios = compare_scenarios(reg)
    auth = validate_authority(reg)
    rec_label, rec_amt, conditions = determine_recommendation(comp, strat, fin, score, flags)

    assessment = {
        "request": reg,
        "completeness": comp,
        "strategic": strat,
        "financial": fin,
        "score": score,
        "red_flags": flags,
        "scenarios": scenarios,
        "authority": auth,
        "recommendation": rec_label,
        "recommended_amount_idr": rec_amt,
        "conditions": conditions,
    }
    assessments.append(assessment)

  bundle_path = PROJECT_ROOT / "03_DECISION_SUPPORT" / "recommendations" / "assessment_bundle.json"
  save_json(bundle_path, assessments)

  priorities = prioritise_requests(assessments)
  for item in assessments:
    generate_decision_brief(item)
    record = generate_approval_record(item)
    track_conditions(record)

  dashboard = build_dashboard_data(assessments, priorities)
  log_audit_event("run_executive_financial_assessment.py", "RUN_FULL_PIPELINE", "PORTFOLIO", "COMPLETED", {"requests": len(assessments)})
  return {"assessments": assessments, "priorities": priorities, "dashboard": dashboard}


def main() -> None:
  parser = argparse.ArgumentParser(description="Run full JPAIS-GAA04 Executive Financial Assessment.")
  parser.add_argument(
      "--input",
      default=str(PROJECT_ROOT / "01_REQUEST_REGISTRY/request_records/synthetic_budget_requests.json"),
  )
  args = parser.parse_args()
  result = run_pipeline(pathlib.Path(args.input))
  print(f"Pipeline completed for {len(result['assessments'])} requests. All outputs generated.")


if __name__ == "__main__":
  main()

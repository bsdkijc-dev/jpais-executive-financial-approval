#!/usr/bin/env python3
"""Core Deliverable B: Executive Financial Scoring Engine (0-5 scale, 100-pt weighted)."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from common import PROJECT_ROOT, load_json, load_yaml_config, log_audit_event, save_json


def calculate_executive_score(request: dict[str, Any]) -> dict[str, Any]:
  rubric = load_yaml_config("scoring_rubric.yaml")
  max_criterion = rubric["scale"]["max"]
  raw_scores = request.get("dimension_scores", {})

  breakdown: list[dict[str, Any]] = []
  weighted_total = 0.0
  for dim in rubric["dimensions"]:
    dim_id = dim["id"]
    score = float(raw_scores.get(dim_id, 0))
    if score < 0 or score > max_criterion:
      raise ValueError(f"Score for {dim_id} must be between 0 and {max_criterion}.")
    weight = float(dim["weight"])
    contribution = (score * weight) / max_criterion
    weighted_total += contribution
    breakdown.append({
        "dimension_id": dim_id,
        "dimension_name": dim["name"],
        "score": score,
        "weight": weight,
        "weighted_points": round(contribution, 2),
    })

  weighted_total = round(weighted_total, 2)
  band_label = "Not recommended in current form"
  advisory_action = "DO NOT RECOMMEND"
  for band in rubric["thresholds"]["bands"]:
    if band["min"] <= weighted_total <= band["max"]:
      band_label = band["label"]
      advisory_action = band["advisory_action"]
      break

  result = {
      "budget_request_id": request["budget_request_id"],
      "weighted_score": weighted_total,
      "interpretation_band": band_label,
      "score_advisory_action": advisory_action,
      "threshold_status": rubric["thresholds"]["status"],
      "advisory_disclaimer": "Scoring is advisory only; mandatory gates and human authority override.",
      "dimension_breakdown": breakdown,
  }
  out_path = (
      PROJECT_ROOT
      / "02_FINANCIAL_ASSESSMENT"
      / "scoring"
      / f"{request['budget_request_id']}_score.json"
  )
  save_json(out_path, result)
  log_audit_event(
      "calculate_executive_score.py",
      "CALCULATE_SCORE",
      request["budget_request_id"],
      advisory_action,
      {"weighted_score": weighted_total},
  )
  return result


def main() -> None:
  parser = argparse.ArgumentParser(description="Calculate weighted executive financial score.")
  parser.add_argument(
      "--input",
      default=str(PROJECT_ROOT / "01_REQUEST_REGISTRY/request_records/synthetic_budget_requests.json"),
  )
  args = parser.parse_args()
  for rec in load_json(pathlib.Path(args.input)):
    res = calculate_executive_score(rec)
    print(f"{res['budget_request_id']}: Score={res['weighted_score']}/100 ({res['interpretation_band']})")


if __name__ == "__main__":
  main()

#!/usr/bin/env python3
"""Core Deliverable D: Multi-Criteria Financial Prioritisation Engine."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from common import PROJECT_ROOT, load_json, log_audit_event, save_json


def prioritise_requests(assessments: list[dict[str, Any]]) -> list[dict[str, Any]]:
  prioritised: list[dict[str, Any]] = []
  for item in assessments:
    req = item["request"]
    score = item["score"]["weighted_score"]
    flags = item["red_flags"]
    critical_flags = [f for f in flags if f["severity"] == "CRITICAL"]
    high_flags = [f for f in flags if f["severity"] == "HIGH"]

    if critical_flags:
      risk_tier = "CRITICAL"
    elif high_flags:
      risk_tier = "HIGH"
    elif flags:
      risk_tier = "MEDIUM"
    else:
      risk_tier = "LOW"

    if req.get("mandatory_commitment") and not critical_flags:
      category = "Mandatory Institutional Commitment"
      tier_rank = 1
    elif score >= 85 and risk_tier in ("LOW", "MEDIUM"):
      category = "Critical Enabling Investment"
      tier_rank = 2
    elif score >= 70 and risk_tier != "CRITICAL":
      category = "High-Value Discretionary Programme"
      tier_rank = 3
    elif score >= 55 and risk_tier != "CRITICAL":
      category = "Deferrable Activity"
      tier_rank = 4
    else:
      category = "Low-Priority / Unready Proposal"
      tier_rank = 5

    prioritised.append({
        "budget_request_id": req["budget_request_id"],
        "programme": req["programme_title"],
        "requested_budget_idr": req["requested_amount_idr"],
        "strategic_value": item["strategic"]["strategic_value_rating"],
        "urgency": req.get("urgency", "Medium"),
        "feasibility": "High" if req.get("dimension_scores", {}).get("programme_technical_feasibility", 0) >= 4 else "Medium",
        "risk": risk_tier,
        "weighted_score": score,
        "priority_category": category,
        "tier_rank": tier_rank,
        "recommendation": item["recommendation"],
        "funding_note": "Priority ranking is advisory; higher rank does not auto-fund.",
    })

  prioritised.sort(key=lambda x: (x["tier_rank"], -x["weighted_score"]))
  out_path = PROJECT_ROOT / "03_DECISION_SUPPORT" / "recommendations" / "priority_ranking.json"
  save_json(out_path, prioritised)
  log_audit_event("prioritise_budget_requests.py", "PRIORITISE_PORTFOLIO", "PORTFOLIO", "COMPLETED", {"count": len(prioritised)})
  return prioritised


def main() -> None:
  parser = argparse.ArgumentParser(description="Prioritise assessed budget requests.")
  parser.add_argument("--assessment-bundle", default=str(PROJECT_ROOT / "03_DECISION_SUPPORT/recommendations/assessment_bundle.json"))
  args = parser.parse_args()
  bundle = load_json(pathlib.Path(args.assessment_bundle))
  ranked = prioritise_requests(bundle)
  for r in ranked:
    print(f"[Tier {r['tier_rank']}] {r['budget_request_id']} | {r['priority_category']} | {r['recommendation']}")


if __name__ == "__main__":
  main()

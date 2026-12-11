#!/usr/bin/env python3
"""Core Deliverable F: Automated 18-rule Financial Red-Flag Detection Engine."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from common import PROJECT_ROOT, load_json, load_yaml_config, log_audit_event, save_json

VAGUE_KEYWORDS = ("misc", "miscellaneous", "other", "general", "sundry", "tbd")


def detect_red_flags(
    request: dict[str, Any],
    all_requests: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
  rules_cfg = {r["id"]: r for r in load_yaml_config("red_flag_rules.yaml")["rules"]}
  findings: list[dict[str, Any]] = []
  req_id = request["budget_request_id"]

  def add_flag(rule_id: str, evidence: str, fin_imp: str, risk_imp: str) -> None:
    rule = rules_cfg[rule_id]
    findings.append({
        "finding_id": f"{req_id}-{rule_id}",
        "budget_request_id": req_id,
        "rule_id": rule_id,
        "description": rule["name"],
        "severity": rule["severity"],
        "evidence": evidence,
        "financial_implications": fin_imp,
        "risk_implications": risk_imp,
        "required_action": rule["required_action"],
        "responsible_function": rule["responsible_function"],
        "resolution_status": "OPEN",
    })

  items = request.get("line_items", [])
  seen_desc: set[str] = set()
  for item in items:
    desc = str(item.get("description", "")).strip()
    norm_desc = desc.lower()
    if norm_desc in seen_desc:
      add_flag("RF-01", f"Duplicate line item description: '{desc}'", "Potential double-counting.", "Budget inflation.")
    seen_desc.add(norm_desc)

    if not item.get("has_price_evidence"):
      add_flag("RF-04", f"Line item {item['item_id']} ('{desc}') lacks price evidence.", f"Unverified {item['total_cost_idr']:,.0f} IDR.", "Cost overestimation risk.")
    if any(kw in norm_desc for kw in VAGUE_KEYWORDS):
      add_flag("RF-05", f"Vague description in {item['item_id']}: '{desc}'.", "Unclear expenditure scope.", "Auditability gap.")
    if float(item.get("quantity", 0)) <= 0:
      add_flag("RF-06", f"Unclear/zero quantity in {item['item_id']}.", "Unit rate cannot be verified.", "Control weakness.")
    if item.get("is_recurring") and not request.get("open_source_alternative_evaluated"):
      add_flag("RF-16", f"Recurring item {item['item_id']} without zero-cost/open-source evaluation.", f"Ongoing {item['total_cost_idr']:,.0f} IDR commitment.", "Violates zero-cost-first principle.")
    if not item.get("in_scope", True):
      add_flag("RF-18", f"Out-of-scope item {item['item_id']}: '{desc}'.", f"Misallocated {item['total_cost_idr']:,.0f} IDR.", "Scope creep / misuse of funds.")

  if all_requests:
    same_act = [r["budget_request_id"] for r in all_requests if r.get("activity_id") == request.get("activity_id") and r["budget_request_id"] != req_id]
    if same_act:
      add_flag("RF-07", f"Activity {request.get('activity_id')} also appears in {same_act}.", "Potential duplicate funding.", "Double-budgeting risk.")

  if not request.get("deliverables"):
    add_flag("RF-08", "Deliverables list is empty.", "Expenditure unlinked to measurable outputs.", "Zero output accountability.")

  if request.get("requested_decision_date", "") < request.get("submission_date", "") or request.get("implementation_end", "") < request.get("implementation_start", ""):
    add_flag("RF-09", "Inconsistent submission, decision, or implementation dates.", "Timeline feasibility compromised.", "Retroactive approval risk.")

  if request.get("funding_source_status") != "VERIFIED":
    add_flag("RF-10", f"Funding source '{request.get('proposed_funding_source')}' has status {request.get('funding_source_status')}.", f"Unfunded {request.get('requested_amount_idr', 0):,.0f} IDR exposure.", "Unbacked commitment.")

  if request.get("pre_committed"):
    add_flag("RF-11", "Expenditure marked as pre-committed before executive approval.", "Unauthorised financial obligation.", "Governance breach.")

  prior = float(request.get("prior_approved_budget_idr") or 0)
  req_amt = float(request.get("requested_amount_idr") or 0)
  if prior > 0 and req_amt > prior * 1.25:
    add_flag("RF-12", f"Requested {req_amt:,.0f} IDR exceeds prior baseline {prior:,.0f} IDR by >25%.", f"Increase of {req_amt - prior:,.0f} IDR.", "Unexplained cost escalation.")

  if request.get("conflict_of_interest_declared"):
    add_flag("RF-13", "Conflict of interest flagged on request.", "Impaired objectivity.", "Integrity and compliance risk.")

  if "unspecified" in str(request.get("procurement_method", "")).lower():
    add_flag("RF-14", f"Procurement method '{request.get('procurement_method')}' is unspecified.", "Non-competitive procurement risk.", "Compliance exposure.")

  if not request.get("acceptance_criteria_defined"):
    add_flag("RF-15", "Delivery acceptance criteria not defined.", "Payment without verified delivery.", "Value-for-money loss.")

  out_path = PROJECT_ROOT / "05_RISK_INTELLIGENCE" / "red_flags" / f"{req_id}_red_flags.json"
  save_json(out_path, findings)
  log_audit_event(
      "detect_financial_red_flags.py",
      "DETECT_RED_FLAGS",
      req_id,
      "FLAGGED" if findings else "CLEAN",
      {"flag_count": len(findings)},
  )
  return findings


def main() -> None:
  parser = argparse.ArgumentParser(description="Detect financial red flags.")
  parser.add_argument(
      "--input",
      default=str(PROJECT_ROOT / "01_REQUEST_REGISTRY/request_records/synthetic_budget_requests.json"),
  )
  args = parser.parse_args()
  records = load_json(pathlib.Path(args.input))
  for rec in records:
    flags = detect_red_flags(rec, records)
    print(f"{rec['budget_request_id']}: {len(flags)} red flag(s) detected")


if __name__ == "__main__":
  main()

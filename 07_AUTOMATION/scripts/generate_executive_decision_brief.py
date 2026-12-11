#!/usr/bin/env python3
"""Core Deliverable A: Generate Executive Decision Briefs (Markdown) with blank Human Approval Record."""

from __future__ import annotations

import argparse
import pathlib
from typing import Any
from common import PROJECT_ROOT, load_json, log_audit_event


def generate_decision_brief(assessment: dict[str, Any]) -> pathlib.Path:
  req = assessment["request"]
  comp = assessment["completeness"]
  strat = assessment["strategic"]
  fin = assessment["financial"]
  score = assessment["score"]
  flags = assessment["red_flags"]
  scenarios = assessment["scenarios"]["scenarios"]
  auth = assessment["authority"]
  rec = assessment["recommendation"]
  conditions = assessment["conditions"]

  req_id = req["budget_request_id"]
  synth_tag = " [SYNTHETIC DEMO]" if req.get("is_synthetic") else ""
  risk_summary = ", ".join(f"{f['rule_id']} ({f['severity']})" for f in flags) if flags else "No critical or high red flags detected."

  lines = [
      f"# Executive Financial Decision Brief — {req_id}{synth_tag}",
      "",
      f"**Status:** UNDER REVIEW — PENDING HUMAN DECISION | **Agent:** JPAIS-GAA04 v1.0",
      "",
      "## A. Executive Decision Brief",
      f"- **Budget Request ID:** {req_id}",
      f"- **Programme / Activity Title:** {req['programme_title']}",
      f"- **Requesting Division:** {req['requesting_division']} ({req.get('division_name', '')})",
      f"- **Requested Amount:** IDR {req['requested_amount_idr']:,.0f}",
      f"- **Assessed Amount (In-Scope):** IDR {fin['assessed_amount_idr']:,.0f}",
      f"- **Proposed Funding Source:** {req['proposed_funding_source']} ({req['funding_source_status']})",
      f"- **Implementation Period:** {req['implementation_start']} to {req['implementation_end']}",
      f"- **Strategic Objective:** {req.get('strategic_objective', '')}",
      f"- **Requested Executive Decision:** Authorisation of proposed expenditure ({auth['threshold_category']})",
      f"- **Overall Assessment Status:** {comp['completeness_status']} | Weighted Score: {score['weighted_score']}/100 (Advisory)",
      "",
      "## B. The Decision in One Minute",
      f"1. **What is being requested?** {req['programme_title']} ({req['expenditure_category']}).",
      f"2. **Why is it needed?** {req.get('strategic_objective', '')}",
      f"3. **How much will it cost?** IDR {req['requested_amount_idr']:,.0f} requested (IDR {fin['verified_cost_evidence_idr']:,.0f} supported by price evidence).",
      f"4. **What will JPAIS receive?** " + ("; ".join(d["description"] for d in req.get("deliverables", [])) or "No measurable deliverables specified."),
      "5. **What happens if not approved?** Activity is deferred or pursued via Scenario D (Zero-Additional-Cost internal/open-source option).",
      f"6. **What are the main risks?** {risk_summary}",
      f"7. **What decision is recommended?** **{rec}**",
      "",
      "## C. Strategic Justification",
      f"- **Strategic Alignment Score:** {strat['strategic_alignment_score']}/5 ({strat['strategic_value_rating']})",
      f"- **Necessity Score:** {strat['necessity_score']}/5 | **Urgency:** {strat['urgency']} | **Mandatory Commitment:** {strat['mandatory_commitment']}",
      "",
      "## D. Financial Analysis",
      f"- **Requested Amount:** IDR {fin['requested_amount_idr']:,.0f}",
      f"- **Assessed Amount:** IDR {fin['assessed_amount_idr']:,.0f}",
      f"- **Verified Cost Evidence:** IDR {fin['verified_cost_evidence_idr']:,.0f} ({fin['evidence_coverage_pct']}%)",
      f"- **Out-of-Scope Cost:** IDR {fin['out_of_scope_cost_idr']:,.0f}",
      f"- **Recurring Annual Cost:** IDR {fin['recurring_annual_cost_idr']:,.0f}",
      f"- **Gate 4 (Financial Integrity):** {fin['gate_4_financial_integrity']}",
      "",
      "## E. Value-for-Money & Scenario Comparison",
      "| Scenario | Estimated Cost (IDR) | Scope Summary |",
      "| :--- | ---: | :--- |",
  ]
  for sc in scenarios:
    lines.append(f"| {sc['scenario_id']}: {sc['name']} | {sc['estimated_cost_idr']:,.0f} | {sc['scope']} |")

  lines.extend([
      "",
      "## F. Risk, Compliance & Red Flags",
      f"- **Total Red Flags:** {len(flags)}",
  ])
  for f in flags:
    lines.append(f"  - **[{f['severity']}] {f['finding_id']} ({f['description']}):** {f['evidence']} *Action:* {f['required_action']}")

  lines.extend([
      "",
      "## G. Executive Recommendation & Proposed Conditions",
      f"- **Recommendation:** **{rec}**",
      f"- **Authority Verification (Gate 7):** {auth['approving_authority']} ({auth['authority_threshold_status']})",
  ])
  for c in conditions:
    lines.append(f"- Condition: {c}")

  lines.extend([
      "",
      "## H. Approval Record (For Authorised Human Decision-Maker Only)",
      "| Field | Entry |",
      "| :--- | :--- |",
      "| **Decision** | [ ] APPROVED  [ ] APPROVED WITH CONDITIONS  [ ] REDUCED SCOPE  [ ] DEFERRED  [ ] RETURNED  [ ] NOT APPROVED |",
      "| **Approved Amount (IDR)** | ________________________________________ |",
      "| **Conditions** | ________________________________________ |",
      "| **Decision Rationale** | ________________________________________ |",
      "| **Authorised Decision-Maker** | ________________________________________ |",
      "| **Date** | ________________________________________ |",
      "| **Signature / Electronic Record** | ________________________________________ |",
      "| **Reference Number** | ________________________________________ |",
  ])

  out_path = PROJECT_ROOT / "03_DECISION_SUPPORT" / "executive_briefs" / f"{req_id}_executive_brief.md"
  out_path.parent.mkdir(parents=True, exist_ok=True)
  out_path.write_text("\n".join(lines), encoding="utf-8")
  log_audit_event("generate_executive_decision_brief.py", "GENERATE_BRIEF", req_id, "GENERATED", {"path": str(out_path.name)})
  return out_path


def main() -> None:
  parser = argparse.ArgumentParser(description="Generate executive decision briefs.")
  parser.add_argument("--assessment-bundle", default=str(PROJECT_ROOT / "03_DECISION_SUPPORT/recommendations/assessment_bundle.json"))
  args = parser.parse_args()
  for item in load_json(pathlib.Path(args.assessment_bundle)):
    p = generate_decision_brief(item)
    print(f"Generated brief: {p.name}")


if __name__ == "__main__":
  main()

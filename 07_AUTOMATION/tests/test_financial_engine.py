"""Unit tests for JPAIS-GAA04 Executive Financial Approval Automation Engine."""

from __future__ import annotations

import pathlib
import sys

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from calculate_executive_score import calculate_executive_score
from check_request_completeness import check_completeness
from common import PROJECT_ROOT, load_json
from compare_budget_scenarios import compare_scenarios
from detect_financial_red_flags import detect_red_flags
from evaluate_budget_proposal import evaluate_budget_proposal
from run_executive_financial_assessment import run_pipeline


def test_synthetic_dataset_runs_end_to_end() -> None:
  input_path = PROJECT_ROOT / "01_REQUEST_REGISTRY" / "request_records" / "synthetic_budget_requests.json"
  result = run_pipeline(input_path)
  assert len(result["assessments"]) == 5
  assert len(result["priorities"]) == 5
  assert result["dashboard"]["panel_1_budget_request_overview"]["total_requests"] == 5
  assert result["dashboard"]["panel_1_budget_request_overview"]["approved"] == 0


def test_never_autonomously_approves() -> None:
  input_path = PROJECT_ROOT / "01_REQUEST_REGISTRY" / "request_records" / "synthetic_budget_requests.json"
  run_pipeline(input_path)
  pending_dir = PROJECT_ROOT / "04_APPROVAL_RECORDS" / "pending"
  records = list(pending_dir.glob("DR-*.json"))
  assert len(records) == 5
  for rec_path in records:
    rec = load_json(rec_path)
    assert rec["decision"] == "PENDING HUMAN DECISION"
    assert rec["approved_amount_idr"] is None
    assert rec["gate_9_expenditure_clearance"] == "NOT CLEARED FOR EXPENDITURE"


def test_weighted_score_calculation() -> None:
  sample = {
      "budget_request_id": "TEST-SCORE-01",
      "dimension_scores": {
          "strategic_alignment": 5,
          "necessity_justification": 5,
          "programme_technical_feasibility": 5,
          "cost_reasonableness": 5,
          "value_for_money": 5,
          "expected_outputs_outcomes": 5,
          "financial_sustainability": 5,
          "legal_compliance_risk": 5,
          "documentation_completeness": 5,
      },
  }
  res = calculate_executive_score(sample)
  assert res["weighted_score"] == 100.0
  assert res["interpretation_band"] == "Strong proposal"


def test_red_flag_and_gate_detection_on_bad_request() -> None:
  input_path = PROJECT_ROOT / "01_REQUEST_REGISTRY" / "request_records" / "synthetic_budget_requests.json"
  records = load_json(input_path)
  bad_req = [r for r in records if r["budget_request_id"] == "SYNTH-BR-2026-003"][0]
  comp = check_completeness(bad_req)
  fin = evaluate_budget_proposal(bad_req)
  flags = detect_red_flags(bad_req, records)
  assert comp["gate_1_administrative_readiness"] == "FAIL"
  assert fin["gate_4_financial_integrity"] == "FAIL"
  assert any(f["severity"] == "CRITICAL" for f in flags)
  assert any(f["rule_id"] == "RF-18" for f in flags)


def test_four_scenarios_generated() -> None:
  input_path = PROJECT_ROOT / "01_REQUEST_REGISTRY" / "request_records" / "synthetic_budget_requests.json"
  records = load_json(input_path)
  res = compare_scenarios(records[0])
  assert len(res["scenarios"]) == 4
  assert res["scenarios"][3]["estimated_cost_idr"] == 0.0

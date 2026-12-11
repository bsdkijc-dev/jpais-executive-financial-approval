#!/usr/bin/env python3
"""JPAIS Executive Financial Approval Dashboard v1.0 (Local-First Streamlit)."""

import json
import pathlib
import sqlite3
import pandas as pd
import streamlit as st

DASH_DIR = pathlib.Path(__file__).resolve().parent
DB_PATH = DASH_DIR / "jpais_financial_approval.db"
JSON_PATH = DASH_DIR / "dashboard_data.json"

st.set_page_config(page_title="JPAIS Executive Financial Approval Dashboard", layout="wide")
st.title("JPAIS Executive Financial Approval Intelligence Dashboard v1.0")
st.caption("Local-First | Human-in-Command | Synthetic Demonstration Data (PROVISIONAL)")

if not JSON_PATH.exists() or not DB_PATH.exists():
  st.error("Dashboard data not found. Run `python3 07_AUTOMATION/scripts/run_executive_financial_assessment.py` first.")
  st.stop()

data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
conn = sqlite3.connect(str(DB_PATH))
df = pd.read_sql_query("SELECT * FROM budget_requests", conn)
conn.close()

# Panel 1: Budget Request Overview
st.header("Panel 1 — Budget Request Overview")
p1 = data["panel_1_budget_request_overview"]
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Requests", p1["total_requests"])
c2.metric("Under Review", p1["under_review"])
c3.metric("Awaiting Decision", p1["awaiting_decision"])
c4.metric("Approved", p1["approved"])
c5.metric("Returned for Revision", p1["returned_for_revision"])

# Panel 2: Financial Overview
st.header("Panel 2 — Financial Overview")
p2 = data["panel_2_financial_overview"]
f1, f2, f3, f4 = st.columns(4)
f1.metric("Total Requested (IDR)", f"{p2['total_requested_idr']:,.0f}")
f2.metric("Total Assessed (IDR)", f"{p2['total_assessed_idr']:,.0f}")
f3.metric("Total Approved (IDR)", str(p2["total_approved_idr"]))
f4.metric("Unfunded Requests", p2["unfunded_requests"])

# Panel 3: Strategic Priority
st.header("Panel 3 — Strategic Priority")
p3 = data["panel_3_strategic_priority"]
st.json(p3)

# Panel 4: Risk Overview
st.header("Panel 4 — Risk Overview")
p4 = data["panel_4_risk_overview"]
r1, r2, r3, r4 = st.columns(4)
r1.metric("Critical Financial Risks", p4["critical_financial_risks"])
r2.metric("High-Risk Requests", p4["high_risk_requests"])
r3.metric("Unresolved Red Flags", p4["unresolved_red_flags"])
r4.metric("Outstanding Conditions", p4["outstanding_approval_conditions"])

# Panel 5: Executive Decision Queue
st.header("Panel 5 — Executive Decision Queue")
st.dataframe(pd.DataFrame(data["panel_5_executive_decision_queue"]), use_container_width=True)

# Panel 6: Programme Performance
st.header("Panel 6 — Programme Performance")
st.json(data["panel_6_programme_performance"])

# Panel 7: Governance Compliance
st.header("Panel 7 — Governance Compliance")
st.json(data["panel_7_governance_compliance"])

st.subheader("Registered Budget Requests (SQLite)")
st.dataframe(df, use_container_width=True)

"""Shared utilities, configuration loaders, and audit logger for JPAIS-GAA04."""

from __future__ import annotations

import datetime
import json
import pathlib
from typing import Any
import yaml

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[2]
CONFIG_DIR = PROJECT_ROOT / "07_AUTOMATION" / "config"
AUDIT_LOG_PATH = PROJECT_ROOT / "07_AUTOMATION" / "audit_logs" / "audit_trail.jsonl"


def load_yaml_config(filename: str) -> dict[str, Any]:
  path = CONFIG_DIR / filename
  with path.open("r", encoding="utf-8") as fh:
    return yaml.safe_load(fh)


def log_audit_event(
    script_name: str,
    action: str,
    budget_request_id: str,
    status: str,
    details: dict[str, Any] | None = None,
) -> None:
  AUDIT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
  entry = {
      "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
      "agent_id": "JPAIS-GAA04",
      "script": script_name,
      "action": action,
      "budget_request_id": budget_request_id,
      "status": status,
      "details": details or {},
  }
  with AUDIT_LOG_PATH.open("a", encoding="utf-8") as fh:
    fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def load_json(path: pathlib.Path) -> Any:
  with path.open("r", encoding="utf-8") as fh:
    return json.load(fh)


def save_json(path: pathlib.Path, data: Any) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  with path.open("w", encoding="utf-8") as fh:
    json.dump(data, fh, indent=2, ensure_ascii=False)

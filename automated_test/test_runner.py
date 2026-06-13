import json
import os
import sys
import time
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

try:
    from tests_auth import run_auth_tests
    from tests_injection import run_injection_tests
    from tests_rate_limit import run_rate_limit_tests
    from tests_code_scan import run_code_scan
except ImportError as exc:
    raise SystemExit(f"Failed to import test modules: {exc}")

INPUT_PATH = os.path.join(os.path.dirname(SCRIPT_DIR), "input.json")
ENDPOINT_LIST_PATH = os.path.join(SCRIPT_DIR, "endpoint_list.json")
REPORT_PATH = os.path.join(SCRIPT_DIR, "report.json")
SAVEPOINT_PATH = os.path.join(SCRIPT_DIR, "savepoint.json")


def load_input(input_path=None):
    path = input_path or INPUT_PATH
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"input.json not found at {path}. Create it with baseUrl and role tokens."
        )
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_endpoints():
    with open(ENDPOINT_LIST_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_report(report, path=REPORT_PATH):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)


def save_savepoint(state, path=SAVEPOINT_PATH):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def main():
    try:
        config = load_input()
    except FileNotFoundError as exc:
        print("ERROR:", exc)
        print("Create input.json at the workspace root before running tests.")
        return

    endpoints = load_endpoints()
    base_url = config.get("baseUrl")
    if not base_url:
        raise ValueError("baseUrl is required in input.json")

    report = []
    start_ts = datetime.utcnow().isoformat() + "Z"
    print(f"Loaded baseUrl={base_url}")
    print(f"Discovered {len(endpoints)} endpoints")

    report.extend(run_code_scan())
    report.extend(run_auth_tests(base_url, endpoints, config))
    report.extend(run_injection_tests(base_url, endpoints, config))
    report.extend(run_rate_limit_tests(base_url, endpoints, config))

    save_report(report)
    save_savepoint({"last_run": start_ts, "tests_executed": len(report)})
    print(f"Report written to {REPORT_PATH}")


if __name__ == "__main__":
    main()

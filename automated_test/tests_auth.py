import json
import os
import subprocess
import sys
import time
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def run_curl(method, url, headers=None, data=None, timeout=10):
    cmd = ["curl", "-s", "-X", method, url, "-H", "Content-Type: application/json", "--max-time", str(timeout), "-w", "\n%{http_code} %{time_total}\n"]
    if headers:
        for k, v in headers.items():
            cmd += ["-H", f"{k}: {v}"]
    if data is not None:
        cmd += ["-d", json.dumps(data)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    output = proc.stdout.strip().splitlines()
    if not output:
        return None, None, None
    status_line = output[-1].strip()
    body = "\n".join(output[:-1])
    parts = status_line.split()
    status = int(parts[0]) if parts else None
    time_taken = float(parts[1]) if len(parts) > 1 else None
    return status, time_taken, body


def make_request(base_url, endpoint, auth_header=None):
    url = base_url.rstrip("/") + endpoint["path"]
    headers = {"Accept": "application/json"}
    if auth_header:
        headers.update(auth_header)

    data = None
    if endpoint["method"] in ["POST", "PUT", "PATCH"]:
        if endpoint["path"] == "/auth/login":
            data = {"identifier": "test@example.com", "password": "password123"}
        elif endpoint["path"] == "/auth/signup":
            data = {"full_name": "Test User", "email": "test+scanner@example.com", "mobile": "9999999999", "password": "Password123!"}
        else:
            data = {"dummy": "data"}

    return run_curl(endpoint["method"], url, headers=headers, data=data)


def run_auth_tests(base_url, endpoints, config):
    results = []
    roles = {k: v for k, v in config.items() if k != "baseUrl"}
    now = datetime.utcnow().isoformat() + "Z"

    for endpoint in endpoints:
        if endpoint["auth_type"] == "none":
            continue

        if not endpoint.get("safe", False):
            note = "Protected endpoint but marked unsafe for non-destructive scanning; skipped auth bypass tests."
            results.append({
                "endpoint": endpoint["path"],
                "method": endpoint["method"],
                "role": "n/a",
                "status": "skipped",
                "expected_status": "401/4xx",
                "finding": False,
                "severity": "low",
                "response_time_ms": None,
                "test_category": "auth_bypass",
                "note": note,
                "timestamp": now
            })
            continue

        # missing auth header
        status, time_taken, body = make_request(base_url, endpoint, auth_header={})
        results.append({
            "endpoint": endpoint["path"],
            "method": endpoint["method"],
            "role": "anonymous",
            "status": status,
            "expected_status": "401/4xx",
            "finding": status is not None and 200 <= status < 300,
            "severity": "high" if status and 200 <= status < 300 else "info",
            "response_time_ms": round(time_taken * 1000, 1) if time_taken else None,
            "test_category": "auth_bypass",
            "note": "Missing auth header test",
            "timestamp": now
        })

        # malformed bearer token test for bearer endpoints
        if endpoint["auth_type"] == "bearer":
            status, time_taken, body = make_request(base_url, endpoint, auth_header={"Authorization": "Bearer invalid.token.value"})
            results.append({
                "endpoint": endpoint["path"],
                "method": endpoint["method"],
                "role": "invalid_token",
                "status": status,
                "expected_status": "401/4xx",
                "finding": status is not None and 200 <= status < 300,
                "severity": "high" if status and 200 <= status < 300 else "info",
                "response_time_ms": round(time_taken * 1000, 1) if time_taken else None,
                "test_category": "auth_bypass",
                "note": "Malformed bearer token test",
                "timestamp": now
            })

    return results

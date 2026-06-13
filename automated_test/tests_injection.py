import json
import os
import subprocess
from datetime import datetime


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


def run_injection_tests(base_url, endpoints, config):
    results = []
    now = datetime.utcnow().isoformat() + "Z"
    login = next((e for e in endpoints if e["path"] == "/auth/login"), None)
    if not login:
        return results

    payloads = [
        {"identifier": "' OR '1'='1", "password": "x"},
        {"identifier": "test@example.com' --", "password": "x"},
        {"identifier": "test@example.com", "password": "' OR '1'='1"}
    ]

    for payload in payloads:
        status, time_taken, body = run_curl(login["method"], base_url.rstrip("/") + login["path"], headers={"Accept": "application/json"}, data=payload)
        findings = False
        note = "Injection payload probe"
        if status and 500 <= status < 600:
            findings = True
            note = "Server error returned for injection payload"
        elif status and 200 <= status < 300:
            findings = True
            note = "Login API accepted injection-style payload and returned success-range status"

        results.append({
            "endpoint": login["path"],
            "method": login["method"],
            "role": "anonymous",
            "status": status,
            "expected_status": "401/4xx or 400",
            "finding": findings,
            "severity": "medium" if findings else "info",
            "response_time_ms": round(time_taken * 1000, 1) if time_taken else None,
            "test_category": "injection_probe",
            "note": note,
            "timestamp": now
        })
    return results

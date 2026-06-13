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


def run_rate_limit_tests(base_url, endpoints, config):
    results = []
    now = datetime.utcnow().isoformat() + "Z"
    bearer_token = next((config[k] for k in config if k != "baseUrl"), None)
    if not bearer_token:
        return results

    protected_gets = [e for e in endpoints if e["method"] == "GET" and e["auth_type"] == "bearer"]
    for endpoint in protected_gets:
        url = base_url.rstrip("/") + endpoint["path"]
        headers = {"Accept": "application/json", "Authorization": f"Bearer {bearer_token}"}
        sample_status = None
        for i in range(1, 21):
            status, time_taken, body = run_curl(endpoint["method"], url, headers=headers)
            sample_status = status
            if status == 429:
                results.append({
                    "endpoint": endpoint["path"],
                    "method": endpoint["method"],
                    "role": "authorized",
                    "status": status,
                    "expected_status": "200/401/429",
                    "finding": False,
                    "severity": "info",
                    "response_time_ms": round(time_taken * 1000, 1) if time_taken else None,
                    "test_category": "rate_limit",
                    "note": f"Rate limit observed on request {i}",
                    "timestamp": now
                })
                break
            time.sleep(0.2)
        if sample_status != 429:
            results.append({
                "endpoint": endpoint["path"],
                "method": endpoint["method"],
                "role": "authorized",
                "status": sample_status,
                "expected_status": "200/401/429",
                "finding": False,
                "severity": "low",
                "response_time_ms": None,
                "test_category": "rate_limit",
                "note": "No rate limit returned for 20 sequential requests",
                "timestamp": now
            })
    return results

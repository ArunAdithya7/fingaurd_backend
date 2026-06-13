import json
import os
import re
from datetime import datetime

PATTERNS = [
    r"JWT_SECRET\s*=\s*[\"'].*[\"']",
    r"DB_CONFIG\s*=\s*\{[\s\S]*?\}",
    r"password\s*=\s*[\"'].*[\"']",
    r"root123",
    r"your_secret_key_here",
    r"mysql\.connector\.connect\("
]


def find_hardcoded_secrets(workspace_root):
    findings = []
    for root, _, files in os.walk(workspace_root):
        for file_name in files:
            if not file_name.endswith((".py", ".env", ".txt", ".json")):
                continue
            path = os.path.join(root, file_name)
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()
            except Exception:
                continue
            for pattern in PATTERNS:
                for match in re.finditer(pattern, text, re.IGNORECASE):
                    findings.append({
                        "file": os.path.relpath(path, workspace_root),
                        "pattern": pattern,
                        "match": match.group(0).strip(),
                        "line": text[: match.start()].count("\n") + 1
                    })
    return findings


def run_code_scan():
    workspace_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    findings = find_hardcoded_secrets(workspace_root)
    now = datetime.utcnow().isoformat() + "Z"
    results = []
    for finding in findings:
        results.append({
            "endpoint": "n/a",
            "method": "n/a",
            "role": "n/a",
            "status": "n/a",
            "expected_status": "n/a",
            "finding": True,
            "severity": "high",
            "response_time_ms": None,
            "test_category": "hardcoded_creds",
            "note": f"Hardcoded secret found in {finding['file']} line {finding['line']}: {finding['pattern']}",
            "timestamp": now
        })
    if not findings:
        results.append({
            "endpoint": "n/a",
            "method": "n/a",
            "role": "n/a",
            "status": "n/a",
            "expected_status": "n/a",
            "finding": False,
            "severity": "info",
            "response_time_ms": None,
            "test_category": "hardcoded_creds",
            "note": "No hardcoded credentials or secret-looking constants found in scanned files.",
            "timestamp": now
        })
    return results

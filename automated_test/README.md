# Automated API Security Testing

This directory contains a set of helper scripts for discovery and DAST-style probing of the API.

## Files

- `test_runner.py` - main driver to execute the configured tests.
- `endpoint_list.json` - extracted endpoint definitions from `main.py`.
- `tests_auth.py` - auth bypass tests for endpoints that require protection.
- `tests_injection.py` - injection payload probes against login.
- `tests_rate_limit.py` - rate limit checks for GET endpoints.
- `tests_code_scan.py` - static scan for hardcoded secrets and credentials.
- `input.example.json` - example configuration template.
- `savepoint.json` - persistent run metadata.
- `report.json` - test result output.

## Usage

1. Copy `input.example.json` to `input.json` in the workspace root.
2. Fill `baseUrl` and bearer tokens from your authorized test scope.
3. Run the tests:

```powershell
python automated_test\test_runner.py
```

4. Results are written to `automated_test\report.json`.

## Notes

- The runner avoids destructive writes by skipping unsafe POST/PUT endpoints during auth bypass tests.
- If `input.json` is missing, the runner will not execute.

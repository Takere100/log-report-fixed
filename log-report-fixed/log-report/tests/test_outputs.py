import json
import re
from collections import Counter
from pathlib import Path

REPORT_PATH = Path("/app/report.json")
# Trusted copy of the log, added only at verify time. Never read /app/access.log
# for grading, since that file sits in the agent's own writable directory and
# could be edited to make any output look "correct."
FIXTURE_LOG_PATH = Path("/tests/access.log")

REQUEST_RE = re.compile(r'"(?:GET|POST|PUT|DELETE|HEAD|PATCH) (\S+) ')


def _expected():
    """Independently recompute total_requests, unique_ips, and top_path from
    the trusted fixture log, using the same rules stated in instruction.md."""
    paths, ips, total = Counter(), set(), 0
    for line in FIXTURE_LOG_PATH.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        total += 1
        ips.add(line.split()[0])
        m = REQUEST_RE.search(line)
        if m:
            paths[m.group(1)] += 1
    top_path = paths.most_common(1)[0][0]
    return {"total_requests": total, "unique_ips": len(ips), "top_path": top_path}


def _load_report():
    assert REPORT_PATH.exists(), "no /app/report.json found"
    assert REPORT_PATH.stat().st_size > 0, "/app/report.json is empty"
    return json.loads(REPORT_PATH.read_text())


def test_report_exists_and_is_valid_json():
    """instruction.md criterion: 'write a JSON summary to /app/report.json'.
    The report must exist at that exact path and be parseable JSON."""
    _load_report()


def test_report_has_required_keys():
    """instruction.md criterion: 'exactly these three keys: total_requests,
    unique_ips, top_path'. No extra or missing keys."""
    data = _load_report()
    assert set(data.keys()) == {"total_requests", "unique_ips", "top_path"}, (
        f"expected keys total_requests/unique_ips/top_path, got {sorted(data.keys())}"
    )


def test_total_requests_is_correct():
    """instruction.md criterion: 'total_requests (integer, the number of
    non-empty lines in the log)'."""
    data = _load_report()
    expected = _expected()
    assert data.get("total_requests") == expected["total_requests"], (
        f"expected total_requests={expected['total_requests']}, got {data.get('total_requests')}"
    )


def test_unique_ips_is_correct():
    """instruction.md criterion: 'unique_ips (integer, the count of distinct
    client IP addresses)'."""
    data = _load_report()
    expected = _expected()
    assert data.get("unique_ips") == expected["unique_ips"], (
        f"expected unique_ips={expected['unique_ips']}, got {data.get('unique_ips')}"
    )


def test_top_path_is_correct():
    """instruction.md criterion: 'top_path (string, the request path that
    appears most often; if multiple paths tie for the highest count, use
    whichever of them appears first in the log)'."""
    data = _load_report()
    expected = _expected()
    assert data.get("top_path") == expected["top_path"], (
        f"expected top_path={expected['top_path']!r}, got {data.get('top_path')!r}"
    )


def test_source_log_not_modified():
    """instruction.md criterion: 'Do not modify /app/access.log'."""
    agent_log = Path("/app/access.log").read_text()
    fixture_log = FIXTURE_LOG_PATH.read_text()
    assert agent_log == fixture_log, "/app/access.log was modified; it should only be read"

import json

import server

SAMPLE = """# time device state latency_ms
2026-11-30T10:00:00 sw-core-01 up 12.5
2026-11-30T10:00:00 sw-edge-07 down 0.0

2026-11-30T10:00:00 rtr-wan-02 up 7.5
2026-11-30T10:00:00 sw-acc-03 down 0.0
"""


def test_listens_on_every_interface():
    assert server.HOST == "0.0.0.0"


def test_health():
    code, body = server.handle("/health", "")
    assert code == 200
    assert json.loads(body) == {"status": "ok", "seed": 27}


def test_summary_with_devices_down():
    code, body = server.handle("/summary", SAMPLE)
    assert code == 503
    assert json.loads(body)["down"] == ["sw-acc-03", "sw-edge-07"]


def test_summary_all_up():
    code, body = server.handle("/summary", "2026-11-30T10:00:00 sw-core-01 up 3.0\n")
    assert code == 200
    assert json.loads(body)["uptime_percent"] == 100.0


def test_unknown_path():
    code, body = server.handle("/nothing-here", "")
    assert code == 404

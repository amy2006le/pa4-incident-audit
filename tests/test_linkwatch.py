import json
from pathlib import Path

from linkwatch import (APP_PORT, SEED, mgmt_port, parse_line, read_log, status_code,
                       summarize, to_json, uptime_percent)

SAMPLE = """# time device state latency_ms
2026-11-30T10:00:00 sw-core-01 up 12.5
2026-11-30T10:00:00 sw-edge-07 down 0.0

2026-11-30T10:00:00 rtr-wan-02 up 7.5
2026-11-30T10:00:00 sw-acc-03 down 0.0
"""

SHIPPED_SUMMARY = {"avg_latency_ms": 27.5, "devices": 9, "down": ["sw-acc-03", "sw-acc-04", "sw-core-02"], "seed": 27, "up": 6, "uptime_percent": 66.7}


def test_seed_is_yours():
    assert SEED == 27


def test_app_port():
    assert APP_PORT == 8827


def test_port_of_device_3():
    assert mgmt_port(3) == 9273


def test_parse_line():
    assert parse_line("2026-11-30T10:00:00 sw-core-01 up 12.5") == {
        "time": "2026-11-30T10:00:00",
        "device": "sw-core-01",
        "state": "up",
        "latency_ms": 12.5,
    }


def test_read_log_skips_comments_and_empty_lines():
    assert len(read_log(SAMPLE)) == 4


def test_uptime_all_up():
    assert uptime_percent(10, 10) == 100.0


def test_uptime_rounding():
    assert uptime_percent(1, 3) == 33.3


def test_uptime_no_devices():
    assert uptime_percent(0, 0) == 0.0


def test_summary_of_sample():
    s = summarize(read_log(SAMPLE))
    assert s["devices"] == 4
    assert s["up"] == 2
    assert s["down"] == ["sw-acc-03", "sw-edge-07"]
    assert s["uptime_percent"] == 50.0
    assert s["avg_latency_ms"] == 10.0


def test_status_code():
    assert status_code({"down": []}) == 200
    assert status_code({"down": ["sw-acc-03"]}) == 503


def test_to_json_sorts_the_keys():
    assert to_json({"b": 1, "a": 2}) == '{"a": 2, "b": 1}'


def test_summary_of_the_shipped_log():
    text = (Path(__file__).parent.parent / "data" / "links.log").read_text(encoding="utf-8")
    assert json.loads(to_json(summarize(read_log(text)))) == SHIPPED_SUMMARY

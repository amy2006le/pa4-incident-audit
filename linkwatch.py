"""Linkwatch: small helpers that report on the Bytown network links."""

import json

SEED = 27
APP_PORT = 8827


def parse_line(line):
    """Turn one log line into a dict.

    A line looks like: 2026-11-30T10:00:00 sw-core-01 up 12.5
    """
    parts = line.split()
    return {
        "time": parts[0],
        "device": parts[1],
        "state": parts[2],
        "latency_ms": float(parts[3]),
    }


def read_log(text):
    """Parse every line of a log. Empty lines and lines that start with # are skipped."""
    records = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        records.append(parse_line(line))
    return records


def uptime_percent(up, total):
    """Return the percentage of devices that are up, rounded to 1 decimal. 0 devices gives 0.0."""
    if total <= 0:
        return 0.0
    return round(100 * up / total, 1)


def mgmt_port(index):
    """Return the management port of device number index: 9000 + SEED * 10 + index."""
    return 9000 + SEED * 10 + index


def summarize(records):
    """Count the devices, and give the uptime, the average latency of the devices that are up,
    and the sorted list of the devices that are down."""
    up = [r for r in records if r["state"] == "up"]
    down = sorted(r["device"] for r in records if r["state"] == "down")
    if up:
        avg = round(sum(r["latency_ms"] for r in up) / len(up), 1)
    else:
        avg = 0.0
    return {
        "seed": SEED,
        "devices": len(records),
        "up": len(up),
        "down": down,
        "uptime_percent": uptime_percent(len(up), len(records)),
        "avg_latency_ms": avg,
    }


def status_code(summary):
    """HTTP status for a summary: 200 when every device is up, 503 when one or more is down."""
    if summary["down"]:
        return 503
    return 200


def to_json(summary):
    """Return the summary as JSON text, with the keys in alphabetical order."""
    return json.dumps(summary, sort_keys=True)

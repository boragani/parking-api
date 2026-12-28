"""Parking fee API, served by AWS Lambda behind an API Gateway HTTP API."""

import json
import math
import os
import time

FREE_MINUTES = 30
HOURLY_RATE = 40  # INR per started hour
DAILY_CAP = 300  # INR per 24 hours
MAX_MINUTES = 30 * 24 * 60


def calculate_fee(minutes: int) -> int:
    """Return the parking fee in INR for a stay of the given length."""
    if not 0 <= minutes <= MAX_MINUTES:
        raise ValueError(f"minutes must be between 0 and {MAX_MINUTES}")
    if minutes <= FREE_MINUTES:
        return 0
    days, rest = divmod(minutes, 24 * 60)
    return days * DAILY_CAP + min(math.ceil(rest / 60) * HOURLY_RATE, DAILY_CAP)


def _response(status, body, content_type="application/json"):
    if content_type == "application/json":
        body = json.dumps(body)
    return {"statusCode": status, "headers": {"content-type": content_type}, "body": body}


def _home(version):
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Parking Fee API</title></head>
<body style="font-family: sans-serif; max-width: 32rem; margin: 3rem auto; padding: 0 1rem">
<h1>Parking Fee API</h1>
<p>Running commit <code>{version}</code></p>
<ul>
<li><a href="/health">/health</a></li>
<li><a href="/api/quote?minutes=95">/api/quote?minutes=95</a></li>
</ul>
</body></html>"""
    return _response(200, page, "text/html; charset=utf-8")


def _quote(params):
    try:
        minutes = int(params.get("minutes", ""))
        fee = calculate_fee(minutes)
    except ValueError:
        return _response(400, {"error": f"minutes must be a whole number, 0 to {MAX_MINUTES}"})
    # CloudWatch Embedded Metric Format: this log line becomes a custom metric.
    print(json.dumps({
        "_aws": {
            "Timestamp": int(time.time() * 1000),
            "CloudWatchMetrics": [{
                "Namespace": "ParkingApi",
                "Dimensions": [["Service"]],
                "Metrics": [{"Name": "QuotesServed", "Unit": "Count"}],
            }],
        },
        "Service": os.getenv("SERVICE_NAME", "parking-api"),
        "QuotesServed": 1,
    }))
    return _response(200, {"minutes": minutes, "fee": fee, "currency": "INR"})


def handler(event, context):
    path = event.get("rawPath", "/")
    version = os.getenv("APP_VERSION", "local")

    if path == "/":
        result = _home(version)
    elif path == "/health":
        # SIMULATE_FAILURE exists only to demonstrate automatic rollback.
        healthy = os.getenv("SIMULATE_FAILURE", "false") != "true"
        result = _response(
            200 if healthy else 500,
            {"status": "ok" if healthy else "failing", "version": version},
        )
    elif path == "/api/quote":
        result = _quote(event.get("queryStringParameters") or {})
    else:
        result = _response(404, {"error": "not found"})

    print(json.dumps({
        "level": "INFO",
        "path": path,
        "status": result["statusCode"],
        "version": version,
        "requestId": getattr(context, "aws_request_id", None),
    }))
    return result

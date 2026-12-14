"""Check the local Compose ports after startup using a disposable shopping session."""

from __future__ import annotations

import argparse
import json
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4

UI = "http://127.0.0.1:3000"
API = UI + "/api"
METRICS = "http://127.0.0.1:8000/metrics"
PROMETHEUS = "http://127.0.0.1:9090/api/v1/query"
local = build_opener(ProxyHandler({}))


def get(url: str) -> bytes:
    with local.open(url, timeout=10) as response:
        return response.read()


def post(path: str, session: str, payload: dict) -> dict:
    request = Request(
        API + path,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "X-Session-Id": session},
    )
    with local.open(request, timeout=60) as response:
        if response.headers["X-Session-Id"] != session or not response.headers["X-Request-Id"]:
            raise RuntimeError("Missing session or correlation header")
        return json.load(response)


def check_scrape() -> None:
    query = 'sum(commerce_requests_total{job="commerce",route="/chat",status="200"})'
    deadline = time.monotonic() + 35
    while time.monotonic() < deadline:
        result = json.loads(get(PROMETHEUS + "?" + urlencode({"query": query})))
        samples = result["data"]["result"]
        if samples and float(samples[0]["value"][1]) >= 2:
            print("Prometheus scraped the shopping request counter.")
            return
        time.sleep(1)
    raise TimeoutError("No shopping requests found in Prometheus")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--monitoring", action="store_true")
    options = parser.parse_args()
    if b'id="root"' not in get(UI + "/") or json.loads(get(API + "/healthz"))["status"] != "ok":
        raise RuntimeError("Frontend or health check unavailable")
    ready = json.loads(get(API + "/readyz"))
    if ready["status"] != "ready" or ready["sessions"] != "redis":
        raise RuntimeError("Expected the shared-session API")
    try:
        get(API + "/metrics")
    except HTTPError as exc:
        if exc.code != 403:
            raise
    else:
        raise RuntimeError("The UI proxy should not expose /metrics")

    session = uuid4().hex
    try:
        result = post(
            "/chat",
            session,
            {"message": "black backpacks in stock under $80 excluding Adidas", "expected_turn": 0},
        )
        ids = result["agent"]["visible_ids"]
        if len(ids) != 2 or set(ids) != {"9490", "18162"}:
            raise RuntimeError("Unexpected search result for the bundled catalog")
        if not get(API + "/images/" + ids[0] + ".jpg").startswith(b"\xff\xd8"):
            raise RuntimeError("The image proxy did not return a JPEG")
        detail = post("/chat", session, {"message": "the second one", "expected_turn": 1})
        if detail["agent"]["turn"] != 2 or detail["products"][0]["id"] != ids[1]:
            raise RuntimeError("The second turn did not refer to the previous list")
    finally:
        post("/reset-memory", session, {})
    if b'commerce_requests_total{route="/chat",status="200"}' not in get(METRICS):
        raise RuntimeError("Missing API metrics")
    print(f"Verified frontend, {ready['ranker']} retrieval, images, references, reset and metrics.")
    if options.monitoring:
        check_scrape()


if __name__ == "__main__":
    main()

"""Process-local Prometheus metrics. Labels come only from application enums."""

from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram

registry = CollectorRegistry()
REQUESTS = Counter(
    "commerce_requests", "HTTP responses by route and status.", ["route", "status"], registry=registry
)
LATENCY = Histogram(
    "commerce_request_seconds",
    "HTTP time through the last response byte.",
    ["route"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 15, 30, 60),
    registry=registry,
)
INFLIGHT = Gauge("commerce_inflight", "Active shopping requests.", registry=registry)
CACHE = Counter("commerce_embedding_lookups", "API text embedding lookups.", ["result"], registry=registry)
TURNS = Counter(
    "commerce_agent_turns",
    "Successful agent responses, including context refreshes.",
    ["planner", "fallback"],
    registry=registry,
)
TOOLS = Counter(
    "commerce_tool_calls",
    "Executed shopping actions on returned turns.",
    ["tool", "status"],
    registry=registry,
)


def observe_turn(response: dict) -> dict:
    # The planner and tool names have already passed server-side validation.
    if agent := response.get("agent"):
        TURNS.labels(agent["planner"], agent["fallback"] or "none").inc()
        for step in agent["steps"]:
            TOOLS.labels(step["name"], step["status"]).inc()
    return response

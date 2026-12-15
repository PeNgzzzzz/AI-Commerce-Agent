"""Limit admission before parsing requests and instrument the complete ASGI response."""

from __future__ import annotations

import hashlib
import json
import logging
import re
import threading
import time
from uuid import uuid4

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from .config import get_settings
from .metrics import INFLIGHT, LATENCY, REQUESTS
from .shared_session import device_profile
from .vector_cache import TextVectorCache, request_cache

settings = get_settings()
logger = logging.getLogger(__name__)
SHOPPING = {"/chat", "/chat-multimodal", "/search-image", "/search-similar-product"}
SESSION_ROUTES = SHOPPING | {"/reset-memory", "/memory-status"}
ROUTES = SESSION_ROUTES | {"/healthz", "/readyz", "/metrics", "/docs", "/openapi.json"}


class Runtime:
    def __init__(self):
        self.slots = threading.BoundedSemaphore(settings.max_inflight_requests)
        self.cache = TextVectorCache(settings.embedding_cache_size, settings.embedding_cache_ttl_seconds)
        self.warming = False
        self.failed = False


class ServiceMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        start = time.perf_counter()
        path = scope["path"]
        route = path if path in ROUTES else "/images" if path.startswith("/images/") else "other"
        runtime = scope["app"].state.runtime
        request_id = uuid4().hex
        state = scope.setdefault("state", {})
        state["request_id"] = request_id
        status = 500
        admitted = False
        token = None
        memory_token = None

        async def send_response(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                headers = MutableHeaders(scope=message)
                headers["X-Request-Id"] = request_id
                headers["Server-Timing"] = f"app;dur={(time.perf_counter() - start) * 1000:.2f}"
                if "session_id" in state:
                    headers[settings.session_header_key] = public_session
                    headers["Cache-Control"] = "no-store"
            await send(message)

        try:
            if route in SESSION_ROUTES:
                values = Headers(scope=scope).getlist(settings.session_header_key)
                value = values[0].strip() if values else ""
                if len(values) > 1 or (value and not re.fullmatch(r"[a-zA-Z0-9_.:-]{1,128}", value)):
                    error = JSONResponse({"detail": "Invalid session ID."}, status_code=400)
                    return await error(scope, receive, send_response)
                public_session = value or uuid4().hex
                state["session_id"] = public_session
                keys = Headers(scope=scope).getlist("x-memory-key")
                if keys:
                    if len(keys) != 1 or not re.fullmatch("[0-9a-f]{64}", keys[0]):
                        error = JSONResponse({"detail": "Invalid memory key."}, status_code=400)
                        return await error(scope, receive, send_response)
                    digest = hashlib.sha256(keys[0].encode()).hexdigest()
                    memory_token = device_profile.set("commerce:profile/" + digest)
                    # Changing device keys must not expose another device's conversation.
                    state["session_id"] = digest + "/" + public_session
            if route in SHOPPING and scope["method"] == "POST":
                if runtime.warming or runtime.failed:
                    error = JSONResponse(
                        {"detail": "Retrieval is not ready."},
                        status_code=503,
                        headers={"Retry-After": "2"},
                    )
                    return await error(scope, receive, send_response)
                admitted = runtime.slots.acquire(blocking=False)
                if not admitted:
                    error = JSONResponse(
                        {"detail": "The shopping service is busy. Try again shortly."},
                        status_code=429,
                        headers={"Retry-After": "1"},
                    )
                    return await error(scope, receive, send_response)
                INFLIGHT.inc()
                token = request_cache.set(runtime.cache)
            await self.app(scope, receive, send_response)
        finally:
            if memory_token is not None:
                device_profile.reset(memory_token)
            if admitted:
                request_cache.reset(token)
                runtime.slots.release()
                INFLIGHT.dec()
            if route != "/metrics":
                duration = time.perf_counter() - start
                REQUESTS.labels(route, str(status)).inc()
                LATENCY.labels(route).observe(duration)
                if settings.log_requests and route in SESSION_ROUTES:
                    logger.info(
                        json.dumps(
                            {
                                "request_id": request_id,
                                "route": route,
                                "status": status,
                                "duration_ms": round(duration * 1000, 2),
                            }
                        )
                    )

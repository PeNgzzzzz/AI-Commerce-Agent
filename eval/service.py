"""Start the real offline API on a private socket for local integration and latency tests."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

import httpx


@contextmanager
def local_api(*, ranker: str, cache_size: int = 512, shared: bool = False):
    if shared and not os.environ.get("TEST_REDIS_URL", "").startswith("unix://"):
        raise RuntimeError("Use scripts/with_redis.py to start an isolated test server.")
    with tempfile.TemporaryDirectory(dir=".", prefix=".api-") as folder:
        root = Path(folder).resolve()
        address = str(root.relative_to(Path.cwd()) / "api.sock")
        env = {
            **os.environ,
            "USE_MOCK_OPENAI": "true",
            "HF_HUB_OFFLINE": "1",
            "AUTO_BUILD_INDEXES": "false",
            "FORCE_REBUILD_INDEXES": "false",
            "ENABLE_BACKGROUND_WARMUP": "true",
            "WARMUP_CLIP_MODEL": "true",
            "ENABLE_LLM_RERANKING": "false",
            "ENABLE_RERANKING": "true",
            "ENABLE_PERSONALIZATION": "true",
            "LOCAL_RANKER": ranker,
            "SESSION_BACKEND": "redis" if shared else "memory",
            "PROFILE_DB_PATH": str(root / "profiles.db"),
            "EMBEDDING_CACHE_SIZE": str(cache_size),
            "EMBEDDING_CACHE_TTL_SECONDS": "300",
            "AGENT_SESSION_TTL_SECONDS": "1800",
            "TEXT_TOP_K": "3",
            "IMAGE_TOP_K": "3",
            "LOG_REQUESTS": "false",
            "LOG_LEVEL": "WARNING",
        }
        if shared:
            env["REDIS_URL"] = env["TEST_REDIS_URL"]
        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "backend.main:app",
                "--uds",
                address,
                "--no-access-log",
                "--log-level",
                "warning",
            ],
            env=env,
        )
        try:
            transport = httpx.HTTPTransport(uds=address, trust_env=False)
            with httpx.Client(transport=transport, base_url="http://localhost", timeout=30) as client:
                deadline = time.monotonic() + 120
                while time.monotonic() < deadline:
                    if process.poll() is not None:
                        raise RuntimeError("The local API exited during startup.")
                    # Wait for Uvicorn to bind before opening client sockets.
                    if not Path(address).exists():
                        time.sleep(0.1)
                        continue
                    try:
                        ready = client.get("/readyz")
                        if ready.is_success:
                            break
                        if ready.json()["detail"] != "Retrieval is warming up.":
                            raise RuntimeError(ready.text)
                    except httpx.ConnectError:
                        pass
                    time.sleep(0.1)
                else:
                    raise TimeoutError("The local API did not become ready.")
                yield client
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

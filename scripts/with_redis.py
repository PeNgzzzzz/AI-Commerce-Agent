"""Run a command against an isolated, ephemeral Redis over a private Unix socket."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from redis import Redis, RedisError


def run(args: list[str]) -> int:
    if not args:
        raise SystemExit("Usage: python scripts/with_redis.py COMMAND [ARGS...]")
    local = Path(sys.executable).with_name("redis-server")
    binary = os.environ.get("REDIS_SERVER") or (str(local) if local.is_file() else "redis-server")
    if not shutil.which(binary):
        raise SystemExit("Install redis-server or point REDIS_SERVER at its executable.")
    with tempfile.TemporaryDirectory(dir=".", prefix=".redis-") as folder:
        root = Path(folder).resolve()
        socket = root / "db.sock"
        url = f"unix://{socket}"
        server = subprocess.Popen(
            [
                binary,
                "--port",
                "0",
                "--unixsocket",
                str(socket),
                "--unixsocketperm",
                "700",
                "--dir",
                str(root),
                "--save",
                "",
                "--appendonly",
                "no",
                "--loglevel",
                "warning",
            ]
        )
        try:
            with Redis.from_url(url, socket_timeout=1) as client:
                for _ in range(100):
                    if server.poll() is not None:
                        raise RuntimeError("Test Redis exited before startup")
                    if socket.exists():
                        try:
                            if client.ping():
                                break
                        except RedisError:
                            pass
                    time.sleep(0.05)
                else:
                    raise TimeoutError("Test Redis did not become ready")
            env = {**os.environ, "REDIS_URL": url, "TEST_REDIS_URL": url}
            return subprocess.run(args, env=env, check=False).returncode
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()


if __name__ == "__main__":
    try:
        raise SystemExit(run(sys.argv[1:]))
    except KeyboardInterrupt:
        raise SystemExit(130) from None

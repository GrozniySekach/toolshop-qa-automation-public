"""Run both UI cases against a disposable local Sprint 5 stack."""

import os
import secrets
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

import requests

ROOT = Path(__file__).resolve().parents[1]
API = "http://localhost:8091"
UI = "http://localhost:4200"


def wait_for_http(url: str) -> None:
    deadline = time.monotonic() + 180
    while True:
        try:
            response = requests.get(url, timeout=5, allow_redirects=False)
            if response.status_code == 200:
                return
            reason = f"HTTP {response.status_code}"
        except requests.ConnectionError:
            reason = "connection failed"
        except requests.Timeout:
            reason = "request timed out"
        if time.monotonic() >= deadline:
            raise TimeoutError(f"{url} did not become ready ({reason})")
        time.sleep(2)


def main() -> int:
    project = f"toolshop-qa-{uuid4().hex[:12]}"
    compose_env = dict(
        os.environ,
        TOOLSHOP_DB_PASSWORD=secrets.token_hex(24),
        TOOLSHOP_ROOT_PASSWORD=secrets.token_hex(24),
    )

    def compose(*args: str) -> None:
        subprocess.run(
            ["docker", "compose", "-p", project, "-f", "compose.yaml", *args],
            cwd=ROOT,
            env=compose_env,
            check=True,
        )

    os.environ.update(
        TOOLSHOP_API_BASE_URL=API,
        TOOLSHOP_UI_BASE_URL=UI,
        NO_PROXY="localhost,127.0.0.1",
        no_proxy="localhost,127.0.0.1",
    )
    try:
        compose("up", "-d", "--wait", "--wait-timeout", "180")
        compose("exec", "-T", "laravel-api", "php", "artisan", "migrate", "--seed", "--force")
        wait_for_http(f"{API}/products?page=1")
        wait_for_http(UI)
        pytest_args = ["tests/ui", "-n", "0", "--browser", "chromium", "-rs"]
        return subprocess.run(
            [sys.executable, "-m", "pytest", *pytest_args],
            cwd=ROOT,
        ).returncode
    finally:
        compose("down", "--volumes")


if __name__ == "__main__":
    sys.exit(main())

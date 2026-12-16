"""Fixed Verda Inference routes. Never let a card select a host or a credential."""
import http.client
import json
import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

HOST = "inference.verda.com"
KEY = "VERDA_INFERENCE_API_KEY"
SERVICE = "ai-teammates.verda.inference"
CTO = "gpt-6.3-astra"
DEEPSEEK = "deepseek-4-1-flash-1214"
SEATS = {"backend": "kimi-k3-1-pro", "ui-developer": "glm-5-4", "security-audit": DEEPSEEK}


def provider_for(model):
    return "verda" if model in SEATS.values() else "openai"


def seat_model(name, spec=None):
    # Project-owned specs can rename a seat without changing its role.
    stem = Path((spec or {}).get("_path", "")).stem
    return SEATS.get(name) or SEATS.get(stem)


def route(name, tier, spec=None):
    if tier == "mechanical":
        return DEEPSEEK, "low"
    model = seat_model(name, spec)
    if not model:
        raise ValueError("Verda needs a supported seat. Choose --seat backend, ui-developer or security-audit.")
    return model, "high"


@lru_cache(maxsize=1)
def credential():
    # FOUND 2026-12-16: seat_setup and acceptance inherit the runner's environment.
    # Keep the key in the supervisor and pass it only to the Verda app-server.
    key = os.environ.pop(KEY, None)
    if key is None and sys.platform == "darwin":
        try:
            result = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", SERVICE,
                                     "-a", KEY, "-w"], capture_output=True, timeout=20)
            if result.returncode == 0:
                key = result.stdout.decode().rstrip("\r\n")
        except (OSError, UnicodeError, subprocess.TimeoutExpired):
            pass
    if not key or not key.isascii() or not key.isprintable() or " " in key:
        raise ValueError(f"Verda needs an inference key. Set {KEY} outside the project.")
    return key


def verify(models):
    """GET only, on a fixed TLS origin. No redirects, server messages or paid completions."""
    key = credential()
    connection = http.client.HTTPSConnection(HOST, timeout=15)
    try:
        connection.request("GET", "/v1/models", headers={"Authorization": "Bearer " + key})
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"Verda catalog returned HTTP {response.status}. Check the inference key and access.")
        try:
            rows = json.loads(response.read(1024 * 1024))["data"]
            if not isinstance(rows, list) or not all(isinstance(row["id"], str) for row in rows):
                raise TypeError
            available = {row["id"] for row in rows}
        except (ValueError, KeyError, TypeError):
            raise ValueError("Verda returned an invalid model catalog.") from None
    except (OSError, http.client.HTTPException):
        raise ValueError("Cannot reach the Verda model catalog. Check network access.") from None
    finally:
        connection.close()
    missing = sorted(set(models) - available)
    if missing:
        raise ValueError("Enable these models in Verda Inference: " + ", ".join(missing))


def provider_args():
    return ['model_providers.verda.name="Verda"',
            f'model_providers.verda.base_url="https://{HOST}/v1"',
            f'model_providers.verda.env_key="{KEY}"',
            'model_providers.verda.wire_api="responses"']

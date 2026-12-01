"""A minimal OpenAI-compatible adapter with a mock transport seam."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Callable

from oaf import BaseLLMAdapter


class LLMAdapterError(RuntimeError):
    pass


Transport = Callable[[str, dict[str, str], dict[str, Any], float], Any]


class OpenAICompatibleAdapter(BaseLLMAdapter):
    """Reference adapter; the framework does not claim universal provider support."""

    adapter_id = "openai-compatible"
    capabilities = ("chat", "openai-compatible")

    def __init__(self, model: str, base_url: str = "https://api.openai.com/v1",
                 api_key_env: str = "OPENAI_API_KEY", timeout: float = 30.0,
                 transport: Transport | None = None) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_key_env = api_key_env
        self.timeout = float(timeout)
        self.transport = transport

    def complete(self, messages: list[dict[str, Any]], **kwargs: Any) -> str:
        key = os.environ.get(self.api_key_env, "")
        if not key and self.transport is None:
            raise LLMAdapterError(f"missing API key env: {self.api_key_env}")
        url = f"{self.base_url}/chat/completions"
        headers = {"Content-Type": "application/json",
                   "Authorization": f"Bearer {key}"}
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": float(kwargs.get("temperature", 0.7)),
            "max_tokens": int(kwargs.get("max_tokens", 512)),
            "stream": False,
        }
        try:
            if self.transport is not None:
                raw = self.transport(url, headers, payload, self.timeout)
            else:
                req = urllib.request.Request(
                    url, data=json.dumps(payload).encode("utf-8"),
                    headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=self.timeout) as response:
                    raw = response.read().decode("utf-8")
            data = raw if isinstance(raw, dict) else json.loads(str(raw))
            content = data["choices"][0]["message"]["content"]
            return str(content).strip()
        except (TimeoutError, urllib.error.URLError, urllib.error.HTTPError,
                KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise LLMAdapterError(f"LLM request failed: {exc}") from exc

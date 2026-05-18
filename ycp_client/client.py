"""HTTP client wrapper for YieldCurvePro API calls."""

from __future__ import annotations

import os
from typing import Any

import requests
from dotenv import load_dotenv

from .errors import YCPAuthError, YCPClientError, YCPRateLimitError


class YCPClient:
    """Small API client with auth and useful error messages."""

    def __init__(
        self,
        base_url: str = "https://www.yieldcurve.pro",
        token: str | None = None,
        use_sandbox: bool | None = None,
        timeout: int = 30,
    ) -> None:
        load_dotenv()
        self.base_url = base_url.rstrip("/")
        self.token = token or os.getenv("YCP_API_TOKEN", "")
        sandbox_env = os.getenv("YCP_USE_SANDBOX", "0").strip().lower() in (
            "1",
            "true",
            "yes",
        )
        self.use_sandbox = sandbox_env if use_sandbox is None else use_sandbox
        self.timeout = timeout

    def _headers(self) -> dict[str, str]:
        headers: dict[str, str] = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _prefix(self) -> str:
        return "/api/v1/sandbox" if self.use_sandbox else "/api/v1"

    def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self.base_url}{self._prefix()}/{path.lstrip('/')}"
        response = requests.get(url, headers=self._headers(), params=params, timeout=self.timeout)
        self._raise_for_status(response)
        payload = response.json()
        payload["_rate_limit"] = {
            "limit": response.headers.get("X-RateLimit-Limit"),
            "remaining": response.headers.get("X-RateLimit-Remaining"),
        }
        return payload

    def _raise_for_status(self, response: requests.Response) -> None:
        if response.status_code in (401, 403):
            raise YCPAuthError(
                "Authentication failed. Add YCP_API_TOKEN in .env from "
                "https://www.yieldcurve.pro/auth/dashboard"
            )
        if response.status_code == 429:
            raise YCPRateLimitError(
                "Rate limit reached. Review tier limits at https://www.yieldcurve.pro/api"
            )
        if response.status_code >= 400:
            raise YCPClientError(f"Request failed ({response.status_code}): {response.text[:200]}")

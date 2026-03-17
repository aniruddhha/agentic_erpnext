from __future__ import annotations

from typing import Any

import httpx

from app.config import settings


class ERPNextClient:
    def __init__(self) -> None:
        self.base_url = settings.erp_base_url.rstrip("/")
        self.headers = {
            "Authorization": f"token {settings.erp_api_key}:{settings.erp_api_secret}",
            "Content-Type": "application/json",
        }

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(method, url, headers=self.headers, params=params, json=json)

        if response.is_error:
            detail = response.text.strip() or f"HTTP {response.status_code}"
            raise ValueError(detail)

        return response.json()

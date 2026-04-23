"""Cliente minimal para la Graph API de Meta."""
from __future__ import annotations

from typing import Any

import requests

from src.config import MetaConfig


class GraphError(RuntimeError):
    def __init__(self, status: int, payload: dict[str, Any]):
        self.status = status
        self.payload = payload
        err = payload.get("error", {}) if isinstance(payload, dict) else {}
        msg = err.get("message") or str(payload)
        code = err.get("code")
        subcode = err.get("error_subcode")
        suffix = f" (code={code}, subcode={subcode})" if code else ""
        super().__init__(f"Graph API {status}: {msg}{suffix}")


class GraphClient:
    def __init__(self, cfg: MetaConfig, timeout: int = 30):
        self.cfg = cfg
        self.timeout = timeout
        self.session = requests.Session()

    def _url(self, path: str) -> str:
        path = path.lstrip("/")
        return f"{self.cfg.graph_url}/{path}"

    def get(self, path: str, **params: Any) -> dict[str, Any]:
        params.setdefault("access_token", self.cfg.access_token)
        r = self.session.get(self._url(path), params=params, timeout=self.timeout)
        data = r.json() if r.content else {}
        if not r.ok:
            raise GraphError(r.status_code, data)
        return data

    def post(self, path: str, data: dict[str, Any] | None = None, files=None) -> dict[str, Any]:
        data = dict(data or {})
        data.setdefault("access_token", self.cfg.access_token)
        r = self.session.post(self._url(path), data=data, files=files, timeout=self.timeout)
        payload = r.json() if r.content else {}
        if not r.ok:
            raise GraphError(r.status_code, payload)
        return payload

    def paginate(self, path: str, **params: Any):
        """Itera automaticamente por todas las paginas de una lista Graph."""
        url = self._url(path)
        params = {**params, "access_token": self.cfg.access_token}
        while url:
            r = self.session.get(url, params=params, timeout=self.timeout)
            data = r.json() if r.content else {}
            if not r.ok:
                raise GraphError(r.status_code, data)
            for item in data.get("data", []):
                yield item
            url = data.get("paging", {}).get("next")
            params = {}

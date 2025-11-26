from __future__ import annotations

from typing import Any, Mapping

import requests


class GraphQLClient:
    def __init__(self, token: str, *, timeout: float = 30.0) -> None:
        self._session = requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"Bearer {token}",
                "User-Agent": "GraphQLVsREST-Experiment",
                "Accept": "application/json",
            }
        )
        self._url = "https://api.github.com/graphql"
        self._timeout = timeout

    def execute(self, query: str, variables: Mapping[str, Any]) -> requests.Response:
        payload = {"query": query, "variables": dict(variables)}
        response = self._session.post(self._url, json=payload, timeout=self._timeout)
        response.raise_for_status()
        return response


class RestClient:
    def __init__(self, token: str, *, timeout: float = 30.0) -> None:
        self._session = requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"Bearer {token}",
                "User-Agent": "GraphQLVsREST-Experiment",
                "Accept": "application/vnd.github+json",
            }
        )
        self._timeout = timeout
        self._base_url = "https://api.github.com"

    def get(self, path: str, *, params: Mapping[str, Any] | None = None) -> requests.Response:
        url = self._build_url(path)
        response = self._session.get(url, params=params, timeout=self._timeout)
        response.raise_for_status()
        return response

    def _build_url(self, path: str) -> str:
        normalized = path[1:] if path.startswith("/") else path
        return f"{self._base_url}/{normalized}"

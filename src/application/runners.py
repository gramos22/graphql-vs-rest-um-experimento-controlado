from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from time import perf_counter
from typing import List
from urllib.parse import parse_qs, urlparse

from domain.models import APIProvider, GraphQLParameters, MeasurementResult, QueryLevel
from infrastructure.github_queries import GraphQLQueryRepository
from infrastructure.http_clients import GraphQLClient, RestClient
from requests.utils import parse_header_links


class GraphQLRunner:
    def __init__(self, client: GraphQLClient, repository: GraphQLQueryRepository, params: GraphQLParameters) -> None:
        self._client = client
        self._repository = repository
        self._params = params

    def execute(self, level: QueryLevel, iteration: int) -> MeasurementResult:
        definition = self._repository.get(level)
        variables = definition.variables_builder(self._params)
        start = perf_counter()
        response = self._client.execute(definition.query, variables)
        duration_ms = (perf_counter() - start) * 1000
        response_bytes = len(response.content)
        return MeasurementResult(
            timestamp=datetime.now(timezone.utc),
            api_provider=APIProvider.GRAPHQL,
            query_level=level,
            iteration=iteration,
            duration_ms=duration_ms,
            response_bytes=response_bytes,
            status_summary=str(response.status_code),
        )


@dataclass
class RestExecutionTracker:
    bytes_count: int = 0
    statuses: List[str] = None

    def __post_init__(self) -> None:
        if self.statuses is None:
            self.statuses = []

    def record(self, response) -> None:
        self.bytes_count += len(response.content)
        self.statuses.append(str(response.status_code))


class RestRunner:
    def __init__(self, client: RestClient, params: GraphQLParameters) -> None:
        self._client = client
        self._params = params

    def execute(self, level: QueryLevel, iteration: int) -> MeasurementResult:
        tracker = RestExecutionTracker()
        start = perf_counter()
        if level is QueryLevel.SIMPLE:
            self._run_simple(tracker)
        elif level is QueryLevel.MEDIUM:
            self._run_medium(tracker)
        elif level is QueryLevel.COMPLEX:
            self._run_complex(tracker)
        else:  # pragma: no cover - defensive guard
            raise ValueError(f"Unsupported level {level}")
        duration_ms = (perf_counter() - start) * 1000
        status_summary = ",".join(tracker.statuses)
        return MeasurementResult(
            timestamp=datetime.now(timezone.utc),
            api_provider=APIProvider.REST,
            query_level=level,
            iteration=iteration,
            duration_ms=duration_ms,
            response_bytes=tracker.bytes_count,
            status_summary=status_summary,
        )

    # --- Simple level helpers -------------------------------------------------
    def _run_simple(self, tracker: RestExecutionTracker) -> None:
        repos = self._search_popular_repos(tracker, per_page=self._params.number_of_repos)
        for repo in repos:
            owner = repo["owner"]["login"]
            name = repo["name"]
            self._count_issues(tracker, owner, name, state="closed")
            self._count_issues(tracker, owner, name, state="all")
            self._search_issues(tracker, f"repo:{owner}/{name} type:pr is:merged")
            self._list_releases(tracker, owner, name, per_page=5)

    # --- Medium level helpers -------------------------------------------------
    def _run_medium(self, tracker: RestExecutionTracker) -> None:
        repos = self._search_popular_repos(tracker, per_page=self._params.number_of_repos)
        for repo in repos:
            owner = repo["owner"]["login"]
            name = repo["name"]
            self._fetch_repo(tracker, owner, name)
            self._list_issues(
                tracker,
                owner,
                name,
                state="open",
                per_page=self._params.issues_per_repo,
            )
            self._list_pulls(
                tracker,
                owner,
                name,
                state="open",
                per_page=self._params.prs_per_repo,
            )

    # --- Complex level helpers -----------------------------------------------
    def _run_complex(self, tracker: RestExecutionTracker) -> None:
        repos = self._list_org_repos(
            tracker,
            org=self._params.organization,
            per_page=self._params.complex_repos,
        )
        for repo in repos:
            name = repo["name"]
            owner = repo["owner"]["login"]
            repo_details = self._fetch_repo(tracker, owner, name)
            default_branch = repo_details.get("default_branch", "main")
            self._list_contributors(tracker, owner, name, per_page=self._params.contributors_per_repo)
            self._list_commits(
                tracker,
                owner,
                name,
                branch=default_branch,
                per_page=self._params.commits_per_repo,
            )
            self._list_issues(
                tracker,
                owner,
                name,
                state="open",
                per_page=self._params.issues_per_repo,
            )
            self._list_pulls(
                tracker,
                owner,
                name,
                state="closed",
                per_page=self._params.prs_per_repo,
            )
            self._list_releases(tracker, owner, name, per_page=5)

    # --- REST primitives ------------------------------------------------------
    def _search_popular_repos(self, tracker: RestExecutionTracker, *, per_page: int) -> list[dict]:
        response = self._client.get(
            "search/repositories",
            params={
                "q": "stars:>1",
                "sort": "stars",
                "order": "desc",
                "per_page": per_page,
            },
        )
        tracker.record(response)
        payload = response.json()
        return payload.get("items", [])

    def _search_issues(self, tracker: RestExecutionTracker, query: str) -> dict:
        response = self._client.get(
            "search/issues",
            params={"q": query, "per_page": 1},
        )
        tracker.record(response)
        return response.json()

    def _count_issues(
        self,
        tracker: RestExecutionTracker,
        owner: str,
        repo: str,
        *,
        state: str,
    ) -> dict:
        return self._count_paginated(
            tracker,
            path=f"repos/{owner}/{repo}/issues",
            params={"state": state, "sort": "created", "direction": "desc"},
        )

    def _count_paginated(self, tracker: RestExecutionTracker, *, path: str, params: dict) -> dict:
        response = self._client.get(
            path,
            params={**params, "per_page": 1},
        )
        tracker.record(response)
        self._infer_total_from_response(response)
        return response.json()

    @staticmethod
    def _infer_total_from_response(response) -> int:
        link_header = response.headers.get("Link")
        if not link_header:
            payload = response.json()
            if isinstance(payload, list):
                return len(payload)
            return int(payload.get("total_count", 0))
        parsed_links = parse_header_links(link_header.rstrip(">"))
        for link in parsed_links:
            if link.get("rel") == "last":
                url = link.get("url", "")
                parsed = urlparse(url)
                query = parse_qs(parsed.query)
                page = int(query.get("page", [1])[0])
                per_page = int(query.get("per_page", [1])[0])
                return page * per_page
        return len(response.json())

    def _list_releases(self, tracker: RestExecutionTracker, owner: str, repo: str, *, per_page: int) -> list[dict]:
        response = self._client.get(
            f"repos/{owner}/{repo}/releases",
            params={"per_page": per_page},
        )
        tracker.record(response)
        return response.json()

    def _fetch_repo(self, tracker: RestExecutionTracker, owner: str, repo: str) -> dict:
        response = self._client.get(f"repos/{owner}/{repo}")
        tracker.record(response)
        return response.json()

    def _list_issues(
        self,
        tracker: RestExecutionTracker,
        owner: str,
        repo: str,
        *,
        state: str,
        per_page: int,
    ) -> list[dict]:
        response = self._client.get(
            f"repos/{owner}/{repo}/issues",
            params={
                "state": state,
                "per_page": per_page,
                "sort": "created",
                "direction": "desc",
            },
        )
        tracker.record(response)
        return response.json()

    def _list_pulls(
        self,
        tracker: RestExecutionTracker,
        owner: str,
        repo: str,
        *,
        state: str,
        per_page: int,
    ) -> list[dict]:
        response = self._client.get(
            f"repos/{owner}/{repo}/pulls",
            params={
                "state": state,
                "per_page": per_page,
            },
        )
        tracker.record(response)
        return response.json()

    def _list_org_repos(self, tracker: RestExecutionTracker, *, org: str, per_page: int) -> list[dict]:
        response = self._client.get(
            f"orgs/{org}/repos",
            params={
                "per_page": per_page,
                "sort": "stargazers",
                "type": "public",
            },
        )
        tracker.record(response)
        return response.json()

    def _list_contributors(
        self,
        tracker: RestExecutionTracker,
        owner: str,
        repo: str,
        *,
        per_page: int,
    ) -> list[dict]:
        response = self._client.get(
            f"repos/{owner}/{repo}/contributors",
            params={"per_page": per_page},
        )
        tracker.record(response)
        return response.json()

    def _list_commits(
        self,
        tracker: RestExecutionTracker,
        owner: str,
        repo: str,
        *,
        branch: str,
        per_page: int,
    ) -> list[dict]:
        response = self._client.get(
            f"repos/{owner}/{repo}/commits",
            params={
                "sha": branch,
                "per_page": per_page,
            },
        )
        tracker.record(response)
        return response.json()

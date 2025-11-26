from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable, Sequence

from dotenv import load_dotenv

from domain.models import ExperimentSettings, GraphQLParameters, QueryLevel


def _coerce_levels(raw_levels: Sequence[str] | None) -> list[QueryLevel]:
    if not raw_levels:
        return list(QueryLevel)
    return [QueryLevel.from_cli(item) for item in raw_levels]


def load_settings(
    *,
    token: str | None,
    runs: int | None,
    levels: Sequence[str] | None,
    output: str | None,
    number_of_repos: int | None,
    issues_per_repo: int | None,
    prs_per_repo: int | None,
    contributors_per_repo: int | None,
    organization: str | None,
    complex_repos: int | None,
    commits_per_repo: int | None,
) -> ExperimentSettings:
    load_dotenv()
    github_token = token or os.getenv("GITHUB_TOKEN")
    if not github_token:
        raise RuntimeError("GitHub token is required. Set GITHUB_TOKEN or pass --token.")

    resolved_runs = runs or int(os.getenv("DEFAULT_RUNS", "3"))
    resolved_levels = _coerce_levels(levels)
    output_path = Path(output or os.getenv("OUTPUT_CSV", "data/measurements.csv"))
    output_path.parent.mkdir(parents=True, exist_ok=True)

    graphql_params = GraphQLParameters(
        number_of_repos=number_of_repos or int(os.getenv("GRAPHQL_NUMBER_OF_REPOS", "5")),
        issues_per_repo=issues_per_repo or int(os.getenv("GRAPHQL_ISSUES_PER_REPO", "3")),
        prs_per_repo=prs_per_repo or int(os.getenv("GRAPHQL_PRS_PER_REPO", "3")),
        contributors_per_repo=contributors_per_repo or int(os.getenv("GRAPHQL_CONTRIBUTORS_PER_REPO", "5")),
        organization=organization or os.getenv("GRAPHQL_ORGANIZATION", "microsoft"),
        complex_repos=complex_repos or int(os.getenv("GRAPHQL_COMPLEX_REPOS", "3")),
        commits_per_repo=commits_per_repo or int(os.getenv("GRAPHQL_COMMITS_PER_REPO", "10")),
    )

    return ExperimentSettings(
        github_token=github_token,
        runs=resolved_runs,
        levels=resolved_levels,
        output_csv=output_path,
        graphql=graphql_params,
    )

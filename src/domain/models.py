from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List


JSONDict = Dict[str, Any]


class QueryLevel(str, Enum):
    SIMPLE = "simple"
    MEDIUM = "medium"
    COMPLEX = "complex"

    @classmethod
    def from_cli(cls, raw: str) -> "QueryLevel":
        normalized = raw.strip().lower()
        for level in cls:
            if level.value == normalized:
                return level
        valid = ", ".join(level.value for level in cls)
        raise ValueError(f"Unknown query level '{raw}'. Valid options: {valid}")


class APIProvider(str, Enum):
    GRAPHQL = "graphql"
    REST = "rest"


@dataclass(frozen=True)
class GraphQLParameters:
    number_of_repos: int = 5
    issues_per_repo: int = 3
    prs_per_repo: int = 3
    contributors_per_repo: int = 5
    organization: str = "microsoft"
    complex_repos: int = 3
    commits_per_repo: int = 10


@dataclass(frozen=True)
class ExperimentSettings:
    github_token: str
    runs: int
    levels: List[QueryLevel]
    output_csv: Path
    graphql: GraphQLParameters


@dataclass(frozen=True)
class MeasurementResult:
    timestamp: datetime
    api_provider: APIProvider
    query_level: QueryLevel
    iteration: int
    duration_ms: float
    response_bytes: int
    status_summary: str


@dataclass(frozen=True)
class ExecutionOutcome:
    response_json: JSONDict | None
    raw_bytes: int
    status_summary: str

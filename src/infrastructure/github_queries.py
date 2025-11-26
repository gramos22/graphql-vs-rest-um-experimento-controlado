from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict

from domain.models import GraphQLParameters, QueryLevel


@dataclass(frozen=True)
class GraphQLQueryDefinition:
    name: str
    query: str
    variables_builder: Callable[[GraphQLParameters], dict[str, object]]


LIST_POPULAR_REPOS = """
query($number_of_repos: Int!, $after: String) {
  search(query: "stars:>1 sort:stars-desc", type: REPOSITORY, first: $number_of_repos, after: $after) {
    repositoryCount
    pageInfo {
      endCursor
      hasNextPage
    }
    edges {
      node {
        ... on Repository {
          name
          stargazerCount
          url
          createdAt
          updatedAt
          releases { totalCount }
          primaryLanguage { name }
          mergedPullRequests: pullRequests(states: MERGED) { totalCount }
          closedIssues: issues(filterBy: { states: CLOSED }) { totalCount }
          totalIssues: issues { totalCount }
        }
      }
    }
  }
}
"""


LIST_POPULAR_REPOS_WITH_ACTIVITY = """
query($number_of_repos: Int!, $issues_per_repo: Int!, $prs_per_repo: Int!, $after: String) {
  search(query: "stars:>1 sort:stars-desc", type: REPOSITORY, first: $number_of_repos, after: $after) {
    repositoryCount
    pageInfo {
      endCursor
      hasNextPage
    }
    edges {
      node {
        ... on Repository {
          name
          owner { login }
          stargazerCount
          watchers { totalCount }
          primaryLanguage { name }
          issues(last: $issues_per_repo, states: OPEN, orderBy: {field: CREATED_AT, direction: DESC}) {
            nodes {
              number
              title
              createdAt
              comments { totalCount }
              author { login }
              labels(first: 5) { nodes { name } }
            }
          }
          pullRequests(last: $prs_per_repo, states: OPEN, orderBy: {field: CREATED_AT, direction: DESC}) {
            nodes {
              number
              title
              createdAt
              author { login }
              reviews { totalCount }
            }
          }
        }
      }
    }
  }
}
"""


ORGANIZATION_PORTFOLIO = """
query(
  $organization: String!,
  $repos_per_org: Int!,
  $issues_per_repo: Int!,
  $prs_per_repo: Int!,
  $contributors_per_repo: Int!,
  $commits_per_repo: Int!
) {
  organization(login: $organization) {
    name
    repositories(first: $repos_per_org, orderBy: {field: STARGAZERS, direction: DESC}) {
      nodes {
        name
        description
        url
        stargazerCount
        forkCount
        defaultBranchRef {
          name
          target {
            ... on Commit {
              history(first: $commits_per_repo) {
                totalCount
                nodes {
                  oid
                  committedDate
                  additions
                  deletions
                  author {
                    name
                    email
                    user { login }
                  }
                }
              }
            }
          }
        }
        collaborators(first: $contributors_per_repo) {
          totalCount
          nodes {
            login
            name
            contributionsCollection {
              totalCommitContributions
            }
          }
        }
        releases(last: 5) {
          totalCount
          nodes {
            name
            tagName
            createdAt
            isDraft
          }
        }
        issues(last: $issues_per_repo, states: OPEN) {
          totalCount
          nodes {
            number
            title
            createdAt
            author { login }
            labels(first: 5) { nodes { name } }
          }
        }
        pullRequests(last: $prs_per_repo, states: MERGED) {
          totalCount
          nodes {
            number
            title
            mergedAt
            commits { totalCount }
            author { login }
          }
        }
      }
    }
  }
}
"""


definition_map: Dict[QueryLevel, GraphQLQueryDefinition] = {
    QueryLevel.SIMPLE: GraphQLQueryDefinition(
        name="list_popular_repos",
        query=LIST_POPULAR_REPOS,
        variables_builder=lambda params: {
            "number_of_repos": params.number_of_repos,
            "after": None,
        },
    ),
    QueryLevel.MEDIUM: GraphQLQueryDefinition(
        name="list_popular_repos_with_activity",
        query=LIST_POPULAR_REPOS_WITH_ACTIVITY,
        variables_builder=lambda params: {
            "number_of_repos": params.number_of_repos,
            "issues_per_repo": params.issues_per_repo,
            "prs_per_repo": params.prs_per_repo,
            "after": None,
        },
    ),
    QueryLevel.COMPLEX: GraphQLQueryDefinition(
        name="organization_portfolio",
        query=ORGANIZATION_PORTFOLIO,
        variables_builder=lambda params: {
            "organization": params.organization,
            "repos_per_org": params.complex_repos,
            "issues_per_repo": params.issues_per_repo,
            "prs_per_repo": params.prs_per_repo,
            "contributors_per_repo": params.contributors_per_repo,
            "commits_per_repo": params.commits_per_repo,
        },
    ),
}


class GraphQLQueryRepository:
    def __init__(self) -> None:
        self._definitions = definition_map

    def get(self, level: QueryLevel) -> GraphQLQueryDefinition:
        try:
            return self._definitions[level]
        except KeyError as exc:  # pragma: no cover - defensive guard
            raise ValueError(f"Query level {level} not configured") from exc

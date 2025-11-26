from __future__ import annotations

import argparse
import logging
from typing import Sequence

from application.measurement_service import MeasurementService
from application.runners import GraphQLRunner, RestRunner
from infrastructure.config import load_settings
from infrastructure.github_queries import GraphQLQueryRepository
from infrastructure.http_clients import GraphQLClient, RestClient
from infrastructure.storage import CsvMeasurementWriter


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Executa o experimento de medições GraphQL vs REST",
    )
    parser.add_argument("--token", help="Personal access token do GitHub (ou defina GITHUB_TOKEN)")
    parser.add_argument("--runs", type=int, help="Número de repetições por tratamento")
    parser.add_argument(
        "--levels",
        nargs="+",
        help="Subconjunto de níveis a executar: simple medium complex",
    )
    parser.add_argument("--output", help="Caminho do CSV (padrão data/measurements.csv)")
    parser.add_argument("--number-of-repos", type=int, help="Quantidade de repositórios por nível")
    parser.add_argument("--issues-per-repo", type=int, help="Issues abertas coletadas nas consultas média/complexa")
    parser.add_argument("--prs-per-repo", type=int, help="Pull requests coletados nas consultas média/complexa")
    parser.add_argument("--contributors-per-repo", type=int, help="Colaboradores coletados nas consultas complexas")
    parser.add_argument("--organization", help="Organização alvo para consultas complexas")
    parser.add_argument("--complex-repos", type=int, help="Repositórios da organização nas consultas complexas")
    parser.add_argument("--commits-per-repo", type=int, help="Profundidade do histórico de commits nas consultas complexas")
    parser.add_argument(
        "--log-level",
        default="INFO",
        help="Nível de log do Python (DEBUG, INFO, WARNING, ...)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="[%(levelname)s] %(name)s - %(message)s",
    )

    settings = load_settings(
        token=args.token,
        runs=args.runs,
        levels=args.levels,
        output=args.output,
        number_of_repos=args.number_of_repos,
        issues_per_repo=args.issues_per_repo,
        prs_per_repo=args.prs_per_repo,
        contributors_per_repo=args.contributors_per_repo,
        organization=args.organization,
        complex_repos=args.complex_repos,
        commits_per_repo=args.commits_per_repo,
    )

    graphql_client = GraphQLClient(settings.github_token)
    rest_client = RestClient(settings.github_token)
    repository = GraphQLQueryRepository()
    writer = CsvMeasurementWriter(settings.output_csv)

    graphql_runner = GraphQLRunner(graphql_client, repository, settings.graphql)
    rest_runner = RestRunner(rest_client, settings.graphql)

    service = MeasurementService(graphql_runner, rest_runner, writer)
    service.run(settings)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

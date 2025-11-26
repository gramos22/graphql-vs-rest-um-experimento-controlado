from __future__ import annotations

import logging
from typing import Protocol

from domain.models import APIProvider, ExperimentSettings, MeasurementResult, QueryLevel


class QueryExecutor(Protocol):
    def execute(self, level: QueryLevel, iteration: int) -> MeasurementResult: ...


class MeasurementWriter(Protocol):
    def persist(self, measurement: MeasurementResult) -> None: ...


class MeasurementService:
    def __init__(self, graphql_executor: QueryExecutor, rest_executor: QueryExecutor, writer: MeasurementWriter) -> None:
        self._executors = {
            APIProvider.GRAPHQL: graphql_executor,
            APIProvider.REST: rest_executor,
        }
        self._writer = writer
        self._logger = logging.getLogger(self.__class__.__name__)

    def run(self, settings: ExperimentSettings) -> list[MeasurementResult]:
        results: list[MeasurementResult] = []
        for level in settings.levels:
            for provider, executor in self._executors.items():
                self._logger.info("Executando %s / %s", provider.value.upper(), level.value)
                for iteration in range(1, settings.runs + 1):
                    measurement = executor.execute(level, iteration)
                    results.append(measurement)
                    self._writer.persist(measurement)
                    self._logger.debug(
                        "Medição salva %s/%s iteração %s: %.2f ms, %s bytes",
                        provider.value,
                        level.value,
                        iteration,
                        measurement.duration_ms,
                        measurement.response_bytes,
                    )
        return results

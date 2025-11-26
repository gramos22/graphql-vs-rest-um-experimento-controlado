from __future__ import annotations

from pathlib import Path

import pandas as pd

from domain.models import MeasurementResult


class CsvMeasurementWriter:
    def __init__(self, output_path: Path) -> None:
        self._path = output_path

    def persist(self, measurement: MeasurementResult) -> None:
        record = {
            "timestamp": measurement.timestamp.isoformat(),
            "api_provider": measurement.api_provider.value,
            "query_level": measurement.query_level.value,
            "iteration": measurement.iteration,
            "duration_ms": round(measurement.duration_ms, 3),
            "response_bytes": measurement.response_bytes,
            "status_summary": measurement.status_summary,
        }
        header = not self._path.exists()
        df = pd.DataFrame([record])
        df.to_csv(self._path, mode="a", header=header, index=False)

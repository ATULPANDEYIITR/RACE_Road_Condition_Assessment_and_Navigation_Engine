"""CSV input helpers for RACE."""

from __future__ import annotations

import csv
from pathlib import Path

from .models import DataValidationError, RoadSegment

REQUIRED_COLUMNS = {
    "segment_id",
    "start_node",
    "end_node",
    "roughness",
    "potholes_per_km",
    "crack_severity",
    "drainage_severity",
}
OPTIONAL_NUMERIC_COLUMNS = {
    "distance_km",
    "speed_limit_kph",
    "start_lat",
    "start_lon",
    "end_lat",
    "end_lon",
}


def _optional_float(row: dict[str, str], column: str) -> float | None:
    value = row.get(column, "")
    if value is None or not value.strip():
        return None
    try:
        return float(value)
    except ValueError as exc:
        raise DataValidationError(f"{column} must be numeric") from exc


def _required_float(row: dict[str, str], column: str) -> float:
    value = row.get(column, "")
    if value is None or not value.strip():
        raise DataValidationError(f"{column} is required")
    try:
        return float(value)
    except ValueError as exc:
        raise DataValidationError(f"{column} must be numeric") from exc


def _parse_bool(value: str | None, column: str) -> bool:
    normalized = (value or "").strip().lower()
    if normalized in ("", "false", "0", "no", "n"):
        return False
    if normalized in ("true", "1", "yes", "y"):
        return True
    raise DataValidationError(f"{column} must be true/false, yes/no, or 1/0")


def load_segments(path: str | Path) -> list[RoadSegment]:
    """Load and validate road segments from a UTF-8 CSV file."""
    source = Path(path)
    try:
        with source.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames is None:
                raise DataValidationError("CSV file is empty or has no header row")
            if len(reader.fieldnames) != len(set(reader.fieldnames)):
                raise DataValidationError("CSV header contains duplicate column names")
            missing = sorted(REQUIRED_COLUMNS - set(reader.fieldnames))
            if missing:
                raise DataValidationError(
                    "CSV is missing required columns: " + ", ".join(missing)
                )
            segments: list[RoadSegment] = []
            for row_number, row in enumerate(reader, start=2):
                try:
                    if None in row:
                        raise DataValidationError("row contains more values than the header")
                    if not any((value or "").strip() for value in row.values()):
                        continue
                    speed_limit = _optional_float(row, "speed_limit_kph")
                    kwargs: dict[str, object] = {
                        "segment_id": row.get("segment_id", ""),
                        "start_node": row.get("start_node", ""),
                        "end_node": row.get("end_node", ""),
                        "distance_km": _optional_float(row, "distance_km"),
                        "roughness": _required_float(row, "roughness"),
                        "potholes_per_km": _required_float(row, "potholes_per_km"),
                        "crack_severity": _required_float(row, "crack_severity"),
                        "drainage_severity": _required_float(row, "drainage_severity"),
                        "speed_limit_kph": 50.0 if speed_limit is None else speed_limit,
                        "one_way": _parse_bool(row.get("one_way"), "one_way"),
                    }
                    for column in OPTIONAL_NUMERIC_COLUMNS - {
                        "distance_km",
                        "speed_limit_kph",
                    }:
                        kwargs[column] = _optional_float(row, column)
                    segments.append(RoadSegment(**kwargs))  # type: ignore[arg-type]
                except (DataValidationError, TypeError) as exc:
                    raise DataValidationError(f"CSV row {row_number}: {exc}") from exc
    except UnicodeDecodeError as exc:
        raise DataValidationError("CSV file must use UTF-8 encoding") from exc
    except OSError as exc:
        raise DataValidationError(f"cannot read CSV file '{source}': {exc}") from exc

    if not segments:
        raise DataValidationError("CSV contains no road segments")
    return segments

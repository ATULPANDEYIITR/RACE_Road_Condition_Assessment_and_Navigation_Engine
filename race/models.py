"""Validated domain models for road condition assessment."""

from __future__ import annotations

import math
from dataclasses import dataclass


class DataValidationError(ValueError):
    """Raised when road network data is invalid."""


def _finite_number(name: str, value: float, *, minimum: float = 0.0) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DataValidationError(f"{name} must be a number")
    numeric = float(value)
    if not math.isfinite(numeric) or numeric < minimum:
        raise DataValidationError(f"{name} must be finite and at least {minimum:g}")
    return numeric


def haversine_km(
    start_lat: float, start_lon: float, end_lat: float, end_lon: float
) -> float:
    """Calculate great-circle distance between two coordinates in kilometres."""
    values = (start_lat, start_lon, end_lat, end_lon)
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) for value in values):
        raise DataValidationError("coordinates must be numeric")
    lat1, lon1, lat2, lon2 = (float(value) for value in values)
    if not all(math.isfinite(value) for value in (lat1, lon1, lat2, lon2)):
        raise DataValidationError("coordinates must be finite")
    if not (-90 <= lat1 <= 90 and -90 <= lat2 <= 90):
        raise DataValidationError("latitude must be between -90 and 90")
    if not (-180 <= lon1 <= 180 and -180 <= lon2 <= 180):
        raise DataValidationError("longitude must be between -180 and 180")

    radius_km = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    haversine = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    return 2 * radius_km * math.asin(math.sqrt(min(1.0, haversine)))


@dataclass(frozen=True, slots=True)
class RoadSegment:
    """A road link between two named network nodes.

    Condition input scales: roughness, crack severity and drainage severity are
    0-10 (higher is worse); potholes are counted per kilometre. Coordinates are
    optional, but when supplied they must be supplied as all four values.
    """

    segment_id: str
    start_node: str
    end_node: str
    distance_km: float | None
    roughness: float
    potholes_per_km: float
    crack_severity: float
    drainage_severity: float
    speed_limit_kph: float = 50.0
    one_way: bool = False
    start_lat: float | None = None
    start_lon: float | None = None
    end_lat: float | None = None
    end_lon: float | None = None

    def __post_init__(self) -> None:
        for field_name in ("segment_id", "start_node", "end_node"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise DataValidationError(f"{field_name} must be a non-empty string")
            if value != value.strip():
                object.__setattr__(self, field_name, value.strip())
        if self.start_node == self.end_node:
            raise DataValidationError("start_node and end_node must be different")
        if not isinstance(self.one_way, bool):
            raise DataValidationError("one_way must be a boolean")

        for field_name in ("roughness", "crack_severity", "drainage_severity"):
            value = _finite_number(field_name, getattr(self, field_name))
            if value > 10:
                raise DataValidationError(f"{field_name} must be between 0 and 10")
            object.__setattr__(self, field_name, value)
        object.__setattr__(
            self,
            "potholes_per_km",
            _finite_number("potholes_per_km", self.potholes_per_km),
        )
        object.__setattr__(
            self,
            "speed_limit_kph",
            _finite_number("speed_limit_kph", self.speed_limit_kph, minimum=0.001),
        )

        coordinate_names = ("start_lat", "start_lon", "end_lat", "end_lon")
        supplied = [getattr(self, name) is not None for name in coordinate_names]
        if any(supplied) and not all(supplied):
            raise DataValidationError("provide all four endpoint coordinates or none")
        if all(supplied):
            raw_coords = [getattr(self, name) for name in coordinate_names]
            # Validate original values before converting, so booleans are not
            # silently accepted as coordinates.
            haversine_km(*raw_coords)
            coords = [float(value) for value in raw_coords]
            for name, value in zip(coordinate_names, coords, strict=True):
                object.__setattr__(self, name, value)

        if self.distance_km is None:
            if not all(supplied):
                raise DataValidationError(
                    "distance_km is required when endpoint coordinates are absent"
                )
            distance = haversine_km(*[getattr(self, name) for name in coordinate_names])
        else:
            distance = _finite_number("distance_km", self.distance_km, minimum=0.0)
        if distance <= 0:
            raise DataValidationError("distance_km must be greater than zero")
        object.__setattr__(self, "distance_km", distance)

    @property
    def condition_score(self) -> float:
        """Return a 0-100 score, where 100 means the best assessed condition."""
        normalized_risk = (
            0.40 * min(self.roughness / 10.0, 1.0)
            + 0.25 * min(self.potholes_per_km / 20.0, 1.0)
            + 0.20 * min(self.crack_severity / 10.0, 1.0)
            + 0.15 * min(self.drainage_severity / 10.0, 1.0)
        )
        return round(100.0 * (1.0 - normalized_risk), 2)

    @property
    def condition_category(self) -> str:
        score = self.condition_score
        if score >= 85:
            return "Excellent"
        if score >= 70:
            return "Good"
        if score >= 50:
            return "Fair"
        if score >= 30:
            return "Poor"
        return "Critical"

    @property
    def estimated_minutes(self) -> float:
        """Estimate travel time with a conservative condition speed adjustment."""
        condition_factor = 0.5 + 0.5 * (self.condition_score / 100.0)
        effective_speed = self.speed_limit_kph * condition_factor
        return (float(self.distance_km) / effective_speed) * 60.0


@dataclass(frozen=True, slots=True)
class RouteResult:
    origin: str
    destination: str
    nodes: tuple[str, ...]
    segment_ids: tuple[str, ...]
    distance_km: float
    estimated_minutes: float
    average_condition_score: float
    optimization_cost: float
    condition_weight: float

    def to_dict(self) -> dict[str, object]:
        return {
            "origin": self.origin,
            "destination": self.destination,
            "nodes": list(self.nodes),
            "segment_ids": list(self.segment_ids),
            "distance_km": round(self.distance_km, 3),
            "estimated_minutes": round(self.estimated_minutes, 2),
            "average_condition_score": round(self.average_condition_score, 2),
            "optimization_cost": round(self.optimization_cost, 3),
            "condition_weight": self.condition_weight,
        }

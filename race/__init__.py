"""RACE: Road Assessment and Condition-aware routing Engine."""

from .models import DataValidationError, RoadSegment, RouteResult, haversine_km
from .network import RoadNetwork, RouteNotFoundError

__all__ = [
    "DataValidationError",
    "RoadNetwork",
    "RoadSegment",
    "RouteNotFoundError",
    "RouteResult",
    "haversine_km",
]

__version__ = "1.0.0"

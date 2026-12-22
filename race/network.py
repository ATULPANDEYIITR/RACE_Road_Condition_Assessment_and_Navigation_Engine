"""Road network assessment and condition-aware path finding."""

from __future__ import annotations

import heapq
import math
from collections import defaultdict
from collections.abc import Iterable

from .models import DataValidationError, RoadSegment, RouteResult


class RouteNotFoundError(ValueError):
    """Raised when the requested nodes are not connected in the requested direction."""


class RoadNetwork:
    """Validated road graph with Dijkstra-based route selection."""

    def __init__(self, segments: Iterable[RoadSegment]) -> None:
        segment_list = list(segments)
        if not segment_list:
            raise DataValidationError("road network must contain at least one segment")

        by_id: dict[str, RoadSegment] = {}
        adjacency: dict[str, list[tuple[str, RoadSegment]]] = defaultdict(list)
        nodes: set[str] = set()
        for segment in segment_list:
            if not isinstance(segment, RoadSegment):
                raise DataValidationError("all network entries must be RoadSegment values")
            if segment.segment_id in by_id:
                raise DataValidationError(f"duplicate segment_id: {segment.segment_id}")
            by_id[segment.segment_id] = segment
            adjacency[segment.start_node].append((segment.end_node, segment))
            if not segment.one_way:
                adjacency[segment.end_node].append((segment.start_node, segment))
            nodes.update((segment.start_node, segment.end_node))

        self._segments = tuple(segment_list)
        self._adjacency = {
            node: tuple(sorted(edges, key=lambda item: (item[0], item[1].segment_id)))
            for node, edges in adjacency.items()
        }
        self._nodes = frozenset(nodes)

    @property
    def segments(self) -> tuple[RoadSegment, ...]:
        return self._segments

    def assess(self) -> list[dict[str, object]]:
        """Return all segment assessments, worst condition first."""
        reports = [
            {
                "segment_id": segment.segment_id,
                "start_node": segment.start_node,
                "end_node": segment.end_node,
                "distance_km": round(float(segment.distance_km), 3),
                "condition_score": segment.condition_score,
                "condition_category": segment.condition_category,
                "estimated_minutes": round(segment.estimated_minutes, 2),
            }
            for segment in self._segments
        ]
        return sorted(reports, key=lambda item: (item["condition_score"], item["segment_id"]))

    def route(
        self, origin: str, destination: str, *, condition_weight: float = 2.0
    ) -> RouteResult:
        """Find the least-cost route, balancing distance and road condition.

        Edge cost is distance_km * (1 + condition_weight * (1 - score / 100)).
        A weight of zero selects the shortest-distance route. Higher values
        increasingly favour roads in better assessed condition.
        """
        if not isinstance(origin, str) or not origin.strip():
            raise DataValidationError("origin must be a non-empty node name")
        if not isinstance(destination, str) or not destination.strip():
            raise DataValidationError("destination must be a non-empty node name")
        origin, destination = origin.strip(), destination.strip()
        if isinstance(condition_weight, bool) or not isinstance(condition_weight, (int, float)):
            raise DataValidationError("condition_weight must be a number between 0 and 10")
        weight = float(condition_weight)
        if not math.isfinite(weight) or not 0 <= weight <= 10:
            raise DataValidationError("condition_weight must be finite and between 0 and 10")
        if origin not in self._nodes:
            raise DataValidationError(f"unknown origin node: {origin}")
        if destination not in self._nodes:
            raise DataValidationError(f"unknown destination node: {destination}")
        if origin == destination:
            return RouteResult(origin, destination, (origin,), (), 0.0, 0.0, 100.0, 0.0, weight)

        distances: dict[str, float] = {origin: 0.0}
        previous: dict[str, tuple[str, RoadSegment]] = {}
        queue: list[tuple[float, str]] = [(0.0, origin)]
        settled: set[str] = set()

        while queue:
            current_cost, current = heapq.heappop(queue)
            if current in settled:
                continue
            settled.add(current)
            if current == destination:
                break
            for neighbour, segment in self._adjacency.get(current, ()):
                if neighbour in settled:
                    continue
                edge_cost = float(segment.distance_km) * (
                    1.0 + weight * (1.0 - segment.condition_score / 100.0)
                )
                candidate = current_cost + edge_cost
                if candidate < distances.get(neighbour, math.inf):
                    distances[neighbour] = candidate
                    previous[neighbour] = (current, segment)
                    heapq.heappush(queue, (candidate, neighbour))

        if destination not in distances:
            raise RouteNotFoundError(
                f"no route from {origin} to {destination} using the available road directions"
            )

        route_segments: list[RoadSegment] = []
        route_nodes = [destination]
        cursor = destination
        while cursor != origin:
            predecessor, segment = previous[cursor]
            route_segments.append(segment)
            cursor = predecessor
            route_nodes.append(cursor)
        route_segments.reverse()
        route_nodes.reverse()

        total_distance = sum(float(segment.distance_km) for segment in route_segments)
        total_minutes = sum(segment.estimated_minutes for segment in route_segments)
        average_score = sum(
            float(segment.distance_km) * segment.condition_score for segment in route_segments
        ) / total_distance
        return RouteResult(
            origin=origin,
            destination=destination,
            nodes=tuple(route_nodes),
            segment_ids=tuple(segment.segment_id for segment in route_segments),
            distance_km=round(total_distance, 3),
            estimated_minutes=round(total_minutes, 2),
            average_condition_score=round(average_score, 2),
            optimization_cost=round(distances[destination], 3),
            condition_weight=weight,
        )

"""Command-line interface for road assessment and route planning."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from .io import load_segments
from .models import DataValidationError
from .network import RoadNetwork, RouteNotFoundError


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="race",
        description="Assess road condition and calculate condition-aware routes.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    assess_parser = subparsers.add_parser("assess", help="score and classify every road segment")
    assess_parser.add_argument("--input", required=True, help="path to road network CSV")
    assess_parser.add_argument(
        "--format", choices=("text", "json"), default="text", help="output format"
    )

    route_parser = subparsers.add_parser("route", help="find a route between two network nodes")
    route_parser.add_argument("--input", required=True, help="path to road network CSV")
    route_parser.add_argument("--origin", required=True, help="starting node identifier")
    route_parser.add_argument("--destination", required=True, help="destination node identifier")
    route_parser.add_argument(
        "--condition-weight",
        type=float,
        default=2.0,
        help="condition penalty weight from 0 (shortest) to 10 (condition-first)",
    )
    route_parser.add_argument(
        "--format", choices=("text", "json"), default="text", help="output format"
    )
    return parser


def _render_assessment(reports: list[dict[str, object]]) -> str:
    headings = ("SEGMENT", "FROM", "TO", "SCORE", "CATEGORY", "KM")
    rows = [
        (
            str(item["segment_id"]),
            str(item["start_node"]),
            str(item["end_node"]),
            f"{float(item['condition_score']):.2f}",
            str(item["condition_category"]),
            f"{float(item['distance_km']):.3f}",
        )
        for item in reports
    ]
    widths = [max(len(headings[index]), *(len(row[index]) for row in rows)) for index in range(len(headings))]
    line = "  ".join(value.ljust(widths[index]) for index, value in enumerate(headings))
    divider = "  ".join("-" * width for width in widths)
    body = ["  ".join(value.ljust(widths[index]) for index, value in enumerate(row)) for row in rows]
    return "\n".join([line, divider, *body])


def _render_route(route: dict[str, object]) -> str:
    return "\n".join(
        (
            f"Route: {route['origin']} -> {route['destination']}",
            f"Nodes: {' -> '.join(route['nodes'])}",
            f"Road segments: {', '.join(route['segment_ids']) or '(none)'}",
            f"Distance: {route['distance_km']} km",
            f"Estimated time: {route['estimated_minutes']} minutes",
            f"Distance-weighted condition: {route['average_condition_score']}/100",
            f"Optimization cost: {route['optimization_cost']}",
        )
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        network = RoadNetwork(load_segments(args.input))
        if args.command == "assess":
            reports = network.assess()
            print(json.dumps(reports, indent=2) if args.format == "json" else _render_assessment(reports))
            return 0

        route = network.route(
            args.origin, args.destination, condition_weight=args.condition_weight
        )
        result = route.to_dict()
        print(json.dumps(result, indent=2) if args.format == "json" else _render_route(result))
        return 0
    except (DataValidationError, RouteNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

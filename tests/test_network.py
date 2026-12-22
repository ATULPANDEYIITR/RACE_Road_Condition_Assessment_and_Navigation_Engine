import unittest

from race.models import DataValidationError, RoadSegment
from race.network import RoadNetwork, RouteNotFoundError


def segment(segment_id, start, end, distance, roughness=0, *, one_way=False):
    return RoadSegment(
        segment_id=segment_id,
        start_node=start,
        end_node=end,
        distance_km=distance,
        roughness=roughness,
        potholes_per_km=0,
        crack_severity=0,
        drainage_severity=0,
        one_way=one_way,
    )


class RoadNetworkTests(unittest.TestCase):
    def setUp(self):
        self.network = RoadNetwork(
            [
                segment("short-1", "A", "B", 2, 10),
                segment("short-2", "B", "D", 2, 10),
                segment("safe-1", "A", "C", 3),
                segment("safe-2", "C", "D", 3),
            ]
        )

    def test_weight_zero_selects_shortest_route(self):
        route = self.network.route("A", "D", condition_weight=0)
        self.assertEqual(route.segment_ids, ("short-1", "short-2"))
        self.assertEqual(route.distance_km, 4.0)

    def test_condition_weight_can_prefer_safer_detour(self):
        route = self.network.route("A", "D", condition_weight=2)
        self.assertEqual(route.segment_ids, ("safe-1", "safe-2"))
        self.assertEqual(route.distance_km, 6.0)
        self.assertGreater(route.average_condition_score, 90)

    def test_same_node_route_is_empty(self):
        route = self.network.route("A", "A")
        self.assertEqual(route.nodes, ("A",))
        self.assertEqual(route.segment_ids, ())
        self.assertEqual(route.distance_km, 0.0)

    def test_unknown_node_is_rejected(self):
        with self.assertRaises(DataValidationError):
            self.network.route("unknown", "A")

    def test_disconnected_destination_raises(self):
        isolated = RoadNetwork([segment("xy", "X", "Y", 1), segment("zw", "Z", "W", 1)])
        with self.assertRaises(RouteNotFoundError):
            isolated.route("X", "Z")

    def test_one_way_segment_blocks_reverse_route(self):
        directed = RoadNetwork([segment("directed", "A", "B", 1, one_way=True)])
        with self.assertRaises(RouteNotFoundError):
            directed.route("B", "A")
        self.assertEqual(directed.route("A", "B").segment_ids, ("directed",))

    def test_condition_weight_validation(self):
        for value in (-1, 11, float("inf")):
            with self.subTest(value=value), self.assertRaises(DataValidationError):
                self.network.route("A", "D", condition_weight=value)

    def test_duplicate_segment_ids_are_rejected(self):
        with self.assertRaises(DataValidationError):
            RoadNetwork([segment("same", "A", "B", 1), segment("same", "B", "C", 1)])

    def test_assess_sorts_worst_first(self):
        reports = self.network.assess()
        self.assertEqual(reports[0]["segment_id"], "short-1")


if __name__ == "__main__":
    unittest.main()

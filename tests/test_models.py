import math
import unittest

from race.models import DataValidationError, RoadSegment, haversine_km


def make_segment(**overrides):
    values = {
        "segment_id": "S1",
        "start_node": "A",
        "end_node": "B",
        "distance_km": 5.0,
        "roughness": 3.0,
        "potholes_per_km": 2.0,
        "crack_severity": 2.0,
        "drainage_severity": 1.0,
    }
    values.update(overrides)
    return RoadSegment(**values)


class RoadSegmentTests(unittest.TestCase):
    def test_weighted_score_and_category(self):
        segment = make_segment()
        self.assertEqual(segment.condition_score, 80.0)
        self.assertEqual(segment.condition_category, "Good")

    def test_worst_inputs_are_capped(self):
        segment = make_segment(
            roughness=10, potholes_per_km=100, crack_severity=10, drainage_severity=10
        )
        self.assertEqual(segment.condition_score, 0.0)
        self.assertEqual(segment.condition_category, "Critical")

    def test_score_never_exceeds_one_hundred(self):
        segment = make_segment(
            roughness=0, potholes_per_km=0, crack_severity=0, drainage_severity=0
        )
        self.assertEqual(segment.condition_score, 100.0)

    def test_rejects_out_of_range_severity(self):
        with self.assertRaises(DataValidationError):
            make_segment(roughness=10.1)

    def test_rejects_non_finite_values(self):
        with self.assertRaises(DataValidationError):
            make_segment(potholes_per_km=math.inf)

    def test_rejects_negative_distance(self):
        with self.assertRaises(DataValidationError):
            make_segment(distance_km=-1)

    def test_computes_distance_from_coordinates(self):
        segment = make_segment(
            distance_km=None,
            start_lat=0,
            start_lon=0,
            end_lat=0,
            end_lon=1,
        )
        self.assertAlmostEqual(segment.distance_km, 111.195, delta=0.1)

    def test_rejects_partial_coordinates(self):
        with self.assertRaises(DataValidationError):
            make_segment(start_lat=10)

    def test_rejects_boolean_coordinates(self):
        with self.assertRaises(DataValidationError):
            make_segment(start_lat=True, start_lon=0, end_lat=1, end_lon=1)

    def test_haversine_rejects_invalid_latitude(self):
        with self.assertRaises(DataValidationError):
            haversine_km(91, 0, 0, 0)

    def test_estimated_travel_time_is_positive(self):
        self.assertGreater(make_segment().estimated_minutes, 0)


if __name__ == "__main__":
    unittest.main()

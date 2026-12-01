import math
import unittest

from haversine_tools import EARTH_RADIUS_KM, haversine


class HaversineTests(unittest.TestCase):
    def assert_close(self, got, want, eps=1e-6):
        self.assertLess(abs(got - want), eps, f"got {got}, want {want}")

    def test_identical_points_are_zero(self):
        self.assertEqual(haversine(51.5, -0.1, 51.5, -0.1), 0.0)

    def test_same_point_with_antipodal_longitude_spellings(self):
        # -180 and 180 are the same meridian; wrapping must make this 0.
        self.assertEqual(haversine(0.0, -180.0, 0.0, 180.0), 0.0)

    def test_one_degree_of_latitude(self):
        # One degree of latitude is R * (pi / 180) km on a sphere.
        want = EARTH_RADIUS_KM * math.pi / 180.0
        self.assert_close(haversine(0.0, 0.0, 1.0, 0.0), want)

    def test_one_degree_of_longitude_at_equator(self):
        want = EARTH_RADIUS_KM * math.pi / 180.0
        self.assert_close(haversine(0.0, 0.0, 0.0, 1.0), want)

    def test_longitude_shrinks_with_latitude(self):
        at_equator = haversine(0.0, 0.0, 0.0, 1.0)
        at_60 = haversine(60.0, 0.0, 60.0, 1.0)
        self.assert_close(at_60, at_equator * math.cos(math.radians(60.0)), eps=1e-3)

    def test_known_city_pair(self):
        # London Heathrow to New York JFK is roughly 5540 km on a sphere.
        got = haversine(51.4700, -0.4543, 40.6413, -73.7781)
        self.assert_close(got, 5540.0, eps=10.0)

    def test_antipodal_points_are_half_circumference(self):
        want = EARTH_RADIUS_KM * math.pi
        got = haversine(0.0, 0.0, 0.0, 180.0)
        self.assert_close(got, want, eps=1e-6)

    def test_latitude_is_clamped(self):
        # A latitude a hair over the pole must not blow up or wrap around.
        self.assertEqual(haversine(90.0000001, 0.0, 90.0, 0.0), 0.0)
        self.assertEqual(haversine(-90.0000001, 0.0, -90.0, 0.0), 0.0)

    def test_longitude_wraps_across_antimeridian(self):
        # 179E to 179W is 2 degrees of longitude, not 358.
        want = haversine(0.0, 0.0, 0.0, 2.0)
        got = haversine(0.0, 179.0, 0.0, -179.0)
        self.assert_close(got, want)

    def test_longitude_beyond_360_wraps(self):
        self.assert_close(haversine(0.0, 0.0, 0.0, 361.0), haversine(0.0, 0.0, 0.0, 1.0))

    def test_symmetry(self):
        a = haversine(12.0, 34.0, -56.0, 78.0)
        b = haversine(-56.0, 78.0, 12.0, 34.0)
        self.assert_close(a, b)

    def test_result_is_float(self):
        self.assertIsInstance(haversine(0.0, 0.0, 1.0, 1.0), float)


if __name__ == "__main__":
    unittest.main()

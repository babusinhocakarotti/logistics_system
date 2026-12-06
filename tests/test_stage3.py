import os
import tempfile
import unittest
from models import (
    StandardPackage,
    ExpressPackage,
    FragilePackage,
    Hub,
    Courier,
    Route,
    Weight,
    DuplicateTrackingError,
    CapacityExceededError,
    InvalidRouteError,
    PersistenceError,
)
from services import DeliverySystem
from services.algorithms import AnomalyDetector


class TestStage3Logistics(unittest.TestCase):
    def setUp(self):
        self.system = DeliverySystem()

    def test_polymorphic_shipping_fee_and_instructions(self):
        std = StandardPackage("S1", "Kadikoy", Weight(12.0, "kg"), 3, "A", "B")
        exp = ExpressPackage("E1", "Besiktas", Weight(4.0, "kg"), 1, "A", "B")
        frg = FragilePackage("F1", "Sisli", Weight(4.0, "kg"), 2, "A", "B")

        fees = [self.system.calculate_estimated_cost(p) for p in (std, exp, frg)]
        # Standard (>10kg %10 indirim): (35 + 12*12.5)*0.9 = 166.5
        # Express: (35 + 4*12.5)*1.5 + 25 = 152.5
        # Fragile: (35 + 4*12.5)*1.2 + 15 = 117.0
        self.assertEqual(fees, [166.5, 152.5, 117.0])
        self.assertNotEqual(std.get_handling_instructions(), exp.get_handling_instructions())

    def test_custom_exceptions(self):
        p1 = StandardPackage("TRK1", "Kadikoy", Weight(10.0, "kg"), 2, "A", "B")
        c1 = Courier("C1", "Ali", Weight(5.0, "kg"))
        self.system.register_courier(c1)
        self.system.register_package(p1, strict=True)

        with self.assertRaises(DuplicateTrackingError):
            self.system.register_package(p1, strict=True)

        with self.assertRaises(CapacityExceededError):
            self.system.assign_package_to_courier("TRK1", "C1", strict=True)

    def test_dijkstra_shortest_path(self):
        h1 = Hub("H1", "Kadikoy", (40.99, 29.02))
        h2 = Hub("H2", "Uskudar", (41.02, 29.01))
        h3 = Hub("H3", "Besiktas", (41.04, 29.00))
        for h in (h1, h2, h3):
            self.system.register_hub(h)

        self.system.add_route(Route(h1, h2, 5.0))
        self.system.add_route(Route(h2, h3, 4.0))
        self.system.add_route(Route(h1, h3, 20.0))

        path, dist = self.system.get_shortest_route("H1", "H3")
        self.assertEqual(path, ["H1", "H2", "H3"])
        self.assertEqual(dist, 9.0)

        with self.assertRaises(InvalidRouteError):
            self.system.get_shortest_route("H3", "H1")

    def test_anomaly_detection_and_analytics(self):
        self.system.register_package(StandardPackage("P1", "Kadikoy", Weight(2.0, "kg"), 3, "A", "B"))
        self.system.register_package(StandardPackage("P2", "Kadikoy", Weight(2.0, "kg"), 3, "A", "B"))
        self.system.register_package(ExpressPackage("P3", "Besiktas", Weight(50.0, "kg"), 1, "A", "B"))

        anomalies = self.system.detect_anomalies(AnomalyDetector(weight_outlier_multiplier=2.0, max_ops_in_window=10))
        self.assertTrue(any(a["rule"] == "WEIGHT_OUTLIER" and a["tracking_id"] == "P3" for a in anomalies))

        analytics = self.system.get_analytics()
        self.assertEqual(analytics["total_packages"], 3)
        self.assertEqual(analytics["top_3_destinations"][0]["destination"], "Kadikoy")

    def test_json_persistence_roundtrip_and_corrupt_file(self):
        self.system.register_package(ExpressPackage("EXP1", "Sisli", Weight(3.5, "kg"), 1, "A", "B"))
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "state.json")
            self.system.save_to_file(path)

            loaded_sys = DeliverySystem()
            loaded_sys.load_from_file(path)
            pkg = loaded_sys.find_package("EXP1")
            self.assertIsNotNone(pkg)
            self.assertEqual(pkg.package_type, "Express")
            self.assertEqual(len(loaded_sys.operation_logs), 1)

            corrupt_path = os.path.join(tmpdir, "corrupt.json")
            with open(corrupt_path, "w", encoding="utf-8") as f:
                f.write("{invalid json!!!")
            with self.assertRaises(PersistenceError):
                loaded_sys.load_from_file(corrupt_path)


if __name__ == "__main__":
    unittest.main()
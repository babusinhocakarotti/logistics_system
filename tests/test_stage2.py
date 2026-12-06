import unittest
from dataclasses import FrozenInstanceError
from models import Package, Hub, Courier, Route, Weight
from services import DeliverySystem


class TestStage2Logistics(unittest.TestCase):
    def setUp(self):
        self.system = DeliverySystem()
        self.c1 = Courier("C01", "Ahmet", Weight(15.0, "kg"))
        self.system.register_courier(self.c1)
        self.p1 = Package("TRK001", "Besiktas", Weight(4.0, "kg"), 2, "Ali", "Ayse")
        self.p2 = Package("TRK002", "Kadikoy", Weight(10.0, "kg"), 1, "Can", "Ece")

    def test_weight_value_object_immutability_and_operators(self):
        w1 = Weight(5.0, "kg")
        w2 = Weight(3.0, "kg")
        self.assertEqual(w1 + w2, Weight(8.0, "kg"))
        self.assertEqual(w1 - w2, Weight(2.0, "kg"))
        self.assertTrue(w2 < w1)

        with self.assertRaises(FrozenInstanceError):
            w1.value = 10.0  # Immutable kontrolü
        with self.assertRaises(ValueError):
            _ = w1 + Weight(500, "g")  # Uyumsuz birim
        with self.assertRaises(ValueError):
            _ = w2 - w1  # Negatif sonuç

    def test_encapsulation_and_validation(self):
        with self.assertRaises(ValueError):
            Package("", "Besiktas", Weight(2.0, "kg"), 1, "A", "B")
        with self.assertRaises(ValueError):
            Package("TRK9", "Besiktas", Weight(2.0, "kg"), 5, "A", "B")
        with self.assertRaises(AttributeError):
            self.p1.status = "Delivered"  # Doğrudan erişim engeli

    def test_operation_logs_and_iterative_calculation(self):
        self.system.register_package(self.p1)
        self.system.register_package(self.p2)
        self.system.assign_package_to_courier("TRK001", "C01")
        self.system.complete_courier_deliveries("C01")

        self.assertEqual(len(self.system.operation_logs), 4)
        self.assertEqual(self.system.compute_total_weight_from_logs("REGISTER"), Weight(14.0, "kg"))
        summary = self.system.generate_monthly_summary()
        self.assertEqual(len(summary), 1)

    def test_multidimensional_filtering(self):
        self.system.register_package(self.p1)
        self.system.register_package(self.p2)
        res = self.system.filter_packages(destination="besiktas", min_weight_kg=2.0, max_weight_kg=5.0)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0].tracking_id, "TRK001")

        empty = self.system.filter_packages(destination="Ankara")
        self.assertEqual(empty, [])

        with self.assertRaises(ValueError):
            self.system.filter_packages(min_weight_kg=10.0, max_weight_kg=2.0)

    def test_external_data_and_fallback(self):
        cost = self.system.calculate_estimated_cost(self.p2)
        self.assertGreater(cost, 0)
        fallback_sys = DeliverySystem(tariff_file="data/non_existent_file.json")
        self.assertEqual(fallback_sys.tariffs["source"], "Built-in Fallback Tariff")

    def test_haversine_route_distance(self):
        h1 = Hub("H01", "Kadikoy", (40.99, 29.02))
        h2 = Hub("H02", "Besiktas", (41.04, 29.00))
        route = Route(h1, h2)
        self.assertGreater(route.distance, 0)


if __name__ == "__main__":
    unittest.main()
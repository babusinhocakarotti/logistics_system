import unittest
from models import Package, Hub, Courier, Route, Weight
from services import DeliverySystem


class TestStage1Logistics(unittest.TestCase):
    def setUp(self):
        self.system = DeliverySystem()
        self.h1 = Hub("H01", "Kadikoy Hub", (40.99, 29.02))
        self.h2 = Hub("H02", "Besiktas Hub", (41.04, 29.00))
        self.c1 = Courier("C01", "Ahmet Yilmaz", Weight(15.0, "kg"))
        self.p1 = Package("TRK001", "Besiktas", Weight(4.0, "kg"), 2, "Ali", "Ayse")
        self.p2 = Package("TRK002", "Kadikoy", Weight(10.0, "kg"), 1, "Can", "Ece")

    def test_register_and_find_package(self):
        self.assertTrue(self.system.register_package(self.p1))
        self.assertFalse(self.system.register_package(self.p1))
        self.assertEqual(self.system.find_package("TRK001"), self.p1)
        self.assertIsNone(self.system.find_package("NON_EXISTENT"))

    def test_courier_assign_and_capacity(self):
        self.assertTrue(self.c1.assign_package(self.p1))
        self.assertEqual(self.p1.status, "In Transit")
        self.assertEqual(self.c1.current_load, Weight(4.0, "kg"))

        heavy_pkg = Package("TRK003", "Sisli", Weight(20.0, "kg"), 1, "A", "B")
        self.assertFalse(self.c1.assign_package(heavy_pkg))

    def test_clear_deliveries(self):
        self.c1.assign_package(self.p1)
        self.c1.clear_deliveries()
        self.assertEqual(self.p1.status, "Delivered")
        self.assertIsNotNone(self.p1.delivered_at)
        self.assertEqual(self.c1.current_load, Weight(0.0, "kg"))

    def test_sort_packages(self):
        self.system.register_package(self.p1)
        self.system.register_package(self.p2)
        sorted_by_prio = self.system.sort_packages("priority")
        self.assertEqual(sorted_by_prio[0].tracking_id, "TRK002")

    def test_hub_and_route(self):
        self.system.register_hub(self.h1)
        self.system.register_hub(self.h2)
        route = Route(self.h1, self.h2, 12.5)
        self.system.add_route(route)
        self.assertIn(route, self.h1.connected_routes)


if __name__ == "__main__":
    unittest.main()
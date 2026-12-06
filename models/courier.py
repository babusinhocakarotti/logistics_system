from typing import List
from .package import Package


class Courier:
    """Kurye bilgilerini ve kapasitesini temsil eden sınıf."""

    def __init__(self, courier_id: str, name: str, max_weight_capacity: float):
        self.courier_id = courier_id
        self.name = name
        self.max_weight_capacity = max_weight_capacity
        self.current_load = 0.0
        self.assigned_packages: List[Package] = []
        self.is_available = True

    def assign_package(self, package: Package) -> bool:
        """Kapasite uygunsa kuryeye paket atar."""
        if self.current_load + package.weight <= self.max_weight_capacity:
            self.assigned_packages.append(package)
            self.current_load += package.weight
            package.assigned_courier_id = self.courier_id
            package.update_status("In Transit")
            return True
        return False

    def clear_deliveries(self):
        """Teslimatları tamamlar ve yükü sıfırlar."""
        for pkg in self.assigned_packages:
            pkg.update_status("Delivered")
        self.assigned_packages.clear()
        self.current_load = 0.0

    def __repr__(self):
        return f"<Courier {self.courier_id}: {self.name} (Load: {self.current_load}/{self.max_weight_capacity}kg)>"
from typing import List, Tuple, Dict, Any
from .package import BasePackage
from .value_objects import Weight
from .exceptions import CapacityExceededError


class Courier:
    """Kurye bilgilerini ve ağırlık kapasitesini yöneten sınıf."""

    def __init__(self, courier_id: str, name: str, max_weight_capacity: Weight):
        if not isinstance(courier_id, str) or not courier_id.strip():
            raise ValueError("Kurye ID boş olamaz.")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Kurye adı boş olamaz.")
        if not isinstance(max_weight_capacity, Weight) or max_weight_capacity.value <= 0:
            raise ValueError("Maksimum kapasite pozitif bir Weight nesnesi olmalıdır.")

        self._courier_id = courier_id.strip()
        self._name = name.strip()
        self._max_weight_capacity = max_weight_capacity.to_kg()
        self._current_load = Weight(0.0, "kg")
        self._assigned_packages: List[BasePackage] = []
        self._is_available = True

    @property
    def courier_id(self) -> str:
        return self._courier_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def max_weight_capacity(self) -> Weight:
        return self._max_weight_capacity

    @property
    def current_load(self) -> Weight:
        return self._current_load

    @property
    def assigned_packages(self) -> Tuple[BasePackage, ...]:
        return tuple(self._assigned_packages)

    @property
    def is_available(self) -> bool:
        return self._is_available

    def assign_package(self, package: BasePackage, raise_on_limit: bool = False) -> bool:
        """Kapasite uygunsa kuryeye paket atar; raise_on_limit=True ise CapacityExceededError fırlatır."""
        if not isinstance(package, BasePackage):
            raise TypeError("Yalnızca BasePackage alt sınıfı atanabilir.")
        pkg_weight_kg = package.weight.to_kg()
        if self._current_load + pkg_weight_kg <= self._max_weight_capacity:
            self._assigned_packages.append(package)
            self._current_load = self._current_load + pkg_weight_kg
            package.assign_courier(self._courier_id)
            package.update_status("In Transit")
            return True
        if raise_on_limit:
            raise CapacityExceededError(
                self._courier_id,
                self._current_load.value,
                pkg_weight_kg.value,
                self._max_weight_capacity.value,
            )
        return False

    def clear_deliveries(self) -> List[BasePackage]:
        delivered = list(self._assigned_packages)
        for pkg in delivered:
            pkg.update_status("Delivered")
        self._assigned_packages.clear()
        self._current_load = Weight(0.0, "kg")
        return delivered

    def to_dict(self) -> Dict[str, Any]:
        return {
            "courier_id": self._courier_id,
            "name": self._name,
            "max_weight_kg": self._max_weight_capacity.value,
            "assigned_package_ids": [p.tracking_id for p in self._assigned_packages],
        }

    def __repr__(self) -> str:
        return f"<Courier {self._courier_id}: {self._name} (Load: {self._current_load}/{self._max_weight_capacity})>"
from typing import List, TYPE_CHECKING
from .package import Package

if TYPE_CHECKING:
    from .route import Route


class Hub:
    """Dağıtım merkezlerini (Hub) temsil eden sınıf."""

    def __init__(self, hub_id: str, name: str, coordinates: tuple[float, float]):
        self.hub_id = hub_id
        self.name = name
        self.coordinates = coordinates  # (Enlem, Boylam)
        self.inventory: List[Package] = []
        self.connected_routes: List["Route"] = []

    def add_package(self, package: Package):
        """Hub'a paket ekler."""
        self.inventory.append(package)

    def remove_package(self, package: Package):
        """Hub'dan paket çıkarır."""
        if package in self.inventory:
            self.inventory.remove(package)

    def __repr__(self):
        return f"<Hub {self.hub_id}: {self.name}>"
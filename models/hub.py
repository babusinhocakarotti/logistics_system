from typing import List, Tuple, Dict, Any, TYPE_CHECKING
from .package import BasePackage

if TYPE_CHECKING:
    from .route import Route


class Hub:
    """Dağıtım merkezlerini (Hub) temsil eden sınıf."""

    def __init__(self, hub_id: str, name: str, coordinates: Tuple[float, float]):
        if not isinstance(hub_id, str) or not hub_id.strip():
            raise ValueError("Hub ID boş olamaz.")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Hub adı boş olamaz.")
        if (
            not isinstance(coordinates, tuple)
            or len(coordinates) != 2
            or not all(isinstance(c, (int, float)) for c in coordinates)
        ):
            raise ValueError("Koordinatlar (enlem, boylam) şeklinde 2 sayısal değer olmalıdır.")

        self._hub_id = hub_id.strip()
        self._name = name.strip()
        self._coordinates = (float(coordinates[0]), float(coordinates[1]))
        self._inventory: List[BasePackage] = []
        self._connected_routes: List["Route"] = []

    @property
    def hub_id(self) -> str:
        return self._hub_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def coordinates(self) -> Tuple[float, float]:
        return self._coordinates

    @property
    def inventory(self) -> Tuple[BasePackage, ...]:
        return tuple(self._inventory)

    @property
    def connected_routes(self) -> Tuple["Route", ...]:
        return tuple(self._connected_routes)

    def add_package(self, package: BasePackage) -> None:
        if not isinstance(package, BasePackage):
            raise TypeError("Yalnızca BasePackage nesnesi eklenebilir.")
        self._inventory.append(package)

    def remove_package(self, package: BasePackage) -> None:
        if package in self._inventory:
            self._inventory.remove(package)

    def add_connected_route(self, route: "Route") -> None:
        self._connected_routes.append(route)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "hub_id": self._hub_id,
            "name": self._name,
            "coordinates": list(self._coordinates),
        }

    def __repr__(self) -> str:
        return f"<Hub {self._hub_id}: {self._name}>"
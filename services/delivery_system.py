from typing import Dict, List, Optional
from models import Package, Hub, Courier, Route


class DeliverySystem:
    """Tüm lojistik ağını yöneten ana sistem sınıfı."""

    def __init__(self):
        self.packages: Dict[str, Package] = {}
        self.hubs: Dict[str, Hub] = {}
        self.couriers: Dict[str, Courier] = {}
        self.routes: List[Route] = []

    def register_package(self, package: Package) -> bool:
        """Sisteme paket kaydeder."""
        if package.tracking_id in self.packages:
            return False
        self.packages[package.tracking_id] = package
        return True

    def find_package(self, tracking_id: str) -> Optional[Package]:
        """Takip numarasıyla paket arar."""
        return self.packages.get(tracking_id)

    def register_hub(self, hub: Hub):
        """Sisteme hub kaydeder."""
        self.hubs[hub.hub_id] = hub

    def register_courier(self, courier: Courier):
        """Sisteme kurye kaydeder."""
        self.couriers[courier.courier_id] = courier

    def add_route(self, route: Route):
        """Sisteme rota ekler."""
        self.routes.append(route)
        route.source_hub.connected_routes.append(route)

    def sort_packages(self, by: str = "priority") -> List[Package]:
        """Paketleri kriterlere göre sıralar."""
        pkgs = list(self.packages.values())
        if by == "priority":
            return sorted(pkgs, key=lambda p: p.priority)
        elif by == "weight":
            return sorted(pkgs, key=lambda p: p.weight, reverse=True)
        elif by == "destination":
            return sorted(pkgs, key=lambda p: p.destination)
        return pkgs
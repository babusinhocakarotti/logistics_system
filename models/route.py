import math
from typing import Optional
from .hub import Hub


class Route:
    """Hub'lar arası yolları ve mesafeyi tutan sınıf."""

    def __init__(self, source_hub: Hub, destination_hub: Hub, distance: Optional[float] = None):
        if not isinstance(source_hub, Hub) or not isinstance(destination_hub, Hub):
            raise TypeError("Kaynak ve hedef geçerli Hub nesneleri olmalıdır.")
        if source_hub.hub_id == destination_hub.hub_id:
            raise ValueError("Kaynak ve hedef hub aynı olamaz.")

        if distance is None:
            computed = self.calculate_haversine_distance(source_hub, destination_hub)
        else:
            if not isinstance(distance, (int, float)) or distance <= 0:
                raise ValueError("Mesafe pozitif bir sayı olmalıdır.")
            computed = round(float(distance), 2)

        self._source_hub = source_hub
        self._destination_hub = destination_hub
        self._distance = computed

    @staticmethod
    def calculate_haversine_distance(hub1: Hub, hub2: Hub) -> float:
        """İki hub'ın (enlem, boylam) koordinatlarından KM cinsinden kuş uçuşu mesafe hesaplar."""
        lat1, lon1 = map(math.radians, hub1.coordinates)
        lat2, lon2 = map(math.radians, hub2.coordinates)
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        c = 2 * math.asin(math.sqrt(a))
        return round(6371.0 * c, 2)

    @property
    def source_hub(self) -> Hub:
        return self._source_hub

    @property
    def destination_hub(self) -> Hub:
        return self._destination_hub

    @property
    def distance(self) -> float:
        return self._distance

    def __repr__(self) -> str:
        return f"<Route {self._source_hub.name} -> {self._destination_hub.name} ({self._distance} km)>"
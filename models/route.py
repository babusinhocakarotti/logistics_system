from .hub import Hub


class Route:
    """Hub'lar arası yolları ve mesafeyi tutan sınıf."""

    def __init__(self, source_hub: Hub, destination_hub: Hub, distance: float):
        self.source_hub = source_hub
        self.destination_hub = destination_hub
        self.distance = distance  # KM cinsinden mesafe

    def __repr__(self):
        return f"<Route {self.source_hub.name} -> {self.destination_hub.name} ({self.distance} km)>"
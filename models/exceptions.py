class LogisticsError(Exception):
    """Lojistik sistemine özgü tüm hataların temel sınıfı."""


class DuplicateTrackingError(LogisticsError):
    """Aynı takip numarasıyla ikinci kez paket kaydedilmeye çalışıldığında fırlatılır."""

    def __init__(self, tracking_id: str):
        self.tracking_id = tracking_id
        super().__init__(f"Takip numarası zaten kayıtlı: '{tracking_id}'")


class CapacityExceededError(LogisticsError):
    """Kuryenin ağırlık kapasitesi aşıldığında fırlatılır."""

    def __init__(self, courier_id: str, current_load: float, package_weight: float, max_capacity: float):
        self.courier_id = courier_id
        self.current_load = current_load
        self.package_weight = package_weight
        self.max_capacity = max_capacity
        super().__init__(
            f"Kurye '{courier_id}' kapasitesi aşıldı: "
            f"Mevcut {current_load} kg + Paket {package_weight} kg > Maksimum {max_capacity} kg"
        )


class EntityNotFoundError(LogisticsError):
    """Aranan paket, kurye veya hub bulunamadığında fırlatılır."""

    def __init__(self, entity_type: str, entity_id: str):
        self.entity_type = entity_type
        self.entity_id = entity_id
        super().__init__(f"{entity_type} bulunamadı: '{entity_id}'")


class InvalidRouteError(LogisticsError):
    """Geçersiz veya ulaşılamaz rota durumunda fırlatılır."""


class PersistenceError(LogisticsError):
    """JSON okuma/yazma veya bozuk veri durumunda fırlatılır."""
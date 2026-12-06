from datetime import datetime
from typing import Optional
from .value_objects import Weight


class Package:
    """Paket bilgilerini ve durumunu kapsülleme (encapsulation) ile yöneten sınıf."""

    VALID_STATUSES = ("Registered", "In Transit", "Delivered", "Cancelled")

    def __init__(
        self,
        tracking_id: str,
        destination: str,
        weight: Weight,
        priority: int,
        sender: str,
        recipient: str,
    ):
        if not isinstance(tracking_id, str) or not tracking_id.strip():
            raise ValueError("Takip numarası boş olamaz.")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Varış adresi boş olamaz.")
        if not isinstance(weight, Weight) or weight.value <= 0:
            raise ValueError("Ağırlık pozitif bir Weight nesnesi olmalıdır.")
        if not isinstance(priority, int) or priority not in (1, 2, 3):
            raise ValueError("Öncelik 1 (Yüksek), 2 (Orta) veya 3 (Düşük) olmalıdır.")
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Gönderici adı boş olamaz.")
        if not isinstance(recipient, str) or not recipient.strip():
            raise ValueError("Alıcı adı boş olamaz.")

        self._tracking_id = tracking_id.strip()
        self._destination = destination.strip()
        self._weight = weight
        self._priority = priority
        self._sender = sender.strip()
        self._recipient = recipient.strip()
        self._status = "Registered"
        self._created_at = datetime.now()
        self._delivered_at: Optional[datetime] = None
        self._assigned_courier_id: Optional[str] = None

    @property
    def tracking_id(self) -> str:
        return self._tracking_id

    @property
    def destination(self) -> str:
        return self._destination

    @property
    def weight(self) -> Weight:
        return self._weight

    @property
    def priority(self) -> int:
        return self._priority

    @property
    def sender(self) -> str:
        return self._sender

    @property
    def recipient(self) -> str:
        return self._recipient

    @property
    def status(self) -> str:
        return self._status

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def delivered_at(self) -> Optional[datetime]:
        return self._delivered_at

    @property
    def assigned_courier_id(self) -> Optional[str]:
        return self._assigned_courier_id

    def assign_courier(self, courier_id: str) -> None:
        if not isinstance(courier_id, str) or not courier_id.strip():
            raise ValueError("Geçersiz kurye ID.")
        self._assigned_courier_id = courier_id.strip()

    def update_status(self, new_status: str) -> None:
        """Paket durumunu doğrular ve günceller."""
        if new_status not in self.VALID_STATUSES:
            raise ValueError(f"Geçersiz durum: '{new_status}'. Geçerli durumlar: {self.VALID_STATUSES}")
        self._status = new_status
        if new_status == "Delivered":
            self._delivered_at = datetime.now()

    def __repr__(self) -> str:
        return f"<Package {self._tracking_id} - Dest: {self._destination} - {self._weight} - Status: {self._status}>"
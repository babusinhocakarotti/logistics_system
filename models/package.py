from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, Dict, Any
from .value_objects import Weight


class BasePackage(ABC):
    """Tüm paket tipleri için soyut temel sınıf (Abstract Base Class)."""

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

    @property
    @abstractmethod
    def package_type(self) -> str:
        """Paket türünü döner."""

    @abstractmethod
    def calculate_shipping_fee(self, base_fee: float, per_kg_rate: float) -> float:
        """Polimorfik kargo ücreti hesaplama metodu."""

    @abstractmethod
    def get_handling_instructions(self) -> str:
        """Polimorfik taşıma talimatı metodu."""

    def assign_courier(self, courier_id: str) -> None:
        if not isinstance(courier_id, str) or not courier_id.strip():
            raise ValueError("Geçersiz kurye ID.")
        self._assigned_courier_id = courier_id.strip()

    def update_status(self, new_status: str) -> None:
        if new_status not in self.VALID_STATUSES:
            raise ValueError(f"Geçersiz durum: '{new_status}'. Geçerli durumlar: {self.VALID_STATUSES}")
        self._status = new_status
        if new_status == "Delivered":
            self._delivered_at = datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "package_type": self.package_type,
            "tracking_id": self._tracking_id,
            "destination": self._destination,
            "weight_value": self._weight.value,
            "weight_unit": self._weight.unit,
            "priority": self._priority,
            "sender": self._sender,
            "recipient": self._recipient,
            "status": self._status,
            "created_at": self._created_at.isoformat(),
            "delivered_at": self._delivered_at.isoformat() if self._delivered_at else None,
            "assigned_courier_id": self._assigned_courier_id,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BasePackage":
        pkg_type = data.get("package_type", "Standard")
        type_map = {
            "Standard": StandardPackage,
            "Express": ExpressPackage,
            "Fragile": FragilePackage,
        }
        target_cls = type_map.get(pkg_type, StandardPackage)
        obj = target_cls(
            tracking_id=data["tracking_id"],
            destination=data["destination"],
            weight=Weight(float(data["weight_value"]), data.get("weight_unit", "kg")),
            priority=int(data["priority"]),
            sender=data["sender"],
            recipient=data["recipient"],
        )
        obj._status = data.get("status", "Registered")
        obj._created_at = datetime.fromisoformat(data["created_at"])
        obj._delivered_at = datetime.fromisoformat(data["delivered_at"]) if data.get("delivered_at") else None
        obj._assigned_courier_id = data.get("assigned_courier_id")
        return obj

    def __repr__(self) -> str:
        return f"<{self.package_type}Package {self._tracking_id} - Dest: {self._destination} - {self._weight} - Status: {self._status}>"


class StandardPackage(BasePackage):
    """Standart kargo paketi: 10 kg üzeri %10 toplu ağırlık indirimi uygular."""

    @property
    def package_type(self) -> str:
        return "Standard"

    def calculate_shipping_fee(self, base_fee: float, per_kg_rate: float) -> float:
        kg = self._weight.to_kg().value
        cost = base_fee + (kg * per_kg_rate)
        if kg > 10.0:
            cost *= 0.90  # 10 kg üzeri %10 kademeli indirim
        return round(cost, 2)

    def get_handling_instructions(self) -> str:
        return "Standart taşıma prosedürü uygulanır."


class ExpressPackage(BasePackage):
    """Ekspres kargo paketi: 1.5x hız çarpanı ve sabit 25 TRY öncelik ücreti ekler."""

    @property
    def package_type(self) -> str:
        return "Express"

    def calculate_shipping_fee(self, base_fee: float, per_kg_rate: float) -> float:
        kg = self._weight.to_kg().value
        cost = (base_fee + (kg * per_kg_rate)) * 1.5 + 25.0
        return round(cost, 2)

    def get_handling_instructions(self) -> str:
        return "ÖNCELİKLİ: Aynı gün çıkış ve en kısa rota zorunludur."


class FragilePackage(BasePackage):
    """Kırılabilir paket: %20 sigorta/koruma bedeli ve sabit 15 TRY özel paketleme ekler."""

    @property
    def package_type(self) -> str:
        return "Fragile"

    def calculate_shipping_fee(self, base_fee: float, per_kg_rate: float) -> float:
        kg = self._weight.to_kg().value
        cost = (base_fee + (kg * per_kg_rate)) * 1.2 + 15.0
        return round(cost, 2)

    def get_handling_instructions(self) -> str:
        return "DİKKAT KIRILIR: Üst üste istifleme yapmayın, darbe korumalı taşıyın."


# Stage 1 ve Stage 2 uyumluluğu için takma ad (alias)
Package = StandardPackage
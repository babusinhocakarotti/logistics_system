from datetime import datetime
from typing import Optional


class Package:
    """Paket bilgilerini ve durumunu temsil eden sınıf."""

    def __init__(
        self,
        tracking_id: str,
        destination: str,
        weight: float,
        priority: int,
        sender: str,
        recipient: str,
    ):
        self.tracking_id = tracking_id
        self.destination = destination
        self.weight = weight
        self.priority = priority  # 1: Yüksek, 2: Orta, 3: Düşük
        self.sender = sender
        self.recipient = recipient
        self.status = "Registered"
        self.created_at = datetime.now()
        self.delivered_at: Optional[datetime] = None
        self.assigned_courier_id: Optional[str] = None

    def update_status(self, new_status: str):
        """Paket durumunu günceller."""
        self.status = new_status
        if new_status == "Delivered":
            self.delivered_at = datetime.now()

    def __repr__(self):
        return f"<Package {self.tracking_id} - Dest: {self.destination} - Status: {self.status}>"
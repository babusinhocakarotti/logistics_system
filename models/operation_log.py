from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any


@dataclass(frozen=True)
class OperationLog:
    """Sistemdeki durum değiştiren her işlemin değiştirilemez kaydı."""

    timestamp: datetime
    operation_type: str
    tracking_id: str
    value: float
    resulting_state: str
    details: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp.isoformat(),
            "operation_type": self.operation_type,
            "tracking_id": self.tracking_id,
            "value": self.value,
            "resulting_state": self.resulting_state,
            "details": self.details,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "OperationLog":
        return cls(
            timestamp=datetime.fromisoformat(data["timestamp"]),
            operation_type=data["operation_type"],
            tracking_id=data["tracking_id"],
            value=float(data["value"]),
            resulting_state=data["resulting_state"],
            details=data.get("details", ""),
        )
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class OperationLog:
    """Sistemdeki durum değiştiren her işlemin değiştirilemez kaydı."""

    timestamp: datetime
    operation_type: str
    tracking_id: str
    value: float
    resulting_state: str
    details: str = ""
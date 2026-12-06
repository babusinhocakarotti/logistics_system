import json
from pathlib import Path
from typing import Dict, Any


DEFAULT_TARIFFS: Dict[str, Any] = {
    "source": "Built-in Fallback Tariff",
    "updated_at": "2026-12-01",
    "currency": "TRY",
    "base_fee": 35.0,
    "per_kg_rate": 12.5,
    "priority_multipliers": {"1": 1.5, "2": 1.2, "3": 1.0},
}


def load_tariffs(filepath: str = "data/tariffs.json") -> Dict[str, Any]:
    """Harici tarife dosyasını güvenli şekilde yükler; hata/eksik dosya durumunda fallback döner."""
    path = Path(filepath)
    if not path.exists():
        return DEFAULT_TARIFFS.copy()
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        required_keys = {"base_fee", "per_kg_rate", "priority_multipliers"}
        if not isinstance(data, dict) or not required_keys.issubset(data.keys()):
            return DEFAULT_TARIFFS.copy()
        if data["base_fee"] < 0 or data["per_kg_rate"] < 0:
            return DEFAULT_TARIFFS.copy()
        return data
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        return DEFAULT_TARIFFS.copy()
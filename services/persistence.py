import json
from pathlib import Path
from typing import Dict, Any
from models.exceptions import PersistenceError


def save_json(filepath: str, data: Dict[str, Any]) -> None:
    """Sistem durumunu JSON dosyasına güvenli şekilde yazar."""
    path = Path(filepath)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError as exc:
        raise PersistenceError(f"Veri kaydedilemedi ({filepath}): {exc}") from exc


def load_json(filepath: str) -> Dict[str, Any]:
    """JSON dosyasını okur. Dosya yoksa boş dict döner; bozuksa PersistenceError fırlatır."""
    path = Path(filepath)
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise PersistenceError("JSON kök yapısı sözlük (object) olmalıdır.")
        return data
    except (OSError, json.JSONDecodeError) as exc:
        raise PersistenceError(f"Bozuk veya okunamayan JSON dosyası ({filepath}): {exc}") from exc
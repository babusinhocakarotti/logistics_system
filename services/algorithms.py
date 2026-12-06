import heapq
from collections import Counter
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any
from models import Hub, Route, OperationLog, Package
from models.exceptions import InvalidRouteError


def find_shortest_path(hubs: Dict[str, Hub], start_hub_id: str, end_hub_id: str) -> Tuple[List[str], float]:
    """
    Dijkstra algoritması ile iki hub arasındaki en kısa rotayı (km) bulur.
    Dönüş: ([hub_id_listesi], toplam_mesafe_km)
    """
    if start_hub_id not in hubs or end_hub_id not in hubs:
        raise InvalidRouteError("Başlangıç veya bitiş hub'ı sistemde kayıtlı değil.")
    if start_hub_id == end_hub_id:
        return [start_hub_id], 0.0

    distances: Dict[str, float] = {hid: float("inf") for hid in hubs}
    previous: Dict[str, str] = {}
    distances[start_hub_id] = 0.0
    pq: List[Tuple[float, str]] = [(0.0, start_hub_id)]

    while pq:
        curr_dist, curr_id = heapq.heappop(pq)
        if curr_dist > distances[curr_id]:
            continue
        if curr_id == end_hub_id:
            break
        for route in hubs[curr_id].connected_routes:
            neighbor_id = route.destination_hub.hub_id
            new_dist = curr_dist + route.distance
            if new_dist < distances[neighbor_id]:
                distances[neighbor_id] = new_dist
                previous[neighbor_id] = curr_id
                heapq.heappush(pq, (new_dist, neighbor_id))

    if distances[end_hub_id] == float("inf"):
        raise InvalidRouteError(f"'{start_hub_id}' ile '{end_hub_id}' arasında geçerli bir rota bulunamadı.")

    path: List[str] = []
    node = end_hub_id
    while node in previous:
        path.append(node)
        node = previous[node]
    path.append(start_hub_id)
    path.reverse()
    return path, round(distances[end_hub_id], 2)


class AnomalyDetector:
    """
    Parametrik kural tabanlı anomali tespit motoru.
    Not (False Positive): Kampanya/indirim dönemlerinde veya kurumsal toplu gönderimlerde
    normal operasyonlar da yüksek frekans veya yüksek ağırlık eşiğine takılabilir.
    """

    def __init__(
        self,
        weight_outlier_multiplier: float = 2.5,
        max_ops_in_window: int = 5,
        window_minutes: int = 10,
    ):
        self.weight_outlier_multiplier = weight_outlier_multiplier
        self.max_ops_in_window = max_ops_in_window
        self.window_minutes = window_minutes

    def detect(self, logs: List[OperationLog]) -> List[Dict[str, Any]]:
        anomalies: List[Dict[str, Any]] = []
        reg_logs = [log for log in logs if log.operation_type == "REGISTER"]

        # Kural 1: Ortalama ağırlığın belirlenen katını aşan uç (outlier) paketler
        if len(reg_logs) >= 2:
            avg_weight = sum(log.value for log in reg_logs) / len(reg_logs)
            threshold = avg_weight * self.weight_outlier_multiplier
            for log in reg_logs:
                if log.value > threshold:
                    anomalies.append({
                        "rule": "WEIGHT_OUTLIER",
                        "tracking_id": log.tracking_id,
                        "value": log.value,
                        "threshold": round(threshold, 2),
                        "reason": f"Paket ağırlığı ({log.value} kg) ortalamanın {self.weight_outlier_multiplier}x üzerinde.",
                    })

        # Kural 2: Kısa zaman penceresinde aşırı sık kayıt (High Frequency)
        if len(reg_logs) >= self.max_ops_in_window:
            sorted_logs = sorted(reg_logs, key=lambda l: l.timestamp)
            window = timedelta(minutes=self.window_minutes)
            for i in range(len(sorted_logs) - self.max_ops_in_window + 1):
                span = sorted_logs[i + self.max_ops_in_window - 1].timestamp - sorted_logs[i].timestamp
                if span <= window:
                    anomalies.append({
                        "rule": "HIGH_FREQUENCY_BURST",
                        "tracking_id": sorted_logs[i + self.max_ops_in_window - 1].tracking_id,
                        "count": self.max_ops_in_window,
                        "window_minutes": self.window_minutes,
                        "reason": f"{self.window_minutes} dakika içinde {self.max_ops_in_window} veya daha fazla kayıt.",
                    })
                    break

        return anomalies


def compute_analytics(packages: Dict[str, Package], logs: List[OperationLog]) -> Dict[str, Any]:
    """Top-3 varış noktası, en yoğun ay ve teslimat başarı oranını hesaplar."""
    dest_counts = Counter(pkg.destination for pkg in packages.values())
    top_3_destinations = [{"destination": d, "count": c} for d, c in dest_counts.most_common(3)]

    month_counts = Counter(log.timestamp.strftime("%Y-%m") for log in logs)
    busiest_period = month_counts.most_common(1)[0][0] if month_counts else "N/A"

    total_pkgs = len(packages)
    delivered_pkgs = sum(1 for p in packages.values() if p.status == "Delivered")
    success_ratio = round((delivered_pkgs / total_pkgs) * 100, 2) if total_pkgs > 0 else 0.0

    return {
        "total_packages": total_pkgs,
        "delivered_packages": delivered_pkgs,
        "delivery_success_ratio_percent": success_ratio,
        "top_3_destinations": top_3_destinations,
        "busiest_period": busiest_period,
    }
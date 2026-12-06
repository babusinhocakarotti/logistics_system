from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from models import Package, Hub, Courier, Route, OperationLog, Weight
from .reference_data import load_tariffs


class DeliverySystem:
    """Tüm lojistik ağını, işlem loglarını ve raporlamayı yöneten ana sistem sınıfı."""

    def __init__(self, tariff_file: str = "data/tariffs.json"):
        self._packages: Dict[str, Package] = {}
        self._hubs: Dict[str, Hub] = {}
        self._couriers: Dict[str, Courier] = {}
        self._routes: List[Route] = []
        self._operation_logs: List[OperationLog] = []
        self._tariffs: Dict[str, Any] = load_tariffs(tariff_file)

    @property
    def packages(self) -> Dict[str, Package]:
        return dict(self._packages)

    @property
    def hubs(self) -> Dict[str, Hub]:
        return dict(self._hubs)

    @property
    def couriers(self) -> Dict[str, Courier]:
        return dict(self._couriers)

    @property
    def routes(self) -> Tuple[Route, ...]:
        return tuple(self._routes)

    @property
    def operation_logs(self) -> Tuple[OperationLog, ...]:
        return tuple(self._operation_logs)

    @property
    def tariffs(self) -> Dict[str, Any]:
        return dict(self._tariffs)

    def _log_operation(
        self,
        operation_type: str,
        tracking_id: str,
        value: float,
        resulting_state: str,
        details: str = "",
        timestamp: Optional[datetime] = None,
    ) -> None:
        entry = OperationLog(
            timestamp=timestamp or datetime.now(),
            operation_type=operation_type,
            tracking_id=tracking_id,
            value=round(float(value), 4),
            resulting_state=resulting_state,
            details=details,
        )
        self._operation_logs.append(entry)

    def register_package(self, package: Package) -> bool:
        """Sisteme paket kaydeder ve işlem logu oluşturur."""
        if not isinstance(package, Package):
            raise TypeError("Yalnızca Package nesnesi kaydedilebilir.")
        if package.tracking_id in self._packages:
            return False
        self._packages[package.tracking_id] = package
        self._log_operation(
            operation_type="REGISTER",
            tracking_id=package.tracking_id,
            value=package.weight.to_kg().value,
            resulting_state=package.status,
            details=f"Destination: {package.destination}",
        )
        return True

    def assign_package_to_courier(self, tracking_id: str, courier_id: str) -> bool:
        """Paketi kuryeye atar ve durumu loglar."""
        package = self._packages.get(tracking_id)
        courier = self._couriers.get(courier_id)
        if not package or not courier:
            return False
        if courier.assign_package(package):
            self._log_operation(
                operation_type="ASSIGN",
                tracking_id=package.tracking_id,
                value=package.weight.to_kg().value,
                resulting_state=package.status,
                details=f"Courier: {courier.courier_id}",
            )
            return True
        return False

    def complete_courier_deliveries(self, courier_id: str) -> List[Package]:
        """Kuryenin üzerindeki tüm teslimatları tamamlar ve her biri için log oluşturur."""
        courier = self._couriers.get(courier_id)
        if not courier:
            return []
        delivered = courier.clear_deliveries()
        for pkg in delivered:
            self._log_operation(
                operation_type="DELIVER",
                tracking_id=pkg.tracking_id,
                value=pkg.weight.to_kg().value,
                resulting_state=pkg.status,
                details=f"Delivered by {courier.courier_id}",
            )
        return delivered

    def find_package(self, tracking_id: str) -> Optional[Package]:
        return self._packages.get(tracking_id)

    def register_hub(self, hub: Hub) -> None:
        if not isinstance(hub, Hub):
            raise TypeError("Yalnızca Hub nesnesi kaydedilebilir.")
        self._hubs[hub.hub_id] = hub

    def register_courier(self, courier: Courier) -> None:
        if not isinstance(courier, Courier):
            raise TypeError("Yalnızca Courier nesnesi kaydedilebilir.")
        self._couriers[courier.courier_id] = courier

    def add_route(self, route: Route) -> None:
        if not isinstance(route, Route):
            raise TypeError("Yalnızca Route nesnesi eklenebilir.")
        self._routes.append(route)
        route.source_hub.add_connected_route(route)

    def sort_packages(self, by: str = "priority") -> List[Package]:
        pkgs = list(self._packages.values())
        if by == "priority":
            return sorted(pkgs, key=lambda p: p.priority)
        elif by == "weight":
            return sorted(pkgs, key=lambda p: p.weight.to_kg().value, reverse=True)
        elif by == "destination":
            return sorted(pkgs, key=lambda p: p.destination.lower())
        return pkgs

    def filter_packages(
        self,
        status: Optional[str] = None,
        destination: Optional[str] = None,
        min_weight_kg: Optional[float] = None,
        max_weight_kg: Optional[float] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[Package]:
        """Paketleri en az 4 boyutta (durum, hedef, ağırlık aralığı, tarih aralığı) filtreler."""
        if min_weight_kg is not None and max_weight_kg is not None and min_weight_kg > max_weight_kg:
            raise ValueError("min_weight_kg, max_weight_kg değerinden büyük olamaz.")
        if start_date is not None and end_date is not None and start_date > end_date:
            raise ValueError("start_date, end_date tarihinden sonra olamaz.")

        results: List[Package] = []
        for pkg in self._packages.values():
            if status is not None and pkg.status.lower() != status.strip().lower():
                continue
            if destination is not None and destination.strip().lower() not in pkg.destination.lower():
                continue
            w_kg = pkg.weight.to_kg().value
            if min_weight_kg is not None and w_kg < min_weight_kg:
                continue
            if max_weight_kg is not None and w_kg > max_weight_kg:
                continue
            if start_date is not None and pkg.created_at < start_date:
                continue
            if end_date is not None and pkg.created_at > end_date:
                continue
            results.append(pkg)
        return results

    def compute_total_weight_from_logs(self, operation_type: str = "REGISTER") -> Weight:
        """Geçmiş loglar üzerinden iterasyonla toplam ağırlığı hesaplar (cache kullanmaz)."""
        total = Weight(0.0, "kg")
        for log in self._operation_logs:
            if log.operation_type == operation_type:
                total = total + Weight(log.value, "kg")
        return total

    def generate_monthly_summary(self) -> Dict[str, Dict[str, Any]]:
        """İşlem loglarını YYYY-MM bazında gruplayarak aylık özet raporu üretir."""
        summary: Dict[str, Dict[str, Any]] = {}
        for log in self._operation_logs:
            month_key = log.timestamp.strftime("%Y-%m")
            if month_key not in summary:
                summary[month_key] = {
                    "total_operations": 0,
                    "registered_count": 0,
                    "delivered_count": 0,
                    "total_registered_weight_kg": 0.0,
                }
            summary[month_key]["total_operations"] += 1
            if log.operation_type == "REGISTER":
                summary[month_key]["registered_count"] += 1
                summary[month_key]["total_registered_weight_kg"] = round(
                    summary[month_key]["total_registered_weight_kg"] + log.value, 4
                )
            elif log.operation_type == "DELIVER":
                summary[month_key]["delivered_count"] += 1
        return summary

    def calculate_estimated_cost(self, package: Package) -> float:
        """Harici tarife verisini kullanarak tahmini kargo ücretini hesaplar."""
        base_fee = float(self._tariffs["base_fee"])
        per_kg = float(self._tariffs["per_kg_rate"])
        multipliers = self._tariffs["priority_multipliers"]
        mult = float(multipliers.get(str(package.priority), 1.0))
        cost = (base_fee + package.weight.to_kg().value * per_kg) * mult
        return round(cost, 2)
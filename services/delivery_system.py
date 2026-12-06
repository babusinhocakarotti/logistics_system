from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from models import (
    BasePackage,
    Hub,
    Courier,
    Route,
    OperationLog,
    Weight,
    DuplicateTrackingError,
    EntityNotFoundError,
)
from .reference_data import load_tariffs
from .persistence import save_json, load_json
from .algorithms import find_shortest_path, AnomalyDetector, compute_analytics


class DeliverySystem:
    """Tüm lojistik ağını, polimorfik ücretlendirmeyi, algoritmaları ve kalıcılığı yöneten ana sınıf."""

    def __init__(self, tariff_file: str = "data/tariffs.json"):
        self._packages: Dict[str, BasePackage] = {}
        self._hubs: Dict[str, Hub] = {}
        self._couriers: Dict[str, Courier] = {}
        self._routes: List[Route] = []
        self._operation_logs: List[OperationLog] = []
        self._tariffs: Dict[str, Any] = load_tariffs(tariff_file)

    @property
    def packages(self) -> Dict[str, BasePackage]:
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

    def register_package(self, package: BasePackage, strict: bool = False) -> bool:
        """Sisteme paket kaydeder. strict=True iken mükerrer kayıtta DuplicateTrackingError fırlatır."""
        if not isinstance(package, BasePackage):
            raise TypeError("Yalnızca BasePackage alt sınıfı kaydedilebilir.")
        if package.tracking_id in self._packages:
            if strict:
                raise DuplicateTrackingError(package.tracking_id)
            return False
        self._packages[package.tracking_id] = package
        self._log_operation(
            operation_type="REGISTER",
            tracking_id=package.tracking_id,
            value=package.weight.to_kg().value,
            resulting_state=package.status,
            details=f"Type: {package.package_type}, Dest: {package.destination}",
        )
        return True

    def assign_package_to_courier(self, tracking_id: str, courier_id: str, strict: bool = False) -> bool:
        """Paketi kuryeye atar. strict=True iken özel hata sınıfları fırlatır."""
        package = self._packages.get(tracking_id)
        if not package:
            if strict:
                raise EntityNotFoundError("Package", tracking_id)
            return False
        courier = self._couriers.get(courier_id)
        if not courier:
            if strict:
                raise EntityNotFoundError("Courier", courier_id)
            return False

        if courier.assign_package(package, raise_on_limit=strict):
            self._log_operation(
                operation_type="ASSIGN",
                tracking_id=package.tracking_id,
                value=package.weight.to_kg().value,
                resulting_state=package.status,
                details=f"Courier: {courier.courier_id}",
            )
            return True
        return False

    def complete_courier_deliveries(self, courier_id: str) -> List[BasePackage]:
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

    def find_package(self, tracking_id: str) -> Optional[BasePackage]:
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

    def sort_packages(self, by: str = "priority") -> List[BasePackage]:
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
    ) -> List[BasePackage]:
        if min_weight_kg is not None and max_weight_kg is not None and min_weight_kg > max_weight_kg:
            raise ValueError("min_weight_kg, max_weight_kg değerinden büyük olamaz.")
        if start_date is not None and end_date is not None and start_date > end_date:
            raise ValueError("start_date, end_date tarihinden sonra olamaz.")

        results: List[BasePackage] = []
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
        total = Weight(0.0, "kg")
        for log in self._operation_logs:
            if log.operation_type == operation_type:
                total = total + Weight(log.value, "kg")
        return total

    def generate_monthly_summary(self) -> Dict[str, Dict[str, Any]]:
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

    def calculate_estimated_cost(self, package: BasePackage) -> float:
        """Polimorfik ücret hesaplama: if/elif tip kontrolü olmadan doğrudan alt sınıf metodunu çağırır."""
        base_fee = float(self._tariffs["base_fee"])
        per_kg = float(self._tariffs["per_kg_rate"])
        return package.calculate_shipping_fee(base_fee, per_kg)

    def get_shortest_route(self, start_hub_id: str, end_hub_id: str) -> Tuple[List[str], float]:
        return find_shortest_path(self._hubs, start_hub_id, end_hub_id)

    def detect_anomalies(self, detector: Optional[AnomalyDetector] = None) -> List[Dict[str, Any]]:
        engine = detector or AnomalyDetector()
        return engine.detect(self._operation_logs)

    def get_analytics(self) -> Dict[str, Any]:
        return compute_analytics(self._packages, self._operation_logs)

    def save_to_file(self, filepath: str = "data/state.json") -> None:
        data = {
            "hubs": [h.to_dict() for h in self._hubs.values()],
            "routes": [
                {"source": r.source_hub.hub_id, "destination": r.destination_hub.hub_id, "distance": r.distance}
                for r in self._routes
            ],
            "couriers": [c.to_dict() for c in self._couriers.values()],
            "packages": [p.to_dict() for p in self._packages.values()],
            "operation_logs": [l.to_dict() for l in self._operation_logs],
        }
        save_json(filepath, data)

    def load_from_file(self, filepath: str = "data/state.json") -> None:
        data = load_json(filepath)
        if not data:
            return
        self._hubs.clear()
        self._routes.clear()
        self._couriers.clear()
        self._packages.clear()
        self._operation_logs.clear()

        for h in data.get("hubs", []):
            self.register_hub(Hub(h["hub_id"], h["name"], tuple(h["coordinates"])))

        for r in data.get("routes", []):
            src = self._hubs.get(r["source"])
            dst = self._hubs.get(r["destination"])
            if src and dst:
                self.add_route(Route(src, dst, float(r["distance"])))

        for p in data.get("packages", []):
            pkg = BasePackage.from_dict(p)
            self._packages[pkg.tracking_id] = pkg

        for c in data.get("couriers", []):
            courier = Courier(c["courier_id"], c["name"], Weight(float(c["max_weight_kg"]), "kg"))
            for pid in c.get("assigned_package_ids", []):
                if pid in self._packages:
                    courier.assign_package(self._packages[pid])
            self.register_courier(courier)

        for l in data.get("operation_logs", []):
            self._operation_logs.append(OperationLog.from_dict(l))
from models import Courier, Hub, Package, Route, Weight
from services import DeliverySystem

if __name__ == "__main__":
    print("--- Lojistik Sistemi Stage 2 Testi Başlatılıyor ---\n")
    system = DeliverySystem()

    h1 = Hub("H01", "Kadikoy Hub", (40.99, 29.02))
    h2 = Hub("H02", "Besiktas Hub", (41.04, 29.00))
    system.register_hub(h1)
    system.register_hub(h2)
    route = Route(h1, h2)  # Haversine ile otomatik mesafe hesaplar
    system.add_route(route)
    print(f"Rota eklendi: {route}")

    c1 = Courier("C01", "Ahmet Yilmaz", Weight(15.0, "kg"))
    system.register_courier(c1)

    p1 = Package("TRK001", "Besiktas", Weight(4.0, "kg"), 2, "Ali Veli", "Ayse Demir")
    p2 = Package("TRK002", "Kadikoy", Weight(10.0, "kg"), 1, "Can Mert", "Ece Su")
    system.register_package(p1)
    system.register_package(p2)

    system.assign_package_to_courier("TRK001", "C01")
    system.complete_courier_deliveries("C01")

    print(f"Toplam Kayıtlı Ağırlık (Log'dan): {system.compute_total_weight_from_logs('REGISTER')}")
    print(f"TRK002 Tahmini Ücret: {system.calculate_estimated_cost(p2)} {system.tariffs['currency']}")
    print(f"Aylık Özet: {system.generate_monthly_summary()}")
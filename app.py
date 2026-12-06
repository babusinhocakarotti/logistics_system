from flask import Flask, render_template, jsonify, request
from datetime import datetime, timedelta
import random
import webbrowser
from threading import Timer

app = Flask(__name__)

manual_hubs = []
manual_couriers = []
manual_packages = []
manual_routes = []
manual_logs = []

def generate_fresh_dataset():
    hub_pool = [
        {"id": "HUB-IST", "name": "İstanbul Ambarlı Liman & Dağıtım", "city": "İstanbul", "capacity": 650, "role": "Ana Deniz & Kara Aktarma Merkezi"},
        {"id": "HUB-IZM", "name": "İzmir Alsancak Deniz Hub", "city": "İzmir", "capacity": 480, "role": "Ege İhracat & Konteyner Terminali"},
        {"id": "HUB-ANK", "name": "Ankara Anadolu Lojistik Üssü", "city": "Ankara", "capacity": 420, "role": "İç Anadolu Dağıtım & Konsolidasyon"},
        {"id": "HUB-MRS", "name": "Mersin Akdeniz Konteyner Hub", "city": "Mersin", "capacity": 550, "role": "Akdeniz Serbest Bölge Liman Hub"},
        {"id": "HUB-KCO", "name": "Kocaeli Körfez Aktarma Merkezi", "city": "Kocaeli", "capacity": 500, "role": "Sanayi & Ağır Yük Aktarma Üssü"},
        {"id": "HUB-BRS", "name": "Bursa Gemlik Otomotiv Hub", "city": "Bursa", "capacity": 390, "role": "Ro-Ro & Yedek Parça Dağıtım Merkezi"},
    ]
    selected_hubs = [
        {**h, "current_load": random.randint(int(h["capacity"] * 0.30), int(h["capacity"] * 0.82))}
        for h in random.sample(hub_pool, random.randint(4, 6))
    ] + manual_hubs

    courier_pool = [
        {"name": "Ahmet Yılmaz", "vehicle": "Tır (40ft Konteyner)", "capacity": 18000, "note": "Uzun yol şehirlerarası ağır yük taşıma"},
        {"name": "Mehmet Demir", "vehicle": "Kamyonet (Frigorifik)", "capacity": 3200, "note": "Soğuk zincir & hassas kargo dağıtımı"},
        {"name": "Ayşe Kaya", "vehicle": "Panelvan Express", "capacity": 1200, "note": "Şehir içi hızlı mikro dağıtım"},
        {"name": "Burak Öztürk", "vehicle": "Ağır Nakliye Tırı", "capacity": 22000, "note": "Liman–Hub arası toplu konteyner transferi"},
        {"name": "Zeynep Arslan", "vehicle": "Tenteli Lojistik Tırı", "capacity": 15000, "note": "Bölgesel hublar arası düzenli hat"},
        {"name": "Emre Şahin", "vehicle": "Kamyonet", "capacity": 2800, "note": "Orta ölçekli ticari kargo sevkiyatı"},
    ]
    selected_couriers = []
    for i, item in enumerate(random.sample(courier_pool, random.randint(4, 6)), start=1):
        selected_couriers.append({
            "id": f"CUR-{10 + i}",
            "name": item["name"],
            "vehicle": item["vehicle"],
            "capacity": item["capacity"],
            "status": random.choice(["Müsait", "Görevde", "Görevde"]),
            "hub_id": random.choice(selected_hubs)["id"],
            "note": item["note"]
        })
    selected_couriers.extend(manual_couriers)

    selected_routes = []
    used_pairs = set()
    attempts = 0
    target_routes = random.randint(4, 6)
    while len(selected_routes) < target_routes and attempts < 50:
        attempts += 1
        h1, h2 = random.sample(selected_hubs, 2)
        pair = (h1["id"], h2["id"])
        if pair not in used_pairs:
            used_pairs.add(pair)
            dist = random.randint(240, 920)
            selected_routes.append({
                "id": f"RT-{100 + len(selected_routes) + 1}",
                "origin_hub": h1["id"],
                "destination_hub": h2["id"],
                "distance_km": dist,
                "estimated_hours": round(dist / random.uniform(74.0, 82.0), 1),
                "corridor": f"{h1['city']} – {h2['city']} Lojistik Koridoru"
            })
    selected_routes.extend(manual_routes)

    pkg_scenarios = [
        ("Tekstil & Hazır Giyim Paleti", "Hazırlanıyor"),
        ("Otomotiv Yedek Parça Sandığı", "Yolda"),
        ("Medikal & Soğuk Zincir Kolisi", "Yolda"),
        ("Endüstriyel Elektronik Ekipman", "Teslim Edildi"),
        ("Gıda & İhracat Konteyner Yükü", "Hazırlanıyor"),
        ("E-Ticaret Konsolide Kargo", "Teslim Edildi"),
    ]
    selected_packages = []
    used_nums = set()
    for desc, default_st in random.sample(pkg_scenarios, random.randint(4, 6)):
        rt = random.choice(selected_routes)
        num = random.randint(3100, 9890)
        while num in used_nums:
            num = random.randint(3100, 9890)
        used_nums.add(num)
        selected_packages.append({
            "id": f"PKG-{num}",
            "description": desc,
            "weight": round(random.uniform(22.0, 460.0), 1),
            "origin_hub": rt["origin_hub"],
            "destination_hub": rt["destination_hub"],
            "courier_id": random.choice(selected_couriers)["id"],
            "status": default_st
        })
    selected_packages = manual_packages + selected_packages

    now = datetime.now()
    log_samples = [
        ("INFO", f"[Paket Oluşturma] {selected_packages[0]['id']} ({selected_packages[0]['description']}) sisteme kaydedildi."),
        ("INFO", f"[Kurye Atama] {selected_packages[0]['id']} paketi {selected_packages[0]['courier_id']} aracına zimmetlendi."),
        ("SUCCESS", f"[Teslimat Döngüsü] {selected_routes[0]['id']} ({selected_routes[0]['origin_hub']} → {selected_routes[0]['destination_hub']}) köprü geçişi tamamlandı."),
        ("WARNING", f"[Kapasite Kontrolü] {selected_hubs[0]['id']} ({selected_hubs[0]['name']}) doluluk oranı izleme eşiğinde."),
        ("SUCCESS", f"[Durum Güncelleme] {selected_packages[-1]['id']} alıcı hub noktasına başarıyla teslim edildi."),
    ]
    generated_logs = manual_logs + [
        {
            "time": (now - timedelta(minutes=i * 7)).strftime("%d.%m.%Y %H:%M"),
            "level": lvl,
            "message": msg
        }
        for i, (lvl, msg) in enumerate(log_samples[:random.randint(4, 5)])
    ]

    anomaly_samples = [
        {
            "id": f"ANM-{random.randint(101, 499)}",
            "type": "Hub Doluluk Eşiği Uyarısı",
            "entity": selected_hubs[0]["id"],
            "description": f"{selected_hubs[0]['name']} doluluk oranı %{int((selected_hubs[0]['current_load']/selected_hubs[0]['capacity'])*100)} seviyesine ulaştı; yeni yükler alternatif hub'a yönlendirilebilir."
        },
        {
            "id": f"ANM-{random.randint(500, 899)}",
            "type": "Köprü & Koridor Trafik Sapması",
            "entity": selected_routes[0]["id"],
            "description": f"{selected_routes[0]['origin_hub']} → {selected_routes[0]['destination_hub']} hattında ağır vasıta yoğunluğu nedeniyle tahmini varış süresine +25 dk eklendi."
        },
        {
            "id": f"ANM-{random.randint(900, 999)}",
            "type": "Deniz & Liman Dalga Optimizasyonu",
            "entity": selected_packages[0]["id"],
            "description": f"{selected_packages[0]['origin_hub']} çıkışlı deniz aktarmasında dalga yüksekliği nedeniyle seyir hızı güvenli moda alındı."
        },
        {
            "id": f"ANM-{random.randint(210, 390)}",
            "type": "Araç Kapasite & Yük Dengeleme",
            "entity": selected_couriers[0]["id"],
            "description": f"{selected_couriers[0]['vehicle']} için aks ağırlık dağılımı ve rota yakıt verimliliği yeniden hesaplandı."
        }
    ]
    selected_anomalies = random.sample(anomaly_samples, random.randint(3, 4))

    return {
        "hubs": selected_hubs,
        "couriers": selected_couriers,
        "packages": selected_packages,
        "routes": selected_routes,
        "logs": generated_logs,
        "anomalies": selected_anomalies
    }

current_state = generate_fresh_dataset()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/state", methods=["GET"])
def get_state():
    global current_state
    if request.args.get("fresh") == "1":
        current_state = generate_fresh_dataset()
    return jsonify(current_state)

@app.route("/api/hubs", methods=["POST"])
def create_hub():
    data = request.get_json(force=True)
    hub_id = data.get("id", "").strip().upper()
    if not hub_id:
        return jsonify({"error": "Hub ID boş olamaz."}), 400
    if any(h["id"] == hub_id for h in current_state["hubs"]):
        return jsonify({"error": f"{hub_id} zaten sistemde kayıtlı."}), 400

    new_hub = {
        "id": hub_id,
        "name": data.get("name", "").strip(),
        "city": data.get("city", "").strip(),
        "capacity": int(data.get("capacity", 300)),
        "current_load": 0,
        "role": data.get("role", "Bölgesel Dağıtım Merkezi").strip() or "Bölgesel Dağıtım Merkezi"
    }
    manual_hubs.append(new_hub)
    current_state["hubs"].append(new_hub)
    current_state["logs"].insert(0, {
        "time": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "level": "SUCCESS",
        "message": f"[Hub Eklendi] {new_hub['id']} - {new_hub['name']} ({new_hub['city']}, Kapasite: {new_hub['capacity']})"
    })
    return jsonify(new_hub), 201

@app.route("/api/hubs/<hub_id>", methods=["DELETE"])
def delete_hub(hub_id):
    before = len(current_state["hubs"])
    current_state["hubs"] = [h for h in current_state["hubs"] if h["id"] != hub_id]
    manual_hubs[:] = [h for h in manual_hubs if h["id"] != hub_id]
    if len(current_state["hubs"]) == before:
        return jsonify({"error": "Hub bulunamadı"}), 404
    current_state["logs"].insert(0, {
        "time": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "level": "WARNING",
        "message": f"[Hub Silindi] {hub_id} merkezi sistemden kaldırıldı."
    })
    return jsonify({"deleted": hub_id})

@app.route("/api/couriers", methods=["POST"])
def create_courier():
    data = request.get_json(force=True)
    courier_id = data.get("id", "").strip().upper()
    if not courier_id:
        return jsonify({"error": "Kurye ID boş olamaz."}), 400
    if any(c["id"] == courier_id for c in current_state["couriers"]):
        return jsonify({"error": f"{courier_id} zaten kayıtlı."}), 400

    new_courier = {
        "id": courier_id,
        "name": data.get("name", "").strip(),
        "vehicle": data.get("vehicle", "").strip(),
        "capacity": int(data.get("capacity", 1000)),
        "status": "Müsait",
        "hub_id": data.get("hub_id", ""),
        "note": "Manuel eklenen filo aracı"
    }
    manual_couriers.append(new_courier)
    current_state["couriers"].append(new_courier)
    current_state["logs"].insert(0, {
        "time": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "level": "SUCCESS",
        "message": f"[Kurye Eklendi] {new_courier['id']} - {new_courier['name']} ({new_courier['vehicle']})"
    })
    return jsonify(new_courier), 201

@app.route("/api/couriers/<courier_id>", methods=["DELETE"])
def delete_courier(courier_id):
    before = len(current_state["couriers"])
    current_state["couriers"] = [c for c in current_state["couriers"] if c["id"] != courier_id]
    manual_couriers[:] = [c for c in manual_couriers if c["id"] != courier_id]
    if len(current_state["couriers"]) == before:
        return jsonify({"error": "Kurye/Araç bulunamadı"}), 404
    current_state["logs"].insert(0, {
        "time": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "level": "WARNING",
        "message": f"[Araç/Kurye Silindi] {courier_id} kaydı kaldırıldı."
    })
    return jsonify({"deleted": courier_id})

@app.route("/api/packages", methods=["POST"])
def create_package():
    data = request.get_json(force=True)
    origin = data.get("origin_hub")
    dest = data.get("destination_hub")
    if origin == dest:
        return jsonify({"error": "Çıkış Hub ile Varış Hub aynı olamaz."}), 400

    new_pkg = {
        "id": f"PKG-{random.randint(3100, 9950)}",
        "description": data.get("description", "Standart Ticari Kargo").strip() or "Standart Ticari Kargo",
        "weight": float(data.get("weight", 10.0)),
        "origin_hub": origin,
        "destination_hub": dest,
        "courier_id": data.get("courier_id") or "Atanmadı",
        "status": "Hazırlanıyor"
    }
    manual_packages.insert(0, new_pkg)
    current_state["packages"].insert(0, new_pkg)
    current_state["logs"].insert(0, {
        "time": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "level": "SUCCESS",
        "message": f"[Paket Oluşturuldu] {new_pkg['id']} ({new_pkg['description']} | {origin} → {dest})"
    })
    return jsonify(new_pkg), 201

@app.route("/api/packages/<pkg_id>/status", methods=["PATCH"])
def update_package_status(pkg_id):
    statuses = ["Hazırlanıyor", "Yolda", "Teslim Edildi"]
    for pkg in current_state["packages"]:
        if pkg["id"] == pkg_id:
            next_idx = (statuses.index(pkg["status"]) + 1) % len(statuses)
            pkg["status"] = statuses[next_idx]
            current_state["logs"].insert(0, {
                "time": datetime.now().strftime("%d.%m.%Y %H:%M"),
                "level": "SUCCESS" if pkg["status"] == "Teslim Edildi" else "INFO",
                "message": f"[Durum Güncellendi] {pkg_id} → '{pkg['status']}'"
            })
            return jsonify(pkg)
    return jsonify({"error": "Paket bulunamadı"}), 404

@app.route("/api/packages/<pkg_id>", methods=["DELETE"])
def delete_package(pkg_id):
    before = len(current_state["packages"])
    current_state["packages"] = [p for p in current_state["packages"] if p["id"] != pkg_id]
    manual_packages[:] = [p for p in manual_packages if p["id"] != pkg_id]
    if len(current_state["packages"]) == before:
        return jsonify({"error": "Paket bulunamadı"}), 404
    current_state["logs"].insert(0, {
        "time": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "level": "WARNING",
        "message": f"[Paket Silindi] {pkg_id} sistemden kaldırıldı."
    })
    return jsonify({"deleted": pkg_id})

@app.route("/api/routes", methods=["POST"])
def create_route():
    data = request.get_json(force=True)
    origin = data.get("origin_hub")
    dest = data.get("destination_hub")
    if origin == dest:
        return jsonify({"error": "Başlangıç ve varış hub aynı olamaz."}), 400

    new_route = {
        "id": f"RT-{100 + len(current_state['routes']) + 1}",
        "origin_hub": origin,
        "destination_hub": dest,
        "distance_km": float(data.get("distance_km", 100)),
        "estimated_hours": float(data.get("estimated_hours", 2.0)),
        "corridor": f"{origin} – {dest} Özel Lojistik Hattı"
    }
    manual_routes.append(new_route)
    current_state["routes"].append(new_route)
    current_state["logs"].insert(0, {
        "time": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "level": "SUCCESS",
        "message": f"[Rota Tanımlandı] {new_route['id']} ({origin} → {dest}, {new_route['distance_km']} km)"
    })
    return jsonify(new_route), 201

@app.route("/api/routes/<route_id>", methods=["DELETE"])
def delete_route(route_id):
    before = len(current_state["routes"])
    current_state["routes"] = [r for r in current_state["routes"] if r["id"] != route_id]
    manual_routes[:] = [r for r in manual_routes if r["id"] != route_id]
    if len(current_state["routes"]) == before:
        return jsonify({"error": "Rota bulunamadı"}), 404
    current_state["logs"].insert(0, {
        "time": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "level": "WARNING",
        "message": f"[Rota Silindi] {route_id} güzergahı kaldırıldı."
    })
    return jsonify({"deleted": route_id})

def open_browser():
    webbrowser.open_new("http://127.0.0.1:5000")

if __name__ == "__main__":
    Timer(1, open_browser).start()
    app.run(debug=True, use_reloader=False)
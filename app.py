from flask import Flask, request, redirect, url_for, render_template_string
from models import (
    StandardPackage,
    ExpressPackage,
    FragilePackage,
    Courier,
    Weight,
    LogisticsError,
)
from services import DeliverySystem

app = Flask(__name__)
STATE_FILE = "data/state.json"

system = DeliverySystem()
try:
    system.load_from_file(STATE_FILE)
except LogisticsError:
    pass


def save_state():
    system.save_to_file(STATE_FILE)


BASE_TEMPLATE = """
<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <title>Logistics Management System</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 960px; margin: 24px auto; padding: 0 16px; color: #222; }
    nav a { margin-right: 14px; font-weight: bold; text-decoration: none; color: #0b5ed7; }
    table { border-collapse: collapse; width: 100%; margin: 12px 0; }
    th, td { border: 1px solid #ccc; padding: 8px; text-align: left; }
    th { background: #f4f4f4; }
    .box { border: 1px solid #ddd; padding: 12px; margin: 12px 0; border-radius: 6px; }
    .err { color: #b00020; font-weight: bold; }
    input, select, button { padding: 6px; margin: 4px; }
  </style>
</head>
<body>
  <h1>Logistics Management System</h1>
  <nav>
    <a href="/">Paketler & Kuryeler</a>
    <a href="/reports">Rapor & Loglar</a>
    <a href="/analytics">Analitik & Anomaliler</a>
  </nav>
  <hr>
  {% if error %}<p class="err">Hata: {{ error }}</p>{% endif %}
  {{ content | safe }}
</body>
</html>
"""


@app.route("/")
def index():
    error = request.args.get("error", "")
    pkg_rows = ""
    for p in system.packages.values():
        fee = system.calculate_estimated_cost(p)
        pkg_rows += (
            f"<tr><td>{p.tracking_id}</td><td>{p.package_type}</td><td>{p.destination}</td>"
            f"<td>{p.weight}</td><td>{p.priority}</td><td>{p.status}</td>"
            f"<td>{fee} {system.tariffs['currency']}</td><td>{p.assigned_courier_id or '-'}</td></tr>"
        )

    courier_rows = ""
    for c in system.couriers.values():
        courier_rows += (
            f"<tr><td>{c.courier_id}</td><td>{c.name}</td>"
            f"<td>{c.current_load} / {c.max_weight_capacity}</td>"
            f"<td><form method='post' action='/deliver/{c.courier_id}' style='display:inline;'>"
            f"<button type='submit'>Teslimatları Tamamla</button></form></td></tr>"
        )

    content = f"""
    <div class="box">
      <h3>Yeni Paket Ekle</h3>
      <form method="post" action="/packages/add">
        <input name="tracking_id" placeholder="Takip ID (ör: TRK101)" required>
        <select name="pkg_type">
          <option value="Standard">Standard</option>
          <option value="Express">Express</option>
          <option value="Fragile">Fragile</option>
        </select>
        <input name="destination" placeholder="Varış (ör: Kadikoy)" required>
        <input name="weight" type="number" step="0.1" placeholder="Ağırlık (kg)" required>
        <select name="priority">
          <option value="1">1 - Yüksek</option>
          <option value="2" selected>2 - Orta</option>
          <option value="3">3 - Düşük</option>
        </select>
        <input name="sender" placeholder="Gönderici" required>
        <input name="recipient" placeholder="Alıcı" required>
        <button type="submit">Kaydet</button>
      </form>
    </div>

    <div class="box">
      <h3>Yeni Kurye Ekle & Paket Ata</h3>
      <form method="post" action="/couriers/add">
        <input name="courier_id" placeholder="Kurye ID (ör: C01)" required>
        <input name="name" placeholder="Ad Soyad" required>
        <input name="max_weight" type="number" step="0.5" placeholder="Max Kapasite (kg)" required>
        <button type="submit">Kurye Ekle</button>
      </form>
      <form method="post" action="/assign">
        <input name="tracking_id" placeholder="Paket ID" required>
        <input name="courier_id" placeholder="Kurye ID" required>
        <button type="submit">Kuryeye Ata</button>
      </form>
    </div>

    <h3>Kayıtlı Paketler ({len(system.packages)})</h3>
    <table>
      <tr><th>ID</th><th>Tip</th><th>Varış</th><th>Ağırlık</th><th>Öncelik</th><th>Durum</th><th>Ücret</th><th>Kurye</th></tr>
      {pkg_rows or '<tr><td colspan="8">Henüz paket yok.</td></tr>'}
    </table>

    <h3>Kuryeler ({len(system.couriers)})</h3>
    <table>
      <tr><th>ID</th><th>Ad</th><th>Yük / Kapasite</th><th>İşlem</th></tr>
      {courier_rows or '<tr><td colspan="4">Henüz kurye yok.</td></tr>'}
    </table>
    """
    return render_template_string(BASE_TEMPLATE, content=content, error=error)


@app.route("/packages/add", methods=["POST"])
def add_package():
    try:
        pkg_type = request.form["pkg_type"]
        cls_map = {"Standard": StandardPackage, "Express": ExpressPackage, "Fragile": FragilePackage}
        pkg_cls = cls_map.get(pkg_type, StandardPackage)
        pkg = pkg_cls(
            tracking_id=request.form["tracking_id"],
            destination=request.form["destination"],
            weight=Weight(float(request.form["weight"]), "kg"),
            priority=int(request.form["priority"]),
            sender=request.form["sender"],
            recipient=request.form["recipient"],
        )
        system.register_package(pkg, strict=True)
        save_state()
        return redirect(url_for("index"))
    except (ValueError, TypeError, LogisticsError) as exc:
        return redirect(url_for("index", error=str(exc)))


@app.route("/couriers/add", methods=["POST"])
def add_courier():
    try:
        c = Courier(
            courier_id=request.form["courier_id"],
            name=request.form["name"],
            max_weight_capacity=Weight(float(request.form["max_weight"]), "kg"),
        )
        system.register_courier(c)
        save_state()
        return redirect(url_for("index"))
    except (ValueError, TypeError, LogisticsError) as exc:
        return redirect(url_for("index", error=str(exc)))


@app.route("/assign", methods=["POST"])
def assign_package():
    try:
        system.assign_package_to_courier(request.form["tracking_id"], request.form["courier_id"], strict=True)
        save_state()
        return redirect(url_for("index"))
    except (ValueError, TypeError, LogisticsError) as exc:
        return redirect(url_for("index", error=str(exc)))


@app.route("/deliver/<courier_id>", methods=["POST"])
def deliver_packages(courier_id: str):
    system.complete_courier_deliveries(courier_id)
    save_state()
    return redirect(url_for("index"))


@app.route("/reports")
def reports():
    summary = system.generate_monthly_summary()
    total_w = system.compute_total_weight_from_logs("REGISTER")

    summary_rows = "".join(
        f"<tr><td>{m}</td><td>{d['total_operations']}</td><td>{d['registered_count']}</td>"
        f"<td>{d['delivered_count']}</td><td>{d['total_registered_weight_kg']} kg</td></tr>"
        for m, d in summary.items()
    )
    log_rows = "".join(
        f"<tr><td>{l.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</td><td>{l.operation_type}</td>"
        f"<td>{l.tracking_id}</td><td>{l.value} kg</td><td>{l.resulting_state}</td><td>{l.details}</td></tr>"
        for l in reversed(system.operation_logs)
    )

    content = f"""
    <h3>Aylık Özet Raporu (Loglardan İteratif Toplam Ağırlık: {total_w})</h3>
    <table>
      <tr><th>Ay</th><th>Toplam İşlem</th><th>Kayıt</th><th>Teslim</th><th>Toplam Ağırlık</th></tr>
      {summary_rows or '<tr><td colspan="5">Henüz kayıt yok.</td></tr>'}
    </table>

    <h3>İşlem Geçmişi (Operation Logs)</h3>
    <table>
      <tr><th>Tarih</th><th>İşlem</th><th>Takip ID</th><th>Değer</th><th>Sonuç Durum</th><th>Detay</th></tr>
      {log_rows or '<tr><td colspan="6">Henüz log yok.</td></tr>'}
    </table>
    """
    return render_template_string(BASE_TEMPLATE, content=content, error="")


@app.route("/analytics")
def analytics():
    stats = system.get_analytics()
    anomalies = system.detect_anomalies()

    top_dest_rows = "".join(
        f"<tr><td>{item['destination']}</td><td>{item['count']}</td></tr>"
        for item in stats["top_3_destinations"]
    )
    anomaly_rows = "".join(
        f"<tr><td>{a['rule']}</td><td>{a['tracking_id']}</td><td>{a['reason']}</td></tr>"
        for a in anomalies
    )

    content = f"""
    <div class="box">
      <h3>Sistem Analitiği</h3>
      <p><strong>Toplam Paket:</strong> {stats['total_packages']} |
         <strong>Teslim Edilen:</strong> {stats['delivered_packages']} |
         <strong>Başarı Oranı:</strong> %{stats['delivery_success_ratio_percent']} |
         <strong>En Yoğun Dönem:</strong> {stats['busiest_period']}</p>
    </div>

    <h3>En Çok Gönderim Yapılan İlk 3 Varış Noktası (Top-3)</h3>
    <table>
      <tr><th>Varış Noktası</th><th>Paket Sayısı</th></tr>
      {top_dest_rows or '<tr><td colspan="2">Veri yok.</td></tr>'}
    </table>

    <h3>Kural Tabanlı Anomali Tespiti</h3>
    <table>
      <tr><th>Kural</th><th>Takip ID</th><th>Açıklama</th></tr>
      {anomaly_rows or '<tr><td colspan="3">Anomali tespit edilmedi.</td></tr>'}
    </table>
    """
    return render_template_string(BASE_TEMPLATE, content=content, error="")


if __name__ == "__main__":
    app.run(debug=True)